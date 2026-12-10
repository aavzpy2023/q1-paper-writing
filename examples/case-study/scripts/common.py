"""Paths, features and the macro writer shared by every step."""
from pathlib import Path

import numpy as np
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold

RDLogger.DisableLog("rdApp.*")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
LATEX = ROOT / "latex"
SEED = 7
N_OUTER = 10
FP_RADIUS = 2
FP_BITS = 2048

_GEN = rdFingerprintGenerator.GetMorganGenerator(radius=FP_RADIUS, fpSize=FP_BITS)


def fingerprints(smiles: list[str]) -> list:
    return [_GEN.GetFingerprint(Chem.MolFromSmiles(s)) for s in smiles]


def fp_matrix(fps: list) -> np.ndarray:
    out = np.zeros((len(fps), FP_BITS), dtype=np.uint8)
    for i, fp in enumerate(fps):
        DataStructs.ConvertToNumpyArray(fp, out[i])
    return out


def scaffold_key(smiles: str) -> str:
    mol = Chem.MolFromSmiles(smiles)
    core = MurckoScaffold.GetScaffoldForMol(mol)
    return Chem.MolToSmiles(MurckoScaffold.MakeScaffoldGeneric(core))


def write_macros(name: str, values: dict[str, str]) -> None:
    LATEX.mkdir(exist_ok=True)
    lines = [f"% Written by scripts/{name}.py. Do not edit."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in values.items()]
    (LATEX / f"{name}_variables.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
