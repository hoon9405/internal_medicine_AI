"""LightGBM model wrapper — near-tied competitor to XGBoost (advisor's optional #1).

Different gradient-boosting library, similar architecture family — typically lands
within 0.005-0.02 AUROC of XGBoost. Useful for testing whether Vasopressor's
0/45 strict-reversal result reflects true rank robustness or just family-gap protection.
"""
from __future__ import annotations
import numpy as np
import lightgbm as lgb


class LGBModel:
    name = "lgb"

    def __init__(self, seed: int = 0):
        self.seed = seed
        self.clf = lgb.LGBMClassifier(
            n_estimators=400,
            num_leaves=31,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=seed,
            verbose=-1,
            n_jobs=-1,
        )

    def fit(self, X_train: np.ndarray, y_train: np.ndarray, X_val=None, y_val=None) -> None:
        self.clf.fit(X_train, y_train)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(X)[:, 1]


class XGBShallowModel:
    """Shallow XGBoost — near-tied to LogReg / MLP, distinct from main XGBoost."""
    name = "xgb_shallow"

    def __init__(self, seed: int = 0):
        import xgboost as xgb
        self.seed = seed
        self.clf = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="binary:logistic",
            eval_metric="auc",
            random_state=seed,
            tree_method="hist",
            n_jobs=-1,
        )

    def fit(self, X_train, y_train, X_val=None, y_val=None) -> None:
        self.clf.fit(X_train, y_train)

    def predict_proba(self, X) -> np.ndarray:
        return self.clf.predict_proba(X)[:, 1]
