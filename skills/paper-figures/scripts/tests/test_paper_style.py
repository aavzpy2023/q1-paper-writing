"""Tests for paper_style.py. Skipped where matplotlib is absent, since the lint and the
references do not need it and the skill must still install."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

import paper_style as ps  # noqa: E402

PT_MM = 25.4 / 72.0


def pdf_width_mm(path: Path) -> float:
    raw = path.read_bytes()
    x0, y0, x1, y1 = (float(v) for v in re.search(
        rb"/MediaBox\s*\[\s*([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)", raw).groups())
    return abs(x1 - x0) * PT_MM


def test_width_resolves_from_the_venue_table():
    assert ps.width_mm("single", "elsevier") == (90.0, "")
    assert ps.width_mm("double", "springer")[0] == 174.0


def test_an_unknown_venue_falls_back_and_says_so():
    mm, note = ps.width_mm("single", "journal-of-nowhere")
    assert mm == 85.0 and "unknown" in note


def test_millimetres_pass_through():
    assert ps.width_mm(88.0) == (88.0, "")


def test_a_bad_width_name_raises():
    with pytest.raises(ValueError):
        ps.width_mm("enormous")


def test_figure_is_opened_at_the_requested_physical_size():
    fig, _ = ps.figure(width="single", height=0.5, venue="elsevier")
    w_in, h_in = fig.get_size_inches()
    assert w_in / ps.MM == pytest.approx(90.0, abs=0.01)
    assert h_in / ps.MM == pytest.approx(45.0, abs=0.01)


def test_the_saved_pdf_is_exactly_the_requested_width(tmp_path):
    """Regression: savefig(bbox='tight') trimmed the figure and changed its physical
    width, which is the one dimension the journal fixes."""
    fig, ax = ps.figure(width="single", height=0.6, venue="elsevier")
    ax.plot([0, 1], [0, 1])
    ax.set_xlabel("a label long enough to push the margins out")
    out = ps.save(fig, tmp_path / "f.pdf")
    assert pdf_width_mm(out) == pytest.approx(90.0, abs=0.05)


def test_save_writes_the_provenance_record(tmp_path):
    data = tmp_path / "scores.csv"
    data.write_text("fold,score\n1,0.8\n", encoding="utf-8")
    fig, ax = ps.figure(width=85)
    ax.plot([0, 1], [1, 0])
    ps.save(fig, tmp_path / "f.pdf", data=[data], rows="all folds", seed=7)
    rec = json.loads((tmp_path / "f.prov.json").read_text())
    assert rec["rows"] == "all folds" and rec["seed"] == 7
    assert rec["inputs"][0]["sha256"] == ps._sha256(data)
    assert rec["size"]["width_mm"] == 85.0
    assert rec["software"]["matplotlib"]


def test_a_missing_input_is_recorded_as_missing(tmp_path):
    fig, _ = ps.figure(width=85)
    ps.save(fig, tmp_path / "f.pdf", data=[tmp_path / "absent.csv"])
    rec = json.loads((tmp_path / "f.prov.json").read_text())
    assert rec["inputs"][0]["missing"] is True


def test_jpeg_is_refused(tmp_path):
    fig, _ = ps.figure(width=85)
    with pytest.raises(ValueError, match="JPEG"):
        ps.save(fig, tmp_path / "f.jpg")


def test_type42_fonts_are_set():
    assert ps.rc()["pdf.fonttype"] == 42
    assert ps.rc()["ps.fonttype"] == 42


def test_rc_can_be_overridden_without_mutating_the_base():
    assert ps.rc({"font.size": 11})["font.size"] == 11
    assert ps.rc()["font.size"] == 8


def test_style_series_encodes_each_series_twice():
    styles = ps.style_series(4)
    assert len({s["color"] for s in styles}) == 4
    assert len({s["marker"] for s in styles}) == 4
    assert len({str(s["linestyle"]) for s in styles}) == 4


def test_panel_labels_letters_every_axis():
    fig, axes = ps.figure(width="double", nrows=1, ncols=3)
    ps.panel_labels(axes)
    texts = ["".join(t.get_text() for t in ax.texts) for ax in axes]
    assert texts == ["(a)", "(b)", "(c)"]
