#!/usr/bin/env python3
"""Lint a produced figure file against its target journal, its caption and its provenance record.

Usage:
    lint_figure.py FIG [FIG ...] [--width single|onehalf|double|MM] [--venue NAME]
                   [--caption FILE] [--provenance FILE] [--colors "#rrggbb,..."]
                   [--cmap NAME] [--require-vector] [--require-provenance]
                   [--kind chart|diagram|screenshot] [--min-font PT] [--json OUT]

FIG: .pdf, .svg, .png, .eps, .tif or .jpg. Several figures may be given; --caption and
--provenance apply to the first only, so pass one figure when using them (a figure's
provenance is otherwise looked for at <stem>.prov.json).

Checks:
  format       vector for submission, no JPEG plot, EPS and SVG flagged as wrong target
  size         physical width against the journal column; the scaling it implies, and what
               that scaling does to a 7 pt label
  resolution   effective dpi of a raster figure at its target width
  fonts        (pdf) type-3 outlines, and fonts that are not embedded
  colour       every pair of plotted colours under normal vision, protanopia, deuteranopia,
               tritanopia and grayscale; rainbow-family colormaps; too many categories
  caption      error bars defined with a level, n stated, significance marks backed by a
               named test, panel letters contiguous, title not a description
  provenance   the sidecar exists, its inputs still exist, and their SHA-256 still match,
               so a figure drawn from data that has since changed is caught

--kind says what the figure is. A diagram or a screenshot plots no sample, so its caption is
not asked for n; every other check applies. An image placed inside a PDF is not measured here:
read its resolution with `pdfimages -list`.

Colours are read from the figure when the format allows it (SVG attributes, PDF colour
operators in Flate streams); --colors overrides, which is what to use for a raster.

Exit 0 when nothing is blocking, 1 when something is, 2 on bad input.
Standard library only, so it runs wherever the paper does.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import zlib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from xml.etree import ElementTree

PT_MM = 25.4 / 72.0

# Kept in step with paper_style.VENUES by hand: this script stays standard-library only,
# and paper_style imports matplotlib.
VENUES: dict[str, dict[str, float]] = {
    "default": {"single": 85.0, "onehalf": 120.0, "double": 180.0},
    "elsevier": {"single": 90.0, "onehalf": 140.0, "double": 190.0},
    "springer": {"single": 84.0, "onehalf": 129.0, "double": 174.0},
    "wiley": {"single": 80.0, "onehalf": 120.0, "double": 166.0},
    "acs": {"single": 82.6, "onehalf": 120.0, "double": 177.8},
    "ieee": {"single": 88.9, "onehalf": 130.0, "double": 181.0},
    "nature": {"single": 89.0, "onehalf": 120.0, "double": 183.0},
    "plos": {"single": 83.0, "onehalf": 120.0, "double": 173.0},
}

VECTOR = {".pdf", ".svg", ".eps"}
RASTER = {".png", ".tif", ".tiff", ".jpg", ".jpeg"}

RAINBOW = {"jet", "rainbow", "hsv", "gist_rainbow", "nipy_spectral", "gist_ncar",
           "flag", "prism", "brg", "turbo"}

# Machado, Oliveira and Fernandes (2009), severity 1.0, applied to linear RGB.
CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868),
                   (0.114503, 0.786281, 0.099216),
                   (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968),
                     (0.280085, 0.672501, 0.047413),
                     (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779),
                   (-0.078411, 0.930809, 0.147602),
                   (0.004733, 0.691367, 0.303900)),
}

DE_BLOCK = 8.0   # below this two colours are not reliably told apart
DE_WARN = 15.0


@dataclass
class Finding:
    level: str            # "blocking" or "review"
    check: str
    message: str
    where: str = ""


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    facts: dict = field(default_factory=dict)

    def add(self, level: str, check: str, message: str, where: str = "") -> None:
        self.findings.append(Finding(level, check, message, where))

    def blocking(self) -> bool:
        return any(f.level == "blocking" for f in self.findings)


# --------------------------------------------------------------------------- colour


def parse_hex(value: str) -> tuple[float, float, float] | None:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6 or any(c not in "0123456789abcdefABCDEF" for c in v):
        return None
    return tuple(int(v[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def to_hex(rgb: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in rgb)


def _linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def to_lab(rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    r, g, b = (_linear(c) for c in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 216 / 24389 else (841 / 108) * t + 4 / 29
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    la, lb = to_lab(a), to_lab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(la, lb)))


def simulate(rgb: tuple[float, float, float], kind: str) -> tuple[float, float, float]:
    m = CVD[kind]
    lin = [_linear(c) for c in rgb]
    out = [sum(m[i][j] * lin[j] for j in range(3)) for i in range(3)]
    return tuple(_srgb(c) for c in out)  # type: ignore[return-value]


def luminance(rgb: tuple[float, float, float]) -> float:
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def check_colours(colours: list[tuple[float, float, float]], rep: Report, source: str) -> None:
    uniq: list[tuple[float, float, float]] = []
    for c in colours:
        if all(delta_e(c, u) > 2.0 for u in uniq):
            uniq.append(c)
    rep.facts["colours"] = [to_hex(c) for c in uniq]
    rep.facts["colour_source"] = source
    if not uniq:
        rep.add("review", "colour", "no plotted colours could be read; pass --colors to check them")
        return
    if len(uniq) > 8:
        rep.add("review", "colour",
                f"{len(uniq)} distinct colours: past about eight, a legend stops working - "
                "label the series directly instead")
    for i in range(len(uniq)):
        for j in range(i + 1, len(uniq)):
            a, b = uniq[i], uniq[j]
            pair = f"{to_hex(a)} vs {to_hex(b)}"
            de = delta_e(a, b)
            if de < DE_BLOCK:
                rep.add("blocking", "colour", f"{pair}: dE {de:.1f} in normal vision, not distinguishable")
                continue
            for kind in CVD:
                dk = delta_e(simulate(a, kind), simulate(b, kind))
                if dk < DE_BLOCK:
                    rep.add("blocking", "colour", f"{pair}: dE {dk:.1f} under {kind}, not distinguishable")
                elif dk < DE_WARN:
                    rep.add("review", "colour", f"{pair}: dE {dk:.1f} under {kind}, weak - add a marker or dash")
            dl = abs(luminance(a) - luminance(b))
            if dl < 0.06:
                rep.add("review", "colour",
                        f"{pair}: nearly identical in grayscale - needs a second channel "
                        "(marker, dash or direct label)")


# --------------------------------------------------------------------------- readers


def read_pdf(path: Path, rep: Report) -> dict:
    raw = path.read_bytes()
    # pdfTeX and others keep page and font dictionaries in compressed object streams (PDF 1.5+).
    for m in re.findall(rb"/ObjStm\b[^>]*>>\s*stream\r?\n(.*?)endstream", raw, re.S):
        try:
            raw += b"\n" + zlib.decompress(m)
        except zlib.error:
            rep.add("review", "format", "an object stream could not be read; size and fonts may be incomplete")
    out: dict = {}
    boxes = re.findall(rb"/MediaBox\s*\[\s*([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)", raw)
    if boxes:
        x0, y0, x1, y1 = (float(v) for v in boxes[0])
        out["width_mm"] = abs(x1 - x0) * PT_MM
        out["height_mm"] = abs(y1 - y0) * PT_MM
    else:
        rep.add("review", "size", "no /MediaBox found; size not checked")
    fonts = sorted({m.decode("latin-1") for m in re.findall(rb"/BaseFont\s*/([#\w.+-]+)", raw)})
    out["fonts"] = fonts
    if re.search(rb"/Subtype\s*/Type3", raw):
        rep.add("blocking", "fonts",
                "type-3 fonts: bitmapped outlines that several publishers reject - "
                "set pdf.fonttype = 42")
    if fonts and not re.search(rb"/FontFile[23]?\b", raw):
        rep.add("blocking", "fonts",
                f"no embedded font programme for {', '.join(fonts[:4])}"
                f"{'...' if len(fonts) > 4 else ''}: production will substitute them")
    colours: list[tuple[float, float, float]] = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
        try:
            text = zlib.decompress(m.group(1))
        except zlib.error:
            text = m.group(1)
        for cm in re.finditer(rb"([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(?:rg|RG)\b", text):
            try:
                colours.append(tuple(float(g) for g in cm.groups()))  # type: ignore[arg-type]
            except ValueError:
                pass
    # Greys carry no categorical meaning: axes, text and frames are drawn in them.
    out["colours"] = [c for c in colours if max(c) - min(c) > 0.04]
    return out


def read_png(path: Path, rep: Report) -> dict:
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        rep.add("blocking", "format", "not a PNG despite the extension")
        return {}
    out: dict = {}
    pos = 8
    while pos + 8 <= len(raw):
        length, kind = struct.unpack(">I4s", raw[pos:pos + 8])
        body = raw[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
            out["width_px"], out["height_px"] = w, h
        elif kind == b"pHYs" and length >= 9:
            ppux, ppuy, unit = struct.unpack(">IIB", body[:9])
            if unit == 1 and ppux:
                out["dpi"] = ppux * 0.0254
                out["width_mm"] = out.get("width_px", 0) / ppux * 1000
                out["height_mm"] = out.get("height_px", 0) / ppuy * 1000 if ppuy else None
        pos += 12 + length
        if kind == b"IEND":
            break
    if "dpi" not in out:
        rep.add("review", "resolution", "no pHYs chunk: the file carries no physical size, "
                                        "so dpi is judged from the target width alone")
    return out


def _svg_length_mm(value: str | None) -> float | None:
    if not value:
        return None
    m = re.fullmatch(r"\s*([\d.]+)\s*(mm|cm|in|pt|pc|px)?\s*", value)
    if not m:
        return None
    n = float(m.group(1))
    return {"mm": n, "cm": n * 10, "in": n * 25.4, "pt": n * PT_MM,
            "pc": n * 12 * PT_MM, "px": n * 0.75 * PT_MM, None: n * 0.75 * PT_MM}[m.group(2)]


def read_svg(path: Path, rep: Report) -> dict:
    try:
        root = ElementTree.parse(path).getroot()
    except ElementTree.ParseError as exc:
        rep.add("blocking", "format", f"SVG does not parse: {exc}")
        return {}
    out: dict = {"width_mm": _svg_length_mm(root.get("width")),
                 "height_mm": _svg_length_mm(root.get("height"))}
    if out["width_mm"] is None:
        rep.add("review", "size", "SVG has no width attribute; size not checked")
    colours: list[tuple[float, float, float]] = []
    for el in root.iter():
        values = [el.get("fill"), el.get("stroke")]
        style = el.get("style") or ""
        values += re.findall(r"(?:fill|stroke)\s*:\s*([^;]+)", style)
        for v in values:
            if not v or v.strip() in {"none", "transparent"}:
                continue
            rgb = parse_hex(v)
            if rgb is None:
                m = re.fullmatch(r"rgb\(\s*([\d.]+)%?\s*,\s*([\d.]+)%?\s*,\s*([\d.]+)%?\s*\)", v.strip())
                if m:
                    nums = [float(x) for x in m.groups()]
                    rgb = tuple(n / 255 if max(nums) > 1 else n for n in nums)  # type: ignore[assignment]
            if rgb and (max(rgb) - min(rgb) > 0.04):
                colours.append(rgb)
    out["colours"] = colours
    return out


# --------------------------------------------------------------------------- checks


def check_format(path: Path, rep: Report, require_vector: bool) -> None:
    ext = path.suffix.lower()
    rep.facts["format"] = ext.lstrip(".")
    if ext in {".jpg", ".jpeg"}:
        rep.add("blocking", "format",
                "JPEG: its compression leaves halos on lines and text - JPEG is for "
                "photographs only. Save PDF, or PNG if a raster is required")
    elif ext == ".eps":
        rep.add("review", "format", "EPS is a legacy format; submit PDF unless the journal asks for EPS")
    elif ext == ".svg":
        rep.add("review", "format", "SVG is for a preprint page or a repository, not for submission; "
                                    "export PDF as well")
    elif ext in RASTER and require_vector:
        rep.add("blocking", "format", f"{ext.lstrip('.')} is raster and this figure must be vector; save PDF")
    elif ext not in VECTOR | RASTER:
        rep.add("blocking", "format", f"unexpected figure format {ext!r}")


def check_size(info: dict, target_mm: float, rep: Report, min_font: float) -> None:
    actual = info.get("width_mm")
    rep.facts["target_width_mm"] = round(target_mm, 2)
    if not actual:
        return
    rep.facts["width_mm"] = round(actual, 2)
    if info.get("height_mm"):
        rep.facts["height_mm"] = round(info["height_mm"], 2)
        if info["height_mm"] > 230:
            rep.add("review", "size", f"height {info['height_mm']:.0f} mm will need a page of its own")
    scale = target_mm / actual
    rep.facts["scale"] = round(scale, 3)
    if abs(scale - 1) > 0.02:
        effective = min_font * scale
        level = "blocking" if abs(scale - 1) > 0.10 or effective < min_font * 0.95 else "review"
        rep.add(level, "size",
                f"drawn {actual:.1f} mm wide for a {target_mm:.1f} mm column: production will "
                f"scale it by {scale:.2f}x, so a {min_font:.0f} pt label becomes "
                f"{effective:.1f} pt. Draw it at the final width instead")


def check_resolution(info: dict, target_mm: float, rep: Report) -> None:
    px = info.get("width_px")
    if not px or not target_mm:
        return
    effective = px / (target_mm / 25.4)
    rep.facts["effective_dpi"] = round(effective)
    if effective < 300:
        rep.add("blocking", "resolution",
                f"{px} px over {target_mm:.0f} mm is {effective:.0f} dpi at print size; "
                "plots need 600 dpi, photographs 300")
    elif effective < 600:
        rep.add("review", "resolution",
                f"{effective:.0f} dpi at print size: fine for a photograph, short of the "
                "600 dpi most journals want for line art")


CAPTION_QUANTITY = re.compile(
    r"standard deviations?|standard errors?|\bSDs?\b|\bSEMs?\b|\bSEs?\b|confidence intervals?"
    r"|\bCIs?\b|credible intervals?|prediction intervals?|interquartile|\bIQR\b"
    r"|minimum and maximum|\brange\b|bootstrap", re.I)
CAPTION_LEVEL = re.compile(r"\b\d{2}(?:\.\d+)?\s*%")
CAPTION_INTERVAL = re.compile(r"confidence interval|\bCIs?\b|credible interval|prediction interval", re.I)
CAPTION_UNCERTAINTY = re.compile(r"error bars?|errorbars?|whiskers?|\bbands?\b|±|\bintervals?\b", re.I)
CAPTION_N = re.compile(r"\b[nN]\s*=\s*\d|\b[nN]\s*of\s*\d|\b\d+\s+(?:replicates|folds|runs|subjects|samples|compounds)\b")
CAPTION_SIG = re.compile(r"\*{1,3}|\bp\s*[<=>]\s*0?\.\d|\bsignifican", re.I)
CAPTION_TEST = re.compile(
    r"\bt-?test|Wilcoxon|Mann-?Whitney|ANOVA|Kruskal|permutation test|bootstrap test|"
    r"chi-?squared|Fisher|McNemar|Friedman|Dunn|Tukey|likelihood ratio|log-?rank", re.I)
CAPTION_CORRECTION = re.compile(r"Bonferroni|Holm|Benjamini|\bFDR\b|Tukey|Sidak|correct(?:ed|ion)", re.I)
CAPTION_DESCRIPTION = re.compile(
    r"^\s*(?:fig(?:ure)?\.?\s*\d*[.:]?\s*)?(?:this (?:figure|plot|panel)|the figure|"
    r"a (?:plot|figure) (?:of|showing)|plot of|graph of|plots? show|shows?\b)", re.I)


def check_caption(text: str, rep: Report, kind: str = "chart") -> None:
    rep.facts["caption_words"] = len(text.split())
    if CAPTION_UNCERTAINTY.search(text):
        if not CAPTION_QUANTITY.search(text):
            rep.add("blocking", "caption",
                    "the caption mentions error bars or a band but never says what they are: "
                    "name the standard deviation, standard error or interval")
        if CAPTION_INTERVAL.search(text) and not CAPTION_LEVEL.search(text):
            rep.add("blocking", "caption", "an interval is mentioned with no level: state 95%, 90% or whichever it is")
    if kind == "chart" and not CAPTION_N.search(text):
        rep.add("blocking", "caption", "no sample size: state n per group in the figure or the caption")
    if CAPTION_SIG.search(text):
        if not CAPTION_TEST.search(text):
            rep.add("blocking", "caption",
                    "significance marks or p-values with no test named: say which test produced them")
        elif not CAPTION_CORRECTION.search(text):
            rep.add("review", "caption",
                    "a test is named but no correction for multiple comparisons; say so if none was needed")
    if CAPTION_DESCRIPTION.match(text.strip()):
        rep.add("review", "caption",
                "the caption opens as a description; the first element should be a title that "
                "asserts what the figure shows")
    letters = sorted({m.group(1).lower() for m in re.finditer(r"\(([a-h])\)", text)})
    if letters:
        rep.facts["panels"] = letters
        expected = [chr(ord("a") + i) for i in range(len(letters))]
        if letters != expected:
            rep.add("review", "caption",
                    f"panel letters {''.join(letters)} are not contiguous from (a); "
                    "letter the panels in reading order and define each one")


def check_provenance(path: Path, rep: Report, required: bool, info: dict) -> None:
    if not path.is_file():
        rep.add("blocking" if required else "review", "provenance",
                f"no provenance record at {path}: save through paper_style.save so the figure's "
                "numbers can be traced to the file that produced them")
        return
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        rep.add("blocking", "provenance", f"{path} does not parse: {exc}")
        return
    rep.facts["provenance"] = str(path)
    if not rec.get("script"):
        rep.add("review", "provenance", "the record names no script: the figure cannot be regenerated")
    if not rec.get("git_commit"):
        rep.add("review", "provenance", "no git commit recorded: commit the figure script with the figure")
    inputs = rec.get("inputs") or []
    if not inputs:
        rep.add("blocking", "provenance", "the record lists no input file; a figure is drawn from data on disk")
    for entry in inputs:
        raw = entry.get("path") or ""
        candidate = Path(raw)
        if not candidate.is_absolute():
            for base in (path.parent, Path.cwd()):
                if (base / raw).is_file():
                    candidate = base / raw
                    break
        if entry.get("missing") or not candidate.is_file():
            rep.add("blocking", "provenance", f"input {raw} is not on disk; the figure cannot be verified")
            continue
        recorded = entry.get("sha256")
        if not recorded:
            rep.add("review", "provenance", f"input {raw} has no hash recorded")
            continue
        h = hashlib.sha256()
        with candidate.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != recorded:
            rep.add("blocking", "provenance",
                    f"{raw} has changed since the figure was drawn: the figure is stale, rerun its script")
    size = rec.get("size") or {}
    if size.get("width_mm") and info.get("width_mm"):
        if abs(size["width_mm"] - info["width_mm"]) > 1.0:
            rep.add("review", "provenance",
                    f"the record says {size['width_mm']:.1f} mm wide, the file measures "
                    f"{info['width_mm']:.1f} mm: the figure was re-exported outside its script")


# --------------------------------------------------------------------------- driver


def lint_figure(path: Path, *, target_mm: float, caption: Path | None, provenance_path: Path | None,
                colors: list[str], cmap: str | None, require_vector: bool,
                require_provenance: bool, min_font: float, kind: str = "chart") -> Report:
    rep = Report()
    rep.facts["figure"] = str(path)
    check_format(path, rep, require_vector)
    ext = path.suffix.lower()
    if ext == ".pdf":
        info = read_pdf(path, rep)
    elif ext == ".png":
        info = read_png(path, rep)
    elif ext == ".svg":
        info = read_svg(path, rep)
    else:
        info = {}
        rep.add("review", "size", f"{ext.lstrip('.')} is not inspected by this lint; checked by name only")
    check_size(info, target_mm, rep, min_font)
    check_resolution(info, target_mm, rep)
    if cmap and cmap.lower().removesuffix("_r") in RAINBOW:
        rep.add("blocking", "colour",
                f"{cmap!r} is a rainbow-family colormap: not monotonic in lightness, nearly "
                "circular, and it invents features at the hue boundaries - use a sequential scale")
    explicit = [c for c in (parse_hex(v) for v in colors) if c]
    if colors and not explicit:
        rep.add("blocking", "colour", "--colors did not parse; give hex values like '#E69F00,#56B4E9'")
    check_colours(explicit or info.get("colours", []), rep,
                  "--colors" if explicit else f"{ext.lstrip('.')} file")
    if caption is not None:
        check_caption(caption.read_text(encoding="utf-8"), rep, kind)
    else:
        rep.add("review", "caption", "no --caption given: the caption was not checked")
    prov = provenance_path or path.with_suffix(".prov.json")
    check_provenance(prov, rep, require_provenance, info)
    return rep


def format_report(rep: Report) -> str:
    lines = [f"== {rep.facts.get('figure', '?')}"]
    facts = {k: v for k, v in rep.facts.items() if k != "figure"}
    if facts:
        lines.append("   " + "  ".join(f"{k}={v}" for k, v in facts.items()))
    blocking = [f for f in rep.findings if f.level == "blocking"]
    review = [f for f in rep.findings if f.level != "blocking"]
    for title, group in (("BLOCKING", blocking), ("review", review)):
        if group:
            lines.append(f"   {title}:")
            lines.extend(f"     [{f.check}] {f.message}" for f in group)
    if not rep.findings:
        lines.append("   clean")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("figures", nargs="+", type=Path)
    ap.add_argument("--width", default="single", help="single, onehalf, double, or a width in mm")
    ap.add_argument("--venue", default="default", help=f"one of {', '.join(sorted(VENUES))}")
    ap.add_argument("--caption", type=Path, default=None)
    ap.add_argument("--provenance", type=Path, default=None)
    ap.add_argument("--colors", default="", help="comma-separated hex colours, for a raster figure")
    ap.add_argument("--cmap", default=None, help="the colormap used, checked against the rainbow family")
    ap.add_argument("--require-vector", action="store_true")
    ap.add_argument("--require-provenance", action="store_true")
    ap.add_argument("--min-font", type=float, default=7.0, help="smallest font size in the figure, in pt")
    ap.add_argument("--kind", choices=("chart", "diagram", "screenshot"), default="chart",
                    help="a diagram or a screenshot is not asked for a sample size")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args(argv)

    missing = [p for p in [*args.figures, *( [args.caption] if args.caption else [] )] if not p.is_file()]
    if missing:
        print("not found: " + ", ".join(map(str, missing)), file=sys.stderr)
        return 2
    table = VENUES.get(args.venue.lower(), VENUES["default"])
    if re.fullmatch(r"[\d.]+", args.width):
        target_mm = float(args.width)
    elif args.width in table:
        target_mm = table[args.width]
    else:
        print(f"--width must be one of {sorted(table)} or a number in mm", file=sys.stderr)
        return 2

    reports = []
    for i, fig in enumerate(args.figures):
        reports.append(lint_figure(
            fig, target_mm=target_mm,
            caption=args.caption if i == 0 else None,
            provenance_path=args.provenance if i == 0 else None,
            colors=[c for c in args.colors.split(",") if c.strip()],
            cmap=args.cmap, require_vector=args.require_vector,
            require_provenance=args.require_provenance, min_font=args.min_font, kind=args.kind))
    print("\n".join(format_report(r) for r in reports))
    if args.json:
        args.json.write_text(json.dumps(
            [{"facts": r.facts, "findings": [asdict(f) for f in r.findings]} for r in reports],
            indent=2) + "\n", encoding="utf-8")
    return 1 if any(r.blocking() for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
