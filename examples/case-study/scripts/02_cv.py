"""Nested cross-validation of a random forest and ridge regression on ECFP4 fingerprints.

Outer loop: 10 folds, once split at random and once by scaffold (no scaffold in both train and test).
Inner loop: 3-fold grid search on the outer training part only.

Input:  data/dataset.csv
Output: results/02_fold_scores.csv, results/02_oof.csv, latex/02_cv_variables.tex
"""
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, GroupKFold, KFold

from common import DATA, N_OUTER, RESULTS, SEED, fingerprints, fp_matrix, scaffold_key, write_macros

MODELS = {
    # The forest is the slow one, so it gets every core.
    "random_forest": (RandomForestRegressor(n_estimators=200, random_state=SEED, n_jobs=-1),
                      {"max_features": ["sqrt", 0.3], "min_samples_leaf": [1, 3]}, -1),
    "ridge": (Ridge(), {"alpha": [0.1, 1.0, 10.0, 100.0]}, 1),
}


def outer_splits(n: int, groups: np.ndarray):
    yield from (("random", tr, te) for tr, te in KFold(N_OUTER, shuffle=True, random_state=SEED).split(np.zeros(n)))
    yield from (("scaffold", tr, te) for tr, te in GroupKFold(N_OUTER).split(np.zeros(n), groups=groups))


def main() -> None:
    df = pd.read_csv(DATA / "dataset.csv")
    X = fp_matrix(fingerprints(df["smiles"].tolist()))
    y = df["logS"].to_numpy()
    groups = np.array([scaffold_key(s) for s in df["smiles"]])

    scores, oof = [], []
    fold_counter: dict[str, int] = {}
    for split, tr, te in outer_splits(len(df), groups):
        fold = fold_counter[split] = fold_counter.get(split, 0) + 1
        for name, (estimator, grid, n_jobs) in MODELS.items():
            start = time.perf_counter()
            search = GridSearchCV(estimator, grid, cv=KFold(3, shuffle=True, random_state=SEED),
                                  scoring="r2", n_jobs=n_jobs)
            search.fit(X[tr], y[tr])
            pred = search.predict(X[te])
            seconds = time.perf_counter() - start
            scores.append({"split": split, "model": name, "fold": fold, "r2": r2_score(y[te], pred),
                           "rmse": mean_squared_error(y[te], pred) ** 0.5, "seconds": seconds,
                           "best_params": str(search.best_params_)})
            oof += [{"split": split, "model": name, "fold": fold, "row": int(i), "y": float(y[i]), "pred": float(p)}
                    for i, p in zip(te, pred)]
        print(f"{split} fold {fold} done")

    RESULTS.mkdir(exist_ok=True)
    s = pd.DataFrame(scores)
    s.to_csv(RESULTS / "02_fold_scores.csv", index=False)
    pd.DataFrame(oof).to_csv(RESULTS / "02_oof.csv", index=False)

    macros = {}
    for (split, model), g in s.groupby(["split", "model"]):
        key = ("Random" if split == "random" else "Scaffold") + ("Forest" if model == "random_forest" else "Ridge")
        macros[f"{key}RTwoMean"] = f"{g['r2'].mean():.2f}"
        macros[f"{key}RTwoSd"] = f"{g['r2'].std(ddof=1):.2f}"
        macros[f"{key}RmseMean"] = f"{g['rmse'].mean():.2f}"
    macros["NOuterFolds"] = str(N_OUTER)
    write_macros("02_cv", macros)


if __name__ == "__main__":
    main()
