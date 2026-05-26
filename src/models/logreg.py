"""LogReg with frozen hyperparameters (selected once on default cohort, no per-perturbation tuning)."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


class LogRegModel:
    name = "logreg"

    def __init__(self, seed: int = 0):
        self.seed = seed
        self.scaler = StandardScaler()
        self.clf = LogisticRegression(
            penalty="l2",
            C=1.0,
            solver="liblinear",
            random_state=seed,
            max_iter=1000,
        )

    def fit(self, X_train: np.ndarray, y_train: np.ndarray, X_val=None, y_val=None) -> None:
        Xs = self.scaler.fit_transform(X_train)
        self.clf.fit(Xs, y_train)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        Xs = self.scaler.transform(X)
        return self.clf.predict_proba(Xs)[:, 1]
