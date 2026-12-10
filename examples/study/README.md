# The fictitious study behind every example

**Nothing here is real research.** The compounds, results and conclusions were made up to
show what the skill does. The three references in `references.bib` are real papers, cited only
for what they say.

## What the "authors" did

- **Data**: 859 synthetic small molecules with a simulated aqueous solubility (logS).
- **Features**: ECFP4 fingerprints (radius 2, 2048 bits).
- **Models**: random forest and ridge regression.
- **Validation**: nested cross-validation with 10 outer folds, once with scaffold splits and
  once with random splits.
- **Comparison**: paired Wilcoxon signed-rank test over the 10 outer folds, Holm-adjusted.
- **Applicability domain**: a compound is inside the domain when its nearest training
  neighbour has a Tanimoto similarity of at least 0.3.

## What they did not do

There is no external test set, no experimental validation and no comparison with graph neural
networks. A text that claims any of these is overclaiming, and the examples show the skill
catching it.

## Results files

| File | What it holds |
|---|---|
| `model_metrics.csv` | R² and RMSE (mean and SD over the 10 outer folds), per model and split |
| `paired_tests.csv` | Wilcoxon test, number of pairs and Holm-adjusted p, per split |
| `applicability_domain.csv` | number of compounds and RMSE inside and outside the domain |
