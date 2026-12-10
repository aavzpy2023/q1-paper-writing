# Writing report - Discussion - rewrite

Request: *"Rewrite the discussion for a Q1 journal, it sounds like ChatGPT."* Mode `write`
(rewrite, restructuring allowed). Declared tier: Q1. Format: Markdown, kept.

## What was written
- `after.md`: rewrite of `before.md`, 255 words. Every number comes from the study's results
  files and is traced in `values_ledger.csv`.

## Proposed corrections (content, not wording)

The draft made claims its own results contradict. These were not rewritten silently.

| Location | Problem | What the rewrite does |
|---|---|---|
| ¶1 "an R² of 0.76 under scaffold splits" | `model_metrics.csv` gives 0.74 ± 0.03 | uses 0.74 ± 0.03 (ledger V1) |
| ¶1 "significantly outperforming ridge regression" | no test was named | names it: Wilcoxon signed-rank, Holm-adjusted p = 0.004 (`paired_tests.csv`) |
| ¶2 "the model demonstrates that it generalizes to novel chemical space" | outside the applicability domain the RMSE is 1.62 against 0.78 inside (`applicability_domain.csv`): the data show the opposite | states the limit as a finding, with its consequence for users |
| ¶2 "previous studies have shown that fingerprint-based models outperform graph neural networks" | no citation, and no graph model was trained here | keeps the comparison as prior work with a `[CITE: ...]` placeholder, and says it cannot be checked against these results |
| ¶3 "this study has several limitations" | names none | states the two that bound the claims: simulated data, no external test set |

## Tier
Declared Q1; evidence estimate Q2-Q3. Prose is written at Q1 either way; the claims follow the
evidence.

## Gaps for the declared tier
| Severity | Criterion | Gap | What closes it |
|---|---|---|---|
| blocking | C2 Validation design | no external or prospective test set | hold out compounds measured after the models were frozen |
| blocking | C3 Baselines | no graph neural network, no ESOL-style descriptor baseline [@delaney2004] | train both on the same splits |
| advisory | C5 Data | all compounds and labels are simulated | an experimental data set |

## Placeholders for the authors
| Where | Placeholder | What is needed |
|---|---|---|
| `after.md` ¶4 | `[CITE: published comparison of fingerprint models and graph neural networks on small solubility data sets]` | a paper you have read that makes this comparison |

## Lint
- `before.md`: 12 blocking, 11 review (`lint_before.txt`).
- `after.md`: 0 blocking, 0 review; one placeholder left on purpose (`lint_after.txt`).
- Sentence-length variation rose from cv 0.21 to 0.50: the findings are now short
  sentences and the reasoning around them longer.

## Next step
`q1-peer-review` in quick mode on the Discussion, to see whether a referee accepts the
applicability-domain argument.
