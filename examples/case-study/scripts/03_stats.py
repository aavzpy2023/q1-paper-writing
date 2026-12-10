"""Paired comparison of the two models over the outer folds, Holm-adjusted across the two split types.

Input:  results/02_fold_scores.csv
Output: results/03_paired_tests.csv, latex/03_stats_variables.tex
"""
import pandas as pd
from scipy.stats import wilcoxon

from common import RESULTS, write_macros


def holm(pvalues: list[float]) -> list[float]:
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(pvalues) - rank) * pvalues[i])
        adjusted[i] = min(running, 1.0)
    return adjusted


def main() -> None:
    s = pd.read_csv(RESULTS / "02_fold_scores.csv")
    rows = []
    for split in ("random", "scaffold"):
        wide = s[s["split"] == split].pivot(index="fold", columns="model", values="r2")
        diff = wide["random_forest"] - wide["ridge"]
        stat = wilcoxon(wide["random_forest"], wide["ridge"])
        rows.append({"split": split, "pairs": len(wide), "median_diff": diff.median(),
                     "statistic": stat.statistic, "p_raw": stat.pvalue})
    for row, p in zip(rows, holm([r["p_raw"] for r in rows])):
        row["p_holm"] = p
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "03_paired_tests.csv", index=False)
    write_macros("03_stats", {
        "RandomPHolm": f"{out.loc[out.split == 'random', 'p_holm'].item():.3f}",
        "ScaffoldPHolm": f"{out.loc[out.split == 'scaffold', 'p_holm'].item():.3f}",
    })


if __name__ == "__main__":
    main()
