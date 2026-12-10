# Rewriting a Discussion that sounds generated

The request: *"Rewrite the discussion for a Q1 journal, it sounds like ChatGPT."*

`before.md` is a typical generated Discussion: "pivotal", "delve", "robust and superior
performance", a chain of "Moreover / Furthermore / Additionally", and a closing paragraph that
promises everything. It also hides four problems that a wording fix would not catch:

1. it reports R² = 0.76, and the results file says 0.74;
2. it says "significantly" without naming a test;
3. it says the model "generalizes to novel chemical space", and the applicability-domain
   results show the error doubling outside the domain;
4. it attributes a GNN comparison to "previous studies" with no citation.

## Files

| File | What it is |
|---|---|
| `before.md` | the generated draft |
| `after.md` | the rewrite: one point per paragraph, every number from the results, claims on the evidence's rung |
| `lint_before.txt`, `lint_after.txt` | real output of `lint_prose.py`: 12 blocking findings before, none after |
| `values_ledger.csv` | every number in `after.md`, traced to its file, row and column |
| `report.md` | the writing report: corrections of content, tier gaps, the placeholder left for the authors |

## Read the first sentences

The first sentence of each paragraph of `after.md`, read alone, gives the argument:

1. On scaffold splits, the random forest predicted logS with R² = 0.74 ± 0.03 …, against 0.61 ± 0.04 for ridge regression …
2. The random-split scores are the optimistic ones.
3. The model does not extend far from its training set.
4. All 859 compounds and their solubilities are simulated, and no external test set was held out, so these figures describe this data set only.

The first sentences of `before.md` give "machine learning has emerged as a powerful tool",
"previous studies have shown…", and "it is important to note…".

## Commands

```bash
python3 ../../skills/paper-writing/scripts/lint_prose.py before.md --known ECFP4,RMSE,logS
python3 ../../skills/paper-writing/scripts/lint_prose.py after.md --known ECFP4,RMSE,logS
```

*All data in this example are fictitious; see [`../study/`](../study/).*
