#!/usr/bin/env python3
"""Lint manuscript prose for vocabulary and structure that read as machine-written,
plus the mechanical checks a careful co-author would make before submission.

Usage:
    lint_prose.py FILE [FILE ...] [--context FILE ...] [--bib REFS.bib ...]
                  [--numbers] [--known ACR,ACR] [--max-words N] [--json OUT]

FILE: .tex, .docx, .md/.qmd/.Rmd or .txt, in reading order (acronym definitions carry
over from one file to the next). --context files are scanned for acronym
definitions only (e.g. the Introduction when linting the Discussion).

Checks:
  lexicon      rules in lexicon.json; 'blocking' ones are always rewritten,
               'review' ones unless used in their technical sense
  structure    sentence-initial connector chains, em-dash density, adjective
               triads, paragraph-closing summary sentences, bare "This shows",
               monotone sentence length, sentences over 40 words
  citations    \\cite keys missing from --bib (blocking), placeholders left,
               sentences that attribute a claim to others with no citation
  acronyms     used before definition or never defined
  numbers      (--numbers) typed decimals and percentages, for projects whose
               values come from generated macros
  length       word count per file, against --max-words

Exit 0 when nothing is blocking, 1 when something is, 2 on bad input.
Standard library only.
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

LEXICON_PATH = Path(__file__).with_name("lexicon.json")
LEVELS = ("blocking", "review", "info")
LONG_SENTENCE = 40
MIN_STAT_WORDS = 4


@dataclass
class Finding:
    file: str
    line: int
    level: str
    rule: str
    match: str
    message: str


@dataclass
class FileStats:
    file: str
    words: int = 0
    sentences: int = 0
    mean_len: float = 0.0
    sd_len: float = 0.0
    cv_len: float = 0.0
    em_dashes: int = 0
    connectors: int = 0


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    stats: list[FileStats] = field(default_factory=list)

    def blocking(self) -> list[Finding]:
        return [f for f in self.findings if f.level == "blocking"]


def load_lexicon(path: Path = LEXICON_PATH) -> dict:
    lex = json.loads(path.read_text(encoding="utf-8"))
    for rule in lex["rules"]:
        rule["_re"] = re.compile(rule["pattern"], re.IGNORECASE)
        rule["_allow"] = re.compile(rule["allow"], re.IGNORECASE) if rule.get("allow") else None
    return lex


# Text normalisation. Every substitution keeps the newline count of what it
# replaces, so an offset in the stripped text maps to the source line.

def _sub_keep(pattern: str | re.Pattern, repl, text: str, flags: int = 0) -> str:
    rx = pattern if isinstance(pattern, re.Pattern) else re.compile(pattern, flags)

    def _r(m: re.Match) -> str:
        out = repl(m) if callable(repl) else m.expand(repl)
        missing = m.group(0).count("\n") - out.count("\n")
        return out + "\n" * max(missing, 0)

    return rx.sub(_r, text)


def strip_comments_tex(text: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


_DROP_ENVS = (
    "equation", "align", "alignat", "gather", "multline", "eqnarray", "displaymath", "flalign",
    "tabular", "tabularx", "tabulary", "longtable", "tabu", "verbatim", "Verbatim", "lstlisting",
    "minted", "tikzpicture", "algorithmic", "algorithm", "algorithm2e", "comment", "thebibliography",
)
_KEEP_TEXT_CMDS = (
    "textbf", "textit", "emph", "texttt", "textsc", "textrm", "textsf", "textup", "textnormal",
    "textsl", "underline", "mbox", "hbox", "footnote", "caption", "textsuperscript", "textsubscript",
    "mathrm", "mathit", "mathbf", "text", "num",
)
_SECTION_CMDS = ("part", "chapter", "section", "subsection", "subsubsection", "paragraph", "subparagraph", "title")
_DROP_CMDS = (
    "label", "url", "includegraphics", "input", "include", "bibliography", "bibliographystyle",
    "usepackage", "documentclass", "graphicspath", "hypersetup", "setlength", "addtolength",
    "vspace", "hspace", "newcommand", "renewcommand", "providecommand", "DeclareMathOperator",
    "addbibresource", "pagestyle", "thispagestyle", "setcounter", "addcontentsline", "nocite",
)
_STRUCTURAL = {
    "noindent", "centering", "par", "newline", "newpage", "clearpage", "small", "footnotesize",
    "scriptsize", "large", "Large", "LARGE", "normalsize", "tiny", "huge", "Huge", "raggedright",
    "raggedleft", "maketitle", "tableofcontents", "appendix", "bf", "it", "em", "rm", "sf", "tt", "sc",
    "hline", "toprule", "midrule", "bottomrule", "cline", "linewidth", "textwidth", "columnwidth",
    "protect", "relax", "xspace", "quad", "qquad", "smallskip", "medskip", "bigskip", "indent",
    "hfill", "vfill", "null", "and", "item", "bibitem", "phantom", "strut", "allowbreak", "frenchspacing",
}


def strip_tex(text: str) -> str:
    """LaTeX source -> plain prose with the same number of lines."""
    t = strip_comments_tex(text)
    t = re.sub(r"\\%", "%", t)
    t = re.sub(r"\\&", "&", t)
    t = re.sub(r"\\_", "_", t)
    t = re.sub(r"\\#", "#", t)
    t = re.sub(r"\\\$", "USD", t)
    envs = "|".join(_DROP_ENVS)
    t = _sub_keep(rf"\\begin\{{({envs})\*?\}}.*?\\end\{{\1\*?\}}", " ", t, re.DOTALL)
    t = _sub_keep(r"\\\[.*?\\\]|\$\$.*?\$\$", " MATH ", t, re.DOTALL)

    def _inline_math(m: re.Match) -> str:
        inner = m.group(1) or m.group(2) or ""
        inner = re.sub(r"\\[a-zA-Z]+\*?", " ", inner)
        return re.sub(r"[{}]", "", inner)

    t = _sub_keep(r"(?<!\\)\$(.+?)(?<!\\)\$|\\\((.+?)\\\)", _inline_math, t, re.DOTALL)
    t = _sub_keep(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{[^}]*\}", "[cite]", t)
    t = _sub_keep(r"\\(?:ref|eqref|autoref|cref|Cref|pageref|nameref|vref)\*?\{[^}]*\}", "1", t)
    t = _sub_keep(r"\\href\{[^}]*\}\{([^{}]*)\}", r"\1", t)
    t = _sub_keep(r"\\(?:textcolor|colorbox)\{[^}]*\}\{([^{}]*)\}", r"\1", t)
    t = _sub_keep(r"\\(?:SI|qty)\{([^}]*)\}\{([^}]*)\}", r"\1 \2", t)
    t = _sub_keep(r"\\(?:si|unit)\{([^}]*)\}", r"\1", t)
    drops = "|".join(_DROP_CMDS)
    t = _sub_keep(rf"\\(?:{drops})\*?(?:\[[^\]]*\])*(?:\{{[^{{}}]*\}})*", "", t)
    secs = "|".join(_SECTION_CMDS)
    keeps = "|".join(_KEEP_TEXT_CMDS)
    for _ in range(8):
        before = t
        t = _sub_keep(rf"\\(?:{secs})\*?(?:\[[^\]]*\])?\{{([^{{}}]*)\}}", r"\1. ", t)
        t = _sub_keep(rf"\\(?:{keeps})\*?(?:\[[^\]]*\])?\{{([^{{}}]*)\}}", r"\1", t)
        if t == before:
            break
    t = re.sub(r"\\begin\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", t)
    t = re.sub(r"\\end\{[^}]*\}", " ", t)
    t = t.replace("---", "\u2014").replace("--", "\u2013")
    t = re.sub(r"\\textemdash\b", "\u2014", t)
    t = re.sub(r"\\textendash\b", "\u2013", t)
    t = re.sub(r"\\(?:ldots|dots)\b", "...", t)
    t = re.sub(r"\\\\(?:\[[^\]]*\])?", " ", t)
    t = re.sub(r"\\[ ,;:!]", " ", t)
    t = t.replace("~", " ").replace("``", '"').replace("''", '"')

    def _cmd(m: re.Match) -> str:
        return "" if m.group(1) in _STRUCTURAL else "NUM"

    t = re.sub(r"\\([a-zA-Z@]+)\*?", _cmd, t)
    t = re.sub(r"\[[^\]\n]*\]\{", "{", t)
    return re.sub(r"[{}]", "", t)


def strip_md(text: str) -> str:
    t = _sub_keep(r"```.*?```|~~~.*?~~~", " ", text, re.DOTALL)
    t = _sub_keep(r"<!--.*?-->", " ", t, re.DOTALL)
    t = re.sub(r"`([^`\n]*)`", r"\1", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[@[^\]]*\]", "[cite]", t)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"(?m)^#{1,6}\s*(.*)$", r"\1.", t)
    return t.replace("---", "\u2014")


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_docx(path: Path) -> str:
    """Body paragraphs of a .docx, one per line, separated by blank lines, so
    paragraph k sits on line 2k-1. Text deleted under tracked changes is
    skipped; inserted text is kept."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter(_W + "p"):
        parts = []
        for el in p.iter():
            if el.tag == _W + "t" and el.text:
                parts.append(el.text)
            elif el.tag in (_W + "tab", _W + "br"):
                parts.append(" ")
        paras.append("".join(parts).replace("\n", " "))
    return "\n\n".join(paras) + "\n"


def read_source(path: Path) -> str:
    if kind_of(path) == "docx":
        return read_docx(path)
    return path.read_text(encoding="utf-8", errors="replace")


def kind_of(path: Path) -> str:
    suf = path.suffix.lower()
    if suf == ".docx":
        return "docx"
    if suf in (".tex", ".ltx"):
        return "tex"
    if suf in (".md", ".qmd", ".rmd", ".markdown"):
        return "md"
    return "txt"


def to_prose(text: str, kind: str) -> str:
    if kind == "tex":
        return strip_tex(text)
    if kind == "md":
        return strip_md(text)
    return text


# Segmentation

_ABBREV = re.compile(
    r"\b(?:e\.g|i\.e|et al|Fig|Figs|Eq|Eqs|vs|cf|approx|ca|No|Ref|Refs|Tab|Sect|Sec|resp|Dr|Prof|etc|viz|Suppl|Ch|pp|vol)\.",
)
_SENT_END = re.compile(r"[.!?][\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])")
_WORD = re.compile(r"[A-Za-z][A-Za-z'\u2019-]*")


@dataclass
class Sentence:
    start: int
    end: int
    text: str
    para: int


def segment(prose: str) -> list[Sentence]:
    protected = _ABBREV.sub(lambda m: m.group(0)[:-1].replace(".", "\u2024") + "\u2024", prose)
    sentences: list[Sentence] = []
    for p_idx, pm in enumerate(re.finditer(r"(?:[^\n]|\n(?!\s*\n))+", protected)):
        p_start = pm.start()
        block = pm.group(0)
        cut = 0
        bounds = [m.end() for m in _SENT_END.finditer(block)] + [len(block)]
        for b in bounds:
            raw = block[cut:b]
            s_text = prose[p_start + cut:p_start + b].strip()
            if _WORD.search(s_text):
                lead = len(raw) - len(raw.lstrip())
                sentences.append(Sentence(p_start + cut + lead, p_start + b, s_text, p_idx))
            cut = b
    return sentences


class LineMap:
    def __init__(self, text: str):
        self.nl = [i for i, c in enumerate(text) if c == "\n"]

    def line(self, offset: int) -> int:
        return bisect.bisect_right(self.nl, offset - 1) + 1


def words(s: str) -> int:
    return len(_WORD.findall(s))


# Checks

_ADJ = r"[A-Za-z-]+(?:ive|al|ous|ful|ic|ent|ant|able|ible|less|ary)"
_TRIAD = re.compile(rf"\b{_ADJ},\s+{_ADJ},?\s+(?:and|or)\s+{_ADJ}\b", re.IGNORECASE)


def _sentence_at(sentences: list[Sentence], starts: list[int], offset: int) -> Sentence | None:
    i = bisect.bisect_right(starts, offset) - 1
    if 0 <= i < len(sentences) and offset < sentences[i].end:
        return sentences[i]
    return None


def check_lexicon(prose, sentences, lm, fname, lex) -> list[Finding]:
    out = []
    starts = [s.start for s in sentences]
    for rule in lex["rules"]:
        for m in rule["_re"].finditer(prose):
            sent = _sentence_at(sentences, starts, m.start())
            context = sent.text if sent else prose[max(0, m.start() - 200):m.end() + 200]
            if rule["_allow"] and rule["_allow"].search(context):
                continue
            out.append(Finding(fname, lm.line(m.start()), rule["level"], rule["id"],
                               " ".join(m.group(0).split()), rule["say"]))
    return out


def check_attribution(sentences, lm, fname, lex) -> list[Finding]:
    """Sentences that attribute something to others but carry no citation."""
    cues = lex.get("attribution_cues")
    if not cues:
        return []
    cue_re = re.compile(cues, re.IGNORECASE)
    cite_re = re.compile(lex["citation_markers"])
    out = []
    for s in sentences:
        m = cue_re.search(s.text)
        if m and not cite_re.search(s.text):
            out.append(Finding(fname, lm.line(s.start), "review", "uncited-attribution", m.group(0),
                               "Attributes a claim to others without a citation: cite the source, "
                               "or write [CITE: ...] if it is not in the project."))
    return out


def check_structure(prose, sentences, lm, fname, lex, stats: FileStats) -> list[Finding]:
    out: list[Finding] = []
    conn = re.compile(r"^[\"'(]?(?:%s)\b" % "|".join(map(re.escape, lex["connectors"])))
    closers = re.compile(r"^[\"'(]?(?:%s)\b" % "|".join(map(re.escape, lex["paragraph_closers"])))
    bare = re.compile(r"^(?:This|These|That|Those)\s+(?:%s)\b" % "|".join(lex["bare_demonstrative_verbs"]))

    conn_hits = [s for s in sentences if conn.search(s.text)]
    stats.connectors = len(conn_hits)
    for a, b in zip(sentences, sentences[1:]):
        if conn.search(a.text) and conn.search(b.text) and a.para == b.para:
            out.append(Finding(fname, lm.line(b.start), "review", "connector-chain", b.text.split()[0],
                               "Two sentences in a row open with a connector; let the logic carry the link."))
    if len(sentences) >= 8 and len(conn_hits) / len(sentences) > 0.12:
        lines = ", ".join(str(lm.line(s.start)) for s in conn_hits)
        out.append(Finding(fname, lm.line(conn_hits[0].start), "review", "connector-density",
                           f"{len(conn_hits)}/{len(sentences)} sentences",
                           f"Too many sentence-initial connectors (lines {lines}). Most can go."))

    dashes = [m.start() for m in re.finditer(r"\u2014|\s\u2013\s", prose)]
    stats.em_dashes = len(dashes)
    if dashes and stats.words and len(dashes) * 1000 / stats.words > 3:
        lines = ", ".join(sorted({str(lm.line(d)) for d in dashes}))
        out.append(Finding(fname, lm.line(dashes[0]), "review", "em-dash-density",
                           f"{len(dashes)} dashes / {stats.words} words",
                           f"Dash-heavy prose reads as generated (lines {lines}). Use commas, parentheses or two sentences."))

    for m in _TRIAD.finditer(prose):
        out.append(Finding(fname, lm.line(m.start()), "review", "adjective-triad", m.group(0),
                           "Three stacked adjectives: keep the one the evidence supports."))

    by_para: dict[int, list[Sentence]] = {}
    for s in sentences:
        by_para.setdefault(s.para, []).append(s)
    for group in by_para.values():
        if len(group) >= 3 and closers.search(group[-1].text):
            out.append(Finding(fname, lm.line(group[-1].start), "review", "summary-closer", group[-1].text.split(",")[0],
                               "Paragraph ends by summarising itself; end on the point instead."))

    long_ones = []
    for s in sentences:
        m = bare.search(s.text)
        if m and s.text[m.end():m.end() + 1] != ",":
            out.append(Finding(fname, lm.line(s.start), "info", "bare-demonstrative", m.group(0),
                               "Name the noun: 'This drop shows', not 'This shows'."))
        n = words(s.text)
        if n > LONG_SENTENCE:
            long_ones.append((lm.line(s.start), n))
    if long_ones:
        where = ", ".join(f"{ln} ({n}w)" for ln, n in long_ones)
        out.append(Finding(fname, long_ones[0][0], "review", "long-sentence",
                           f"{len(long_ones)} sentence(s) over {LONG_SENTENCE} words",
                           f"Split them or bring subject and verb to the front: lines {where}."))

    lens = [words(s.text) for s in sentences if words(s.text) >= MIN_STAT_WORDS]
    if lens:
        stats.mean_len = round(statistics.fmean(lens), 1)
        stats.sd_len = round(statistics.pstdev(lens), 1)
        stats.cv_len = round(stats.sd_len / stats.mean_len, 2) if stats.mean_len else 0.0
        if len(lens) >= 8 and stats.cv_len < 0.35:
            out.append(Finding(fname, 1, "review", "monotone-rhythm", f"cv {stats.cv_len}",
                               f"Sentence lengths barely vary (mean {stats.mean_len}, sd {stats.sd_len}); "
                               "mix short statements of findings with longer explanatory sentences."))
    return out


_CITE = re.compile(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
_PLACEHOLDER = re.compile(r"\[(?:CITE|VALUE|TODO|CITATION NEEDED|REF)\b[^\]]*\]|\\(?:TODO|todo)\b", re.IGNORECASE)


def check_citations(raw, lm, fname, bib_keys: set[str] | None, kind: str) -> list[Finding]:
    out = []
    if kind == "tex" and bib_keys is not None:
        for m in _CITE.finditer(raw):
            for key in (k.strip() for k in m.group(1).split(",")):
                if key and key not in bib_keys:
                    out.append(Finding(fname, lm.line(m.start()), "blocking", "missing-bib-key", key,
                                       "Cited key is not in the bibliography: a typo or an invented reference."))
    for m in _PLACEHOLDER.finditer(raw):
        out.append(Finding(fname, lm.line(m.start()), "info", "placeholder", m.group(0)[:80],
                           "Placeholder left for the authors to fill."))
    return out


def read_bib_keys(paths: list[Path]) -> set[str]:
    keys: set[str] = set()
    for p in paths:
        keys |= set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", p.read_text(encoding="utf-8", errors="replace")))
    return keys


_TOKEN = re.compile(r"\b[A-Za-z0-9]+\b")
_DEF = re.compile(r"\(\s*([A-Za-z0-9]+?)s?\s*[),;]")
_ROMAN = re.compile(r"^[IVXLC]+$")


def is_acronym(tok: str) -> bool:
    caps = sum(c.isupper() for c in tok)
    letters = sum(c.isalpha() for c in tok)
    return (caps >= 2 and letters >= 2 and caps / letters >= 0.5 and not tok[0].isdigit()
            and not _ROMAN.match(tok) and tok != "NUM")


class AcronymTracker:
    def __init__(self, known: set[str]):
        self.known = set(known)
        self.defined: dict[str, tuple[str, int]] = {}
        self.first_use: dict[str, tuple[str, int, int]] = {}
        self.redefined: list[tuple[str, str, int]] = []
        self._order = 0

    def scan(self, prose: str, lm: LineMap, fname: str, report_uses: bool = True):
        events = []
        for m in _DEF.finditer(prose):
            if is_acronym(m.group(1)):
                events.append((m.start(1), "def", m.group(1)))
        def_spans = {m.start(1) for m in _DEF.finditer(prose)}
        if report_uses:
            for m in _TOKEN.finditer(prose):
                tok = m.group(0)
                if m.start() in def_spans or not is_acronym(tok):
                    continue
                events.append((m.start(), "use", tok))
        for off, kind, tok in sorted(events):
            base = tok[:-1] if tok.endswith("s") and is_acronym(tok[:-1]) else tok
            if kind == "def":
                if base in self.defined and report_uses:
                    self.redefined.append((base, fname, lm.line(off)))
                self.defined.setdefault(base, (fname, lm.line(off)))
            elif base not in self.known and base not in self.defined and base not in self.first_use:
                self._order += 1
                self.first_use[base] = (fname, lm.line(off), self._order)

    def findings(self) -> list[Finding]:
        out = []
        for acr, (fname, line, _) in sorted(self.first_use.items(), key=lambda kv: kv[1][2]):
            if acr in self.defined:
                dfile, dline = self.defined[acr]
                out.append(Finding(fname, line, "review", "acronym-before-definition", acr,
                                   f"Used before it is defined ({dfile}:{dline})."))
            else:
                out.append(Finding(fname, line, "review", "acronym-undefined", acr,
                                   "Never defined in these files; define at first use, or pass --known if it needs no definition."))
        for acr, fname, line in self.redefined:
            out.append(Finding(fname, line, "info", "acronym-redefined", acr,
                               "Defined more than once; fine across abstract and body, not within the body."))
        return out


def check_numbers(raw_nocomments: str, fname: str) -> list[Finding]:
    t = raw_nocomments
    t = _sub_keep(r"\\begin\{(tabular\w*|longtable|tabu)\*?\}.*?\\end\{\1\*?\}", " ", t, re.DOTALL)
    t = _sub_keep(r"\\(?:includegraphics|label|ref|eqref|cref|Cref|autoref|pageref|[a-zA-Z]*cite[a-zA-Z]*|url|href|input|"
                  r"include|vspace|hspace|setlength|addtolength|newcommand|renewcommand|providecommand|"
                  r"setcounter|resizebox|scalebox)\*?(?:\[[^\]]*\])*(?:\{[^{}]*\})*", " ", t)
    t = _sub_keep(r"\[[^\]\n]*(?:width|height|scale|angle)[^\]\n]*\]", " ", t)
    t = _sub_keep(r"\d*\.?\d+\s*(?:pt|cm|mm|em|ex|in|bp)\b|\d*\.?\d+\s*\\(?:textwidth|linewidth|columnwidth|textheight)", " ", t)
    lm = LineMap(t)
    out = []
    for m in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?\s*\\%|(?<![\w.\\])\d+\.\d+(?![\w.])", t):
        out.append(Finding(fname, lm.line(m.start()), "review", "typed-value", m.group(0),
                           "Typed value: take it from the generated macro, or confirm its source."))
    return out


def lint_files(paths: list[Path], context: list[Path] | None = None, bib: list[Path] | None = None,
               numbers: bool = False, known: set[str] | None = None, max_words: int | None = None,
               lexicon: dict | None = None) -> Report:
    lex = lexicon or load_lexicon()
    report = Report()
    bib_keys = read_bib_keys(bib) if bib else None
    acr = AcronymTracker(set(lex.get("known_acronyms", [])) | (known or set()))
    for p in context or []:
        raw = read_source(p)
        acr.scan(to_prose(raw, kind_of(p)), LineMap(raw), str(p), report_uses=False)
    for p in paths:
        raw = read_source(p)
        kind = kind_of(p)
        first = len(report.findings)
        prose = to_prose(raw, kind)
        lm = LineMap(prose)
        sentences = segment(prose)
        st = FileStats(str(p), words=words(prose), sentences=len(sentences))
        report.findings += check_lexicon(prose, sentences, lm, str(p), lex)
        report.findings += check_structure(prose, sentences, lm, str(p), lex, st)
        report.findings += check_attribution(sentences, lm, str(p), lex)
        report.findings += check_citations(raw if kind != "tex" else strip_comments_tex(raw), LineMap(raw), str(p), bib_keys, kind)
        if numbers and kind == "tex":
            report.findings += check_numbers(strip_comments_tex(raw), str(p))
        if max_words and st.words > max_words:
            report.findings.append(Finding(str(p), 1, "review", "over-length", f"{st.words} words",
                                           f"Over the {max_words}-word limit."))
        acr.scan(prose, lm, str(p))
        report.stats.append(st)
        if kind == "docx":
            for f in report.findings[first:]:
                f.line = (f.line + 1) // 2
    docx_files = {str(p) for p in paths + list(context or []) if kind_of(p) == "docx"}
    for f in acr.findings():
        if f.file in docx_files:
            f.line = (f.line + 1) // 2
        report.findings.append(f)
    order = {lvl: i for i, lvl in enumerate(LEVELS)}
    report.findings.sort(key=lambda f: (order[f.level], f.file, f.line))
    return report


def format_report(report: Report) -> str:
    total_words = sum(s.words for s in report.stats)
    total_sent = sum(s.sentences for s in report.stats)
    lines = [f"lint_prose: {len(report.stats)} file(s), {total_words} words, {total_sent} sentences"]
    for lvl in LEVELS:
        group = [f for f in report.findings if f.level == lvl]
        if not group:
            continue
        lines.append(f"\n{lvl.upper()} ({len(group)})")
        for f in group:
            where = f"{f.file} \u00b6{f.line}" if f.file.endswith(".docx") else f"{f.file}:{f.line}"
            lines.append(f"  {where}  [{f.rule}] \"{f.match}\" - {f.message}")
    lines.append("\nSTATS")
    for s in report.stats:
        per_k = s.em_dashes * 1000 / s.words if s.words else 0
        lines.append(f"  {s.file}: {s.words} words, {s.sentences} sentences, length mean {s.mean_len} "
                     f"sd {s.sd_len} (cv {s.cv_len}), dashes {per_k:.1f}/1000 words, "
                     f"sentence-initial connectors {s.connectors}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--context", nargs="*", type=Path, default=[], help="scanned for acronym definitions only")
    ap.add_argument("--bib", nargs="*", type=Path, default=None)
    ap.add_argument("--numbers", action="store_true", help="flag typed decimals/percentages (macro-driven projects)")
    ap.add_argument("--known", default="", help="comma-separated acronyms that need no definition")
    ap.add_argument("--max-words", type=int, default=None)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args(argv)
    missing = [p for p in [*args.files, *args.context, *(args.bib or [])] if not p.is_file()]
    if missing:
        print("not found: " + ", ".join(map(str, missing)), file=sys.stderr)
        return 2
    known = {k.strip() for k in args.known.split(",") if k.strip()}
    report = lint_files(args.files, args.context, args.bib, args.numbers, known, args.max_words)
    print(format_report(report))
    if args.json:
        args.json.write_text(json.dumps({"findings": [asdict(f) for f in report.findings],
                                         "stats": [asdict(s) for s in report.stats]}, indent=2), encoding="utf-8")
    return 1 if report.blocking() else 0


if __name__ == "__main__":
    sys.exit(main())
