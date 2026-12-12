"""Figure 1: the paired per-fold comparison that the statistics section tests.

Input:  results/02_fold_scores.csv, results/03_paired_tests.csv
Output: figures/fig01_paired_folds.pdf, its .prov.json sidecar, and the caption as
        plain text for the figure lint. The manuscript's caption is the same text with
        the numbers as macros.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import N_OUTER, RESULTS, ROOT, SEED

FIGURES = ROOT / "figures"
# The a4 text block of paper/paper.tex: 210 mm less the two 25 mm margins. The case study
# targets no journal, so the width comes from the manuscript's own geometry.
WIDTH_MM = 160.0
MODEL_LABEL = {"ridge": "Ridge", "random_forest": "Random forest"}


def style_dir() -> Path:
    """The paper-figures skill's scripts folder: in this repository, or wherever it is installed."""
    candidates = [Path(p) for p in (os.environ.get("PAPER_FIGURES_DIR", ""),) if p]
    candidates += [Path(__file__).resolve().parents[3] / "skills" / "paper-figures",
                   Path.home() / ".claude" / "skills" / "paper-figures"]
    for candidate in candidates:
        if (candidate / "scripts" / "paper_style.py").is_file():
            return candidate / "scripts"
    raise SystemExit("paper_style.py not found: set PAPER_FIGURES_DIR to the paper-figures skill")


sys.path.insert(0, str(style_dir()))
import paper_style as ps  # noqa: E402


def panel_pairs(ax, scores: pd.DataFrame, split: str, styles: list[dict]) -> None:
    """One split: every fold's two R2 values, joined, so the pairing stays visible."""
    wide = scores[scores["split"] == split].pivot(index="fold", columns="model", values="r2")
    for _, row in wide.iterrows():
        ax.plot([0, 1], [row["ridge"], row["random_forest"]], color="0.65", lw=0.5, zorder=1)
    for model, x, style in (("ridge", 0, styles[0]), ("random_forest", 1, styles[1])):
        ax.plot([x] * len(wide), wide[model], linestyle="none", marker=style["marker"],
                color=style["color"], markeredgecolor="white", zorder=2)
    ax.axhline(0, color="0.3", lw=0.5, ls=(0, (3, 2)), zorder=0)
    ax.set_xlim(-0.45, 1.45)
    ax.set_xticks([0, 1], [MODEL_LABEL["ridge"], MODEL_LABEL["random_forest"]])


def panel_difference(ax, scores: pd.DataFrame, tests: pd.DataFrame) -> None:
    """The quantity the paired test is about: one difference per fold, with its interval."""
    rng = np.random.default_rng(SEED)
    for x, split in enumerate(("random", "scaffold")):
        wide = scores[scores["split"] == split].pivot(index="fold", columns="model", values="r2")
        diff = wide["random_forest"] - wide["ridge"]
        ax.plot(x + rng.uniform(-0.09, 0.09, len(diff)), diff, linestyle="none", marker="o",
                markersize=3.0, color="0.45", markeredgecolor="white", zorder=2)
        row = tests[tests["split"] == split].iloc[0]
        # Black, not a series colour: this is a summary of the points beside it, and a
        # model's colour here would read as a third model.
        ax.errorbar(x + 0.26, row["hl_shift"],
                    yerr=[[row["hl_shift"] - row["ci_low"]], [row["ci_high"] - row["hl_shift"]]],
                    fmt="D", markersize=3.0, color="black", lw=1.0, zorder=3)
    ax.axhline(0, color="0.3", lw=0.5, ls=(0, (3, 2)), zorder=0)
    ax.set_xlim(-0.45, 1.65)
    ax.set_xticks([0.13, 1.13], ["Random", "Scaffold"])


def caption(tests: pd.DataFrame) -> str:
    by_split = tests.set_index("split")
    level = by_split.loc["random", "ci_level"]
    coverage = 100 * by_split.loc["random", "ci_coverage"]
    numbers = {
        split: (by_split.loc[split, "hl_shift"], by_split.loc[split, "ci_low"],
                by_split.loc[split, "ci_high"])
        for split in ("random", "scaffold")
    }
    return (
        "The forest's advantage over ridge holds fold by fold under random splitting and "
        "does not survive scaffold splitting. (a) Random split and (b) scaffold split: the "
        f"$R^2$ of ridge regression and of the random forest on the same {N_OUTER} outer "
        "folds. One grey line joins the two models within a fold, and both panels share the "
        "axis; the dashed line is $R^2 = 0$, the score of predicting the training mean. "
        "(c) The paired difference in $R^2$ (random forest minus ridge), one grey point per "
        "fold. In black, the Hodges-Lehmann median shift with its "
        f"{level:.0f}% distribution-free confidence interval, the interval that belongs to "
        f"the Wilcoxon signed-rank test reported in the text. With {N_OUTER} pairs its "
        f"achieved coverage is {coverage:.1f}%. The interval excludes zero on the random "
        f"split ({numbers['random'][0]:.2f}, {numbers['random'][1]:.2f} to "
        f"{numbers['random'][2]:.2f}) and includes it on the scaffold split "
        f"({numbers['scaffold'][0]:.2f}, {numbers['scaffold'][1]:.2f} to "
        f"{numbers['scaffold'][2]:.2f}). n = {N_OUTER} folds per split. Drawn from "
        "results/02_fold_scores.csv and results/03_paired_tests.csv by scripts/06_figures.py."
    )


def main() -> None:
    scores = pd.read_csv(RESULTS / "02_fold_scores.csv")
    tests = pd.read_csv(RESULTS / "03_paired_tests.csv")
    styles = ps.style_series(2)

    fig, axes = ps.figure(width=WIDTH_MM, height_mm=62.0, ncols=3,
                          gridspec_kw={"width_ratios": [1, 1, 1.15]})
    panel_pairs(axes[0], scores, "random", styles)
    panel_pairs(axes[1], scores, "scaffold", styles)
    # Panels (a) and (b) are read against each other, so they share the axis explicitly.
    r2_all = scores["r2"]
    margin = 0.06 * (r2_all.max() - r2_all.min())
    for ax, title in zip(axes[:2], ("Random split", "Scaffold split")):
        ax.set_ylim(r2_all.min() - margin, r2_all.max() + margin)
        ax.set_title(title)
    axes[0].set_ylabel("$R^2$ per outer fold")
    axes[1].tick_params(labelleft=False)

    panel_difference(axes[2], scores, tests)
    axes[2].set_title("Paired difference")
    axes[2].set_ylabel("$\\Delta R^2$ (forest $-$ ridge)")
    ps.panel_labels(axes)

    path = ps.save(fig, FIGURES / "fig01_paired_folds.pdf",
                   data=[RESULTS / "02_fold_scores.csv", RESULTS / "03_paired_tests.csv"],
                   rows=("all 2 x 2 x 10 fold scores from 02_fold_scores.csv (columns split, "
                         "model, fold, r2) and both rows of 03_paired_tests.csv"),
                   seed=SEED)
    # DUDA: the caption is written twice - here for the figure lint, and in paper/paper.tex
    # with the numbers as macros. Keep them in step when either changes.
    path.with_suffix(".caption.txt").write_text(caption(tests) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
