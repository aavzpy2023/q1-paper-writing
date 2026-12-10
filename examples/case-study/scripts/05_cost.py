"""Computational cost of each model: wall-clock time per outer fold, tuning included.

Input:  results/02_fold_scores.csv
Output: results/05_cost.csv, latex/05_cost_variables.tex
"""
import pandas as pd

from common import RESULTS, write_macros


def main() -> None:
    s = pd.read_csv(RESULTS / "02_fold_scores.csv")
    cost = s.groupby("model")["seconds"].agg(["mean", "std"]).reset_index()
    cost.to_csv(RESULTS / "05_cost.csv", index=False)
    per_model = cost.set_index("model")["mean"]
    write_macros("05_cost", {
        "ForestSecondsPerFold": f"{per_model['random_forest']:.1f}",
        "RidgeSecondsPerFold": f"{per_model['ridge']:.1f}",
        "CostFactor": f"{per_model['random_forest'] / per_model['ridge']:.1f}",
    })


if __name__ == "__main__":
    main()
