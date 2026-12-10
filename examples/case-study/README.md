# Case study: a small solubility paper and the pipeline behind it

A complete, runnable miniature of the kind of project these skills are built for: raw
measurements in, five pipeline steps, a manuscript whose every number is a macro written
by those steps.

> **The data are synthetic.** `data/raw_compounds.csv` was generated, not measured. The
> compounds are real SMILES; the `logS` values are not experimental. Nothing here is a
> finding about solubility. It exists so the reports in `examples/` have something real to
> be run against.

## What is here

| Path | What it is |
| --- | --- |
| `data/raw_compounds.csv` | 887 raw entries: `entry_id`, `smiles`, `logS` |
| `data/dataset.csv` | the modelling set, written by step 01 |
| `scripts/01_prepare.py` | standardise structures, merge repeated measurements |
| `scripts/02_cv.py` | nested 10-fold CV, random forest vs ridge, random and scaffold splits |
| `scripts/03_stats.py` | paired Wilcoxon across folds, Holm correction |
| `scripts/04_domain.py` | applicability domain by Tanimoto nearest neighbour |
| `scripts/05_cost.py` | wall-clock cost per fold |
| `results/*.csv` | every intermediate table the steps write |
| `latex/*_variables.tex` | the macros the manuscript reads |
| `paper/paper.tex` | the manuscript, with no number typed by hand |

## Run it

```bash
# with uv, no environment to set up
uv run --no-project --with-requirements requirements.txt bash run_all.sh

# or in your own environment
pip install -r requirements.txt && bash run_all.sh
```

Then build the manuscript:

```bash
bash paper/build.sh
```

The cross-validation step takes a few minutes. Everything is seeded (`SEED = 7` in
`scripts/common.py`), so a rerun reproduces the same macros, bar the wall-clock timings
in `05_cost`.

## Where the numbers come from

Nothing in `paper/paper.tex` is a literal number except where that is itself the point.
Each step ends by calling `write_macros()` from `scripts/common.py`, which writes a
`latex/<step>_variables.tex` file; the manuscript `\input`s all five. Change the data,
rerun, rebuild, and the manuscript changes with it.
