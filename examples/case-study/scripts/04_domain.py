"""Applicability domain: is each test compound close enough to its training fold?

A test compound is inside the domain when its nearest neighbour in the outer training fold has a
Tanimoto similarity of at least 0.3 on ECFP4. Evaluated on the scaffold split.

Input:  data/dataset.csv, results/02_oof.csv
Output: results/04_domain.csv, latex/04_domain_variables.tex
"""
import numpy as np
import pandas as pd
from rdkit import DataStructs

from common import DATA, RESULTS, fingerprints, write_macros

THRESHOLD = 0.3


def main() -> None:
    df = pd.read_csv(DATA / "dataset.csv")
    fps = fingerprints(df["smiles"].tolist())
    oof = pd.read_csv(RESULTS / "02_oof.csv")
    oof = oof[(oof["split"] == "scaffold") & (oof["model"] == "random_forest")].copy()

    nearest = []
    for fold, part in oof.groupby("fold"):
        test_rows = set(part["row"])
        train = [fps[i] for i in range(len(fps)) if i not in test_rows]
        for i in part["row"]:
            nearest.append((i, max(DataStructs.BulkTanimotoSimilarity(fps[i], train))))
    oof = oof.merge(pd.DataFrame(nearest, columns=["row", "nearest_sim"]), on="row")
    oof["inside"] = oof["nearest_sim"] >= THRESHOLD

    rows = []
    for inside, g in oof.groupby("inside"):
        rows.append({"subset": "inside_domain" if inside else "outside_domain", "n": len(g),
                     "rmse": float(np.sqrt(((g["y"] - g["pred"]) ** 2).mean()))})
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "04_domain.csv", index=False)
    inside, outside = out.set_index("subset").loc["inside_domain"], out.set_index("subset").loc["outside_domain"]
    write_macros("04_domain", {
        "DomainThreshold": f"{THRESHOLD}",
        "NInsideDomain": str(int(inside["n"])),
        "NOutsideDomain": str(int(outside["n"])),
        "RmseInsideDomain": f"{inside['rmse']:.2f}",
        "RmseOutsideDomain": f"{outside['rmse']:.2f}",
    })


if __name__ == "__main__":
    main()
