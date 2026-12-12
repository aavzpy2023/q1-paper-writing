"""Tests for lint_figure.py. Standard library plus pytest, like the prose lint's tests."""
from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import lint_figure as lf  # noqa: E402

OKABE = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]


# --------------------------------------------------------------------------- helpers


def write_png(path: Path, width: int, height: int, dpi: float | None = None) -> Path:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    if dpi is not None:
        ppu = round(dpi / 0.0254)
        out += chunk(b"pHYs", struct.pack(">IIB", ppu, ppu, 1))
    out += chunk(b"IDAT", zlib.compress(b"\x00" * (width * 3 + 1) * height))
    out += chunk(b"IEND", b"")
    path.write_bytes(out)
    return path


def write_pdf(path: Path, width_pt: float, height_pt: float, *, type3: bool = False,
              embedded: bool = True, colours: list[tuple[float, float, float]] | None = None) -> Path:
    body = f"/MediaBox [0 0 {width_pt} {height_pt}]\n".encode()
    body += b"/BaseFont /AAAAAA+Helvetica\n"
    body += b"/Subtype /Type3\n" if type3 else b"/Subtype /TrueType\n"
    if embedded:
        body += b"/FontFile2 12 0 R\n"
    ops = "\n".join(f"{r} {g} {b} rg" for r, g, b in (colours or []))
    stream = zlib.compress(ops.encode() or b"q Q")
    body += b"stream\n" + stream + b"\nendstream\n"
    path.write_bytes(b"%PDF-1.6\n" + body + b"%%EOF\n")
    return path


def write_prov(path: Path, inputs: list[Path], *, hashes: bool = True, script: bool = True,
               commit: bool = True, width_mm: float = 85.0) -> Path:
    entries = []
    for p in inputs:
        entry: dict = {"path": str(p)}
        if hashes:
            entry["sha256"] = lf.hashlib.sha256(p.read_bytes()).hexdigest()
        entries.append(entry)
    path.write_text(json.dumps({
        "figure": path.name.replace(".prov.json", ".pdf"),
        "script": "/tmp/fig.py" if script else None,
        "git_commit": "deadbeef" if commit else None,
        "inputs": entries,
        "size": {"width_mm": width_mm},
    }), encoding="utf-8")
    return path


def levels(rep: lf.Report, check: str) -> list[str]:
    return [f.level for f in rep.findings if f.check == check]


# --------------------------------------------------------------------------- colour


def test_okabe_ito_pairs_survive_every_cvd():
    """The whole eight-colour default cycle, which is the point of choosing it."""
    rep = lf.Report()
    lf.check_colours([lf.parse_hex(c) for c in OKABE], rep, "test")
    assert "blocking" not in levels(rep, "colour"), [f.message for f in rep.findings]


def test_okabe_ito_is_cvd_safe_but_not_grayscale_safe():
    """Documents the known limitation: three pairs collapse in grayscale, which is why
    paper_style.style_series pairs every colour with a marker and a dash."""
    rep = lf.Report()
    lf.check_colours([lf.parse_hex(c) for c in OKABE], rep, "test")
    grayscale = [f for f in rep.findings if "grayscale" in f.message]
    assert len(grayscale) == 3 and all(f.level == "review" for f in grayscale)


def test_pure_red_and_green_are_blocking_under_cvd():
    rep = lf.Report()
    lf.check_colours([lf.parse_hex("#d62728"), lf.parse_hex("#2ca02c")], rep, "test")
    msgs = [f.message for f in rep.findings if f.level == "blocking"]
    assert any("deuteranopia" in m or "protanopia" in m for m in msgs), msgs


def test_two_colours_of_equal_luminance_are_flagged_for_grayscale():
    rep = lf.Report()
    # Distinct hues, deliberately matched in luminance.
    lf.check_colours([lf.parse_hex("#008cff"), lf.parse_hex("#c87000")], rep, "test")
    assert any("grayscale" in f.message for f in rep.findings), [f.message for f in rep.findings]


def test_more_than_eight_colours_is_reviewed():
    rep = lf.Report()
    many = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00",
            "#CC79A7", "#000000", "#7f3f00", "#3f007f"]
    lf.check_colours([lf.parse_hex(c) for c in many], rep, "test")
    assert any("eight" in f.message for f in rep.findings)


def test_delta_e_is_zero_for_identical_colours():
    assert lf.delta_e(lf.parse_hex("#123456"), lf.parse_hex("#123456")) == pytest.approx(0, abs=1e-9)


def test_cvd_simulation_leaves_grey_untouched():
    grey = (0.5, 0.5, 0.5)
    for kind in lf.CVD:
        assert lf.delta_e(grey, lf.simulate(grey, kind)) < 2.0


# --------------------------------------------------------------------------- readers


def test_png_physical_size_and_dpi(tmp_path):
    rep = lf.Report()
    png = write_png(tmp_path / "f.png", 2008, 1400, dpi=600)
    info = lf.read_png(png, rep)
    assert info["width_px"] == 2008
    assert info["width_mm"] == pytest.approx(85, abs=0.5)
    assert info["dpi"] == pytest.approx(600, abs=1)


def test_png_without_phys_is_reviewed(tmp_path):
    rep = lf.Report()
    lf.read_png(write_png(tmp_path / "f.png", 800, 600), rep)
    assert "review" in levels(rep, "resolution")


def test_pdf_mediabox_becomes_millimetres(tmp_path):
    rep = lf.Report()
    info = lf.read_pdf(write_pdf(tmp_path / "f.pdf", 241.0, 170.0), rep)
    assert info["width_mm"] == pytest.approx(85, abs=0.5)
    assert info["fonts"] == ["AAAAAA+Helvetica"]


def test_pdf_type3_and_unembedded_fonts_are_blocking(tmp_path):
    rep = lf.Report()
    lf.read_pdf(write_pdf(tmp_path / "f.pdf", 241, 170, type3=True, embedded=False), rep)
    msgs = " ".join(f.message for f in rep.findings if f.level == "blocking")
    assert "type-3" in msgs and "embedded" in msgs


def test_pdf_with_compressed_object_streams_is_read(tmp_path):
    """pdfTeX output: without this the size and font checks pass without having looked."""
    objects = zlib.compress(b"<< /Type /Page /MediaBox [0 0 240.94 170] >> "
                            b"<< /Type /Font /Subtype /Type1 /BaseFont /ABCDEF+Nimbus >>")
    fig = tmp_path / "tex.pdf"
    fig.write_bytes(b"%PDF-1.5\n1 0 obj\n<< /Type /ObjStm /N 2 /First 10 /Filter /FlateDecode /Length "
                    + str(len(objects)).encode() + b" >>\nstream\n" + objects + b"\nendstream\nendobj\n")
    rep = lf.Report()
    assert lf.read_pdf(fig, rep)["width_mm"] == pytest.approx(85.0, abs=0.1)
    assert levels(rep, "fonts") == ["blocking"]


def test_pdf_colour_operators_are_extracted(tmp_path):
    rep = lf.Report()
    info = lf.read_pdf(write_pdf(tmp_path / "f.pdf", 241, 170,
                                 colours=[(0.9, 0.62, 0.0), (0.34, 0.71, 0.91), (0.2, 0.2, 0.2)]), rep)
    assert len(info["colours"]) == 2, info["colours"]  # the grey is dropped


def test_svg_size_and_colours(tmp_path):
    rep = lf.Report()
    svg = tmp_path / "f.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="85mm" height="60mm">'
                   '<path fill="#E69F00" stroke="none"/>'
                   '<path style="stroke: #56B4E9; fill:none"/></svg>', encoding="utf-8")
    info = lf.read_svg(svg, rep)
    assert info["width_mm"] == pytest.approx(85)
    assert len(info["colours"]) == 2


def test_svg_length_units():
    assert lf._svg_length_mm("1in") == pytest.approx(25.4)
    assert lf._svg_length_mm("72pt") == pytest.approx(25.4, abs=0.01)
    assert lf._svg_length_mm(None) is None


# --------------------------------------------------------------------------- format and size


def test_jpeg_plot_is_blocking(tmp_path):
    rep = lf.Report()
    lf.check_format(tmp_path / "f.jpg", rep, require_vector=False)
    assert "blocking" in levels(rep, "format")


def test_png_is_blocking_only_when_vector_required(tmp_path):
    ok, strict = lf.Report(), lf.Report()
    lf.check_format(tmp_path / "f.png", ok, require_vector=False)
    lf.check_format(tmp_path / "f.png", strict, require_vector=True)
    assert not ok.findings and "blocking" in levels(strict, "format")


def test_figure_drawn_at_double_width_is_blocking_with_the_font_consequence():
    rep = lf.Report()
    lf.check_size({"width_mm": 170.0}, 85.0, rep, min_font=7.0)
    msg = " ".join(f.message for f in rep.findings if f.level == "blocking")
    assert "3.5 pt" in msg, msg


def test_figure_at_the_right_width_passes():
    rep = lf.Report()
    lf.check_size({"width_mm": 85.0}, 85.0, rep, min_font=7.0)
    assert not rep.findings


def test_low_effective_dpi_is_blocking():
    rep = lf.Report()
    lf.check_resolution({"width_px": 800}, 85.0, rep)
    assert "blocking" in levels(rep, "resolution")
    assert rep.facts["effective_dpi"] == 239


def test_six_hundred_dpi_passes():
    rep = lf.Report()
    lf.check_resolution({"width_px": 2008}, 85.0, rep)
    assert not rep.findings


# --------------------------------------------------------------------------- caption


GOOD = ("Calibration holds across folds. (a) Observed against predicted logS for the random "
        "forest; (b) residuals against predicted value. Points are the 412 held-out compounds "
        "(n = 412); error bars are 95% confidence intervals of the fold mean. Differences were "
        "tested with a Wilcoxon signed-rank test, Holm-corrected; * p < 0.05.")


def test_a_complete_caption_is_clean():
    rep = lf.Report()
    lf.check_caption(GOOD, rep)
    assert "blocking" not in levels(rep, "caption"), [f.message for f in rep.findings]


def test_undefined_error_bars_are_blocking():
    rep = lf.Report()
    lf.check_caption("Accuracy by model. Error bars show variability. n = 30.", rep)
    assert any("what they are" in f.message for f in rep.findings)


def test_interval_without_a_level_is_blocking():
    rep = lf.Report()
    lf.check_caption("Means with confidence intervals over 10 folds, n = 10.", rep)
    assert any("no level" in f.message for f in rep.findings)


def test_missing_sample_size_is_blocking():
    rep = lf.Report()
    lf.check_caption("Observed against predicted. Error bars are 95% confidence intervals.", rep)
    assert any("sample size" in f.message for f in rep.findings)


@pytest.mark.parametrize("kind", ["diagram", "screenshot"])
def test_sample_size_is_not_asked_of_a_figure_that_plots_no_sample(kind):
    rep = lf.Report()
    lf.check_caption("Data flow of the system. Solid arrows carry records.", rep, kind)
    assert not rep.blocking()


def test_stars_without_a_test_are_blocking():
    rep = lf.Report()
    lf.check_caption("Accuracy by model, n = 10. ** p < 0.01.", rep)
    assert any("no test named" in f.message for f in rep.findings)


def test_a_named_test_without_a_correction_is_reviewed():
    rep = lf.Report()
    lf.check_caption("Accuracy by model, n = 10. Paired t-test, * p < 0.05.", rep)
    assert any("multiple comparisons" in f.message for f in rep.findings)


def test_descriptive_opening_is_reviewed():
    rep = lf.Report()
    lf.check_caption("This figure shows the accuracy of each model, n = 10.", rep)
    assert any("asserts" in f.message for f in rep.findings)


def test_non_contiguous_panel_letters_are_reviewed():
    rep = lf.Report()
    lf.check_caption("Results, n = 10. (a) folds; (c) residuals.", rep)
    assert any("contiguous" in f.message for f in rep.findings)


# --------------------------------------------------------------------------- provenance


def test_matching_provenance_is_clean(tmp_path):
    data = tmp_path / "scores.csv"
    data.write_text("fold,score\n1,0.8\n", encoding="utf-8")
    prov = write_prov(tmp_path / "f.prov.json", [data])
    rep = lf.Report()
    lf.check_provenance(prov, rep, required=True, info={"width_mm": 85.0})
    assert not rep.findings, [f.message for f in rep.findings]


def test_changed_input_makes_the_figure_stale(tmp_path):
    data = tmp_path / "scores.csv"
    data.write_text("fold,score\n1,0.8\n", encoding="utf-8")
    prov = write_prov(tmp_path / "f.prov.json", [data])
    data.write_text("fold,score\n1,0.9\n", encoding="utf-8")
    rep = lf.Report()
    lf.check_provenance(prov, rep, required=True, info={})
    assert any("stale" in f.message for f in rep.findings if f.level == "blocking")


def test_missing_input_is_blocking(tmp_path):
    data = tmp_path / "gone.csv"
    data.write_text("x\n1\n", encoding="utf-8")
    prov = write_prov(tmp_path / "f.prov.json", [data])
    data.unlink()
    rep = lf.Report()
    lf.check_provenance(prov, rep, required=True, info={})
    assert any("not on disk" in f.message for f in rep.findings)


def test_absent_provenance_is_blocking_only_when_required(tmp_path):
    soft, hard = lf.Report(), lf.Report()
    lf.check_provenance(tmp_path / "nope.prov.json", soft, required=False, info={})
    lf.check_provenance(tmp_path / "nope.prov.json", hard, required=True, info={})
    assert levels(soft, "provenance") == ["review"]
    assert levels(hard, "provenance") == ["blocking"]


def test_size_disagreement_with_the_record_is_reviewed(tmp_path):
    data = tmp_path / "d.csv"
    data.write_text("x\n1\n", encoding="utf-8")
    prov = write_prov(tmp_path / "f.prov.json", [data], width_mm=85.0)
    rep = lf.Report()
    lf.check_provenance(prov, rep, required=True, info={"width_mm": 170.0})
    assert any("re-exported" in f.message for f in rep.findings)


def test_record_with_no_inputs_is_blocking(tmp_path):
    prov = tmp_path / "f.prov.json"
    prov.write_text(json.dumps({"script": "x.py", "git_commit": "abc", "inputs": []}), encoding="utf-8")
    rep = lf.Report()
    lf.check_provenance(prov, rep, required=True, info={})
    assert any("no input file" in f.message for f in rep.findings)


# --------------------------------------------------------------------------- CLI


def test_rainbow_colormap_is_blocking(tmp_path, capsys):
    pdf = write_pdf(tmp_path / "f.pdf", 241, 170)
    code = lf.main([str(pdf), "--cmap", "jet", "--colors", "#E69F00,#56B4E9"])
    assert code == 1
    assert "rainbow-family" in capsys.readouterr().out


def test_a_correct_figure_exits_zero(tmp_path, capsys):
    data = tmp_path / "scores.csv"
    data.write_text("fold,score\n1,0.8\n", encoding="utf-8")
    pdf = write_pdf(tmp_path / "fig03.pdf", 241.0, 170.0)
    write_prov(tmp_path / "fig03.prov.json", [data])
    caption = tmp_path / "caption.txt"
    caption.write_text(GOOD, encoding="utf-8")
    code = lf.main([str(pdf), "--width", "single", "--caption", str(caption),
                    "--colors", ",".join(OKABE), "--require-vector", "--require-provenance"])
    out = capsys.readouterr().out
    assert code == 0, out


def test_unknown_width_is_a_usage_error(tmp_path):
    pdf = write_pdf(tmp_path / "f.pdf", 241, 170)
    assert lf.main([str(pdf), "--width", "enormous"]) == 2


def test_missing_file_is_a_usage_error(tmp_path):
    assert lf.main([str(tmp_path / "absent.pdf")]) == 2


def test_width_in_millimetres_is_accepted(tmp_path, capsys):
    pdf = write_pdf(tmp_path / "f.pdf", 241.0, 170.0)
    lf.main([str(pdf), "--width", "85"])
    assert "target_width_mm=85.0" in capsys.readouterr().out


def test_json_output_is_written(tmp_path):
    pdf = write_pdf(tmp_path / "f.pdf", 241.0, 170.0)
    out = tmp_path / "report.json"
    lf.main([str(pdf), "--json", str(out)])
    payload = json.loads(out.read_text())
    assert payload[0]["facts"]["format"] == "pdf"
