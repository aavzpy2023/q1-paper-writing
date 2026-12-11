"""Simulate the raw data set: small molecules and an aqueous solubility (logS) for each.

Everything is synthetic. Molecules are enumerated from ring cores and substituents; logS comes from
a function of RDKit descriptors plus noise. Some compounds were "measured twice" and enter the raw
file twice, as happens when data sets are merged.

The seed is fixed, so this writes the same file every time. Run it with a directory argument to
write elsewhere: python 00_make_data.py /tmp/check

Output: <root>/data/raw_compounds.csv (entry_id, smiles, logS)
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors

RDLogger.DisableLog("rdApp.*")
import sys

# argv[1] lets a reviewer regenerate into a throwaway directory instead of overwriting data/.
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
SEED = 20261210

CORES = [
    "c1ccc({a})cc1{b}", "c1cc({a})ncc1{b}", "c1cc({a})sc1{b}", "c1cc({a})oc1{b}", "c1nc({a})ncc1{b}",
    "c1ccc2cc({a})ccc2c1{b}", "c1ccc2[nH]c({a})cc2c1{b}", "c1ccc2nc({a})ccc2c1{b}", "C1CCC({a})CC1{b}",
    "C1CN({a})CCC1{b}", "C1COCC({a})N1{b}", "c1cc({a})n(C)c1{b}", "c1c({a})nc2ccccn12{b}",
    "O=C1CCC({a})N1{b}", "c1ccc(-c2ccc({a})cc2)cc1{b}", "c1cnc({a})s1{b}", "C1CC({a})CC1{b}",
    "c1ccc(Oc2ccc({a})cc2)cc1{b}", "c1ccc(C(=O)N{a})cc1{b}", "c1ccc(S(=O)(=O)N{a})cc1{b}",
]
SUBS = ["", "F", "Cl", "Br", "C", "CC", "OC", "N", "C(=O)O", "C(=O)N", "C#N", "C(F)(F)F", "[N+](=O)[O-]",
        "S(N)(=O)=O", "c1ccccc1", "CO", "OCC", "N(C)C", "C(C)C", "CCCC", "OC(F)(F)F", "C(=O)C", "NC(C)=O",
        "c1ccncc1", "CCO", "C1CC1", "OCCO", "CCCCC", "SC"]

# Pairs of tautomers: the same compound, written in two forms that canonical SMILES does not merge.
TAUTOMER_PAIRS = [("Oc1ncccc1{a}", "O=c1[nH]cccc1{a}"), ("Oc1ccnc(n1){a}", "O=c1cc[nH]c(n1){a}")]


def attach(template: str, a: str, b: str) -> str | None:
    smi = template.format(a=f"({a})" if a else "", b=f"({b})" if b else "")
    mol = Chem.MolFromSmiles(smi)
    return Chem.MolToSmiles(mol) if mol is not None else None


ACID = Chem.MolFromSmarts("[CX3](=O)[OX2H1]")
BASIC_N = Chem.MolFromSmarts("[NX3;A;!$(N[C,S]=[O,S,N])]")
CARBONYL = Chem.MolFromSmarts("[CX3]=[OX1]")


def signal(mol: Chem.Mol) -> tuple[float, float]:
    """Return the additive part of logS and the non-additive part, kept separate on purpose.

    A model that only sums per-feature contributions can reach the first term. The second needs
    conjunctions (an AND, an XOR) and a turning point, which a linear model on fingerprint bits
    cannot represent however it weights the bits.
    """
    clogp = Crippen.MolLogP(mol)
    mw = Descriptors.MolWt(mol)
    rb = Lipinski.NumRotatableBonds(mol)
    arom = sum(a.GetIsAromatic() for a in mol.GetAtoms()) / mol.GetNumHeavyAtoms()
    hbd = rdMolDescriptors.CalcNumHBD(mol)
    rings = rdMolDescriptors.CalcNumAromaticRings(mol)
    halogens = sum(a.GetSymbol() in ("F", "Cl", "Br") for a in mol.GetAtoms())
    acid = mol.HasSubstructMatch(ACID)
    base = mol.HasSubstructMatch(BASIC_N)
    carbonyl = mol.HasSubstructMatch(CARBONYL)

    additive = 0.4 - 0.30 * clogp - 0.003 * mw + 0.04 * rb - 0.4 * arom
    non_additive = (-0.22 * (clogp - 2.0) ** 2            # solubility falls off on both sides
                    + 1.30 * (halogens > 0 and carbonyl)  # an AND of two substructures
                    - 1.15 * (acid != base)               # an XOR of two substructures
                    + 0.85 * (hbd >= 2 and rings >= 2))
    return additive, non_additive


def simulated_logs(mol: Chem.Mol, rng: np.random.Generator) -> float:
    additive, non_additive = signal(mol)
    return round(float(additive + non_additive + rng.normal(0, 0.45)), 2)


def main() -> None:
    rng = np.random.default_rng(SEED)
    pick = random.Random(SEED)
    seen: dict[str, float] = {}
    while len(seen) < 821:
        smi = attach(pick.choice(CORES), pick.choice(SUBS), pick.choice(SUBS))
        if smi and smi not in seen:
            seen[smi] = simulated_logs(Chem.MolFromSmiles(smi), rng)
    rows = [(smi, v) for smi, v in seen.items()]

    # 26 compounds measured twice under two tautomeric forms (replicate noise 0.05 log units).
    taut_subs = [s for s in SUBS if s][:13]
    for enol, keto in TAUTOMER_PAIRS:
        for s in taut_subs:
            a, b = attach(enol, s, ""), attach(keto, s, "")
            v = simulated_logs(Chem.MolFromSmiles(a), rng)
            rows.append((a, v))
            rows.append((b, round(v + float(rng.normal(0, 0.05)), 2)))

    # 14 entries repeated verbatim from another source, written as non-canonical SMILES.
    for smi, v in pick.sample(rows[:821], 14):
        mol = Chem.MolFromSmiles(smi)
        rows.append((Chem.MolToSmiles(mol, canonical=False, doRandom=True), round(v + float(rng.normal(0, 0.05)), 2)))

    pick.shuffle(rows)
    df = pd.DataFrame(rows, columns=["smiles", "logS"])
    df.insert(0, "entry_id", [f"E{i:04d}" for i in range(1, len(df) + 1)])
    (ROOT / "data").mkdir(parents=True, exist_ok=True)
    df.to_csv(ROOT / "data" / "raw_compounds.csv", index=False)
    print(f"wrote {len(df)} entries")


if __name__ == "__main__":
    main()
