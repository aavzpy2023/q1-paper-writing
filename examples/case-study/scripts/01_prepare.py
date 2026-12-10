"""Standardise the raw entries and merge repeated measurements of the same compound.

Input:  data/raw_compounds.csv
Output: data/dataset.csv, latex/01_prepare_variables.tex
"""
import pandas as pd
from rdkit import Chem

from common import DATA, write_macros


def main() -> None:
    raw = pd.read_csv(DATA / "raw_compounds.csv")
    raw["canonical"] = [Chem.MolToSmiles(Chem.MolFromSmiles(s)) for s in raw["smiles"]]
    merged = (raw.groupby("canonical", sort=True)
                 .agg(logS=("logS", "mean"), n_entries=("entry_id", "size"), entry_ids=("entry_id", " ".join))
                 .reset_index()
                 .rename(columns={"canonical": "smiles"}))
    merged["logS"] = merged["logS"].round(2)
    merged.to_csv(DATA / "dataset.csv", index=False)
    write_macros("01_prepare", {
        "NEntries": str(len(raw)),
        "NCompounds": str(len(merged)),
        "NRepeated": str(int((merged["n_entries"] > 1).sum())),
    })
    print(f"{len(raw)} entries -> {len(merged)} distinct compounds")


if __name__ == "__main__":
    main()
