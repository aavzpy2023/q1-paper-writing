# Discussion

On scaffold splits, the random forest [@breiman2001] predicted logS with R² = 0.74 ± 0.03 over 10 outer folds, against 0.61 ± 0.04 for ridge regression on the same ECFP4 fingerprints [@rogers2010] (Wilcoxon signed-rank test, Holm-adjusted p = 0.004). The forest also led on random splits, 0.83 ± 0.02 against 0.70 ± 0.03. Both models saw the same bits, so the gap is consistent with interactions between substructures that a model linear in the bits cannot represent. Which interactions these are was not tested.

The random-split scores are the optimistic ones. Moving to scaffold splits cost the forest 0.09 in R², the share of its accuracy that came from test compounds whose scaffolds also appeared in training. For a new chemical series, the scaffold-split figure is the one to expect.

The model does not extend far from its training set. For the 46 compounds whose nearest training neighbour had a Tanimoto similarity below 0.3, the RMSE was 1.62 log units, twice the 0.78 of the 813 compounds inside the domain. Predictions for new compounds should therefore carry their similarity to the training set, and those below the threshold should not be used to rank candidates.

All 859 compounds and their solubilities are simulated, and no external test set was held out, so these figures describe this data set only. Earlier comparisons of fingerprint models with graph neural networks on small data sets [CITE: published comparison of fingerprint models and graph neural networks on small solubility data sets] cannot be checked against these results, because no graph model was trained. A prospective test on compounds measured after the models were frozen would show whether the scaffold-split estimate holds.
