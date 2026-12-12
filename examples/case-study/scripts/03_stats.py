"""Paired comparison of the two models over the outer folds, Holm-adjusted across the two split types.

Input:  results/02_fold_scores.csv
Output: results/03_paired_tests.csv, latex/03_stats_variables.tex
"""
from statistics import median

import pandas as pd
from scipy.stats import wilcoxon

from common import RESULTS, write_macros

CI_ALPHA = 0.05


def signed_rank_counts(n: int) -> list[int]:
    """How many of the 2**n sign assignments give each value of the signed-rank statistic."""
    counts = [1]
    for rank in range(1, n + 1):
        shifted = [0] * (len(counts) + rank)
        for value, c in enumerate(counts):
            shifted[value] += c
            shifted[value + rank] += c
        counts = shifted
    return counts


def hodges_lehmann(diff: list[float], alpha: float = CI_ALPHA) -> dict[str, float]:
    """The median shift and the interval that belongs to the signed-rank test.

    The interval is the distribution-free one built from the Walsh averages, so it is the
    interval the Wilcoxon test itself implies rather than one from a normal approximation.
    Its coverage is reported because a discrete statistic cannot hit 1 - alpha exactly.
    """
    d = sorted(diff)
    n = len(d)
    walsh = sorted((d[i] + d[j]) / 2 for i in range(n) for j in range(i, n))
    total = 2 ** n
    cumulative, running = [], 0
    for c in signed_rank_counts(n):
        running += c
        cumulative.append(running / total)
    trim = -1
    for k, p in enumerate(cumulative):
        if p > alpha / 2:
            break
        trim = k
    level = 100 * (1 - alpha)
    if trim < 0:
        return {"hl_shift": median(walsh), "ci_low": walsh[0], "ci_high": walsh[-1],
                "ci_level": level, "ci_coverage": 1.0}
    return {"hl_shift": median(walsh), "ci_low": walsh[trim], "ci_high": walsh[-1 - trim],
            "ci_level": level, "ci_coverage": 1 - 2 * cumulative[trim]}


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
                     "statistic": stat.statistic, "p_raw": stat.pvalue,
                     **hodges_lehmann(diff.tolist())})
    for row, p in zip(rows, holm([r["p_raw"] for r in rows])):
        row["p_holm"] = p
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "03_paired_tests.csv", index=False)
    by_split = out.set_index("split")
    macros = {
        "RandomPHolm": f"{by_split.loc['random', 'p_holm']:.3f}",
        "ScaffoldPHolm": f"{by_split.loc['scaffold', 'p_holm']:.3f}",
        "CILevel": f"{by_split.loc['random', 'ci_level']:.0f}",
        "CICoverage": f"{100 * by_split.loc['random', 'ci_coverage']:.1f}",
    }
    for split, prefix in (("random", "Random"), ("scaffold", "Scaffold")):
        macros[f"{prefix}HLShift"] = f"{by_split.loc[split, 'hl_shift']:.2f}"
        macros[f"{prefix}HLCILow"] = f"{by_split.loc[split, 'ci_low']:.2f}"
        macros[f"{prefix}HLCIHigh"] = f"{by_split.loc[split, 'ci_high']:.2f}"
    write_macros("03_stats", macros)


if __name__ == "__main__":
    main()
