"""XGBoost with frozen hyperparameters."""
import numpy as np
import xgboost as xgb


class XGBModel:
    name = "xgb"

    def __init__(self, seed: int = 0):
        self.seed = seed
        self.clf = xgb.XGBClassifier(
            n_estimators=400,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="binary:logistic",
            eval_metric="auc",
            random_state=seed,
            tree_method="hist",
            n_jobs=-1,
        )

    def fit(self, X_train: np.ndarray, y_train: np.ndarray, X_val=None, y_val=None) -> None:
        eval_set = [(X_val, y_val)] if X_val is not None and y_val is not None else None
        self.clf.fit(
            X_train,
            y_train,
            eval_set=eval_set,
            verbose=False,
        )

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.clf.predict_proba(X)[:, 1]
