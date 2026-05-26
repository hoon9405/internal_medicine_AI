"""Frozen public model wrappers.

All wrappers consume a common feature spec (Mxs flat features for LogReg/XGBoost;
time-series tensor for GRU-D) and expose a uniform API:

    fit(X_train, y_train, X_val, y_val)   -> None
    predict_proba(X) -> np.ndarray
"""
from models.logreg import LogRegModel
from models.xgb import XGBModel
from models.grud import GRUDModel
from models.mlp import MLPModel
from models.lgb import LGBModel, XGBShallowModel

MODELS = {
    "logreg": LogRegModel,
    "xgb": XGBModel,
    "lgb": LGBModel,
    "xgb_shallow": XGBShallowModel,
    "mlp": MLPModel,
    "grud": GRUDModel,
}

__all__ = ["LogRegModel", "XGBModel", "LGBModel", "XGBShallowModel", "MLPModel", "GRUDModel", "MODELS"]
