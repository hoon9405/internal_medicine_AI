"""Flat-feature MLP — third frozen public model family for the audit.

This is the cheapest neural-net baseline that is architecturally distinct from LogReg
and XGBoost. We use it as a stand-in for GRU-D in M2 to keep compute reasonable while
preserving M=3 (which makes PRRR meaningful — with M=2 there are no model-pair rank
flips possible if one model dominates the other on every perturbation).

GRU-D (true time-series) is added as an appendix-only run when hourly chartevents
extraction is in place (see HANDOFF.md / appendix milestone M5).
"""
from __future__ import annotations
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import StandardScaler


class _MLPNet(nn.Module):
    def __init__(self, n_in: int, hidden: int = 64, dropout: float = 0.2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_in, hidden),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, 1),
            nn.Sigmoid(),
        )

    def forward(self, x):
        return self.net(x).squeeze(-1)


class MLPModel:
    name = "mlp"

    def __init__(self, seed: int = 0, hidden: int = 64, dropout: float = 0.2,
                 n_epochs: int = 30, lr: float = 1e-3, batch_size: int = 256,
                 weight_decay: float = 1e-4, device: str | None = None):
        self.seed = seed
        self.hidden = hidden
        self.dropout = dropout
        self.n_epochs = n_epochs
        self.lr = lr
        self.batch_size = batch_size
        self.weight_decay = weight_decay
        torch.manual_seed(seed)
        np.random.seed(seed)
        self.scaler = StandardScaler()
        self.device = torch.device(device) if device else torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model: _MLPNet | None = None

    def fit(self, X_train: np.ndarray, y_train: np.ndarray, X_val=None, y_val=None) -> None:
        Xs = self.scaler.fit_transform(X_train).astype(np.float32)
        y = y_train.astype(np.float32)
        n_in = Xs.shape[1]
        self.model = _MLPNet(n_in, hidden=self.hidden, dropout=self.dropout).to(self.device)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.lr, weight_decay=self.weight_decay)
        loss_fn = nn.BCELoss()

        ds = TensorDataset(torch.from_numpy(Xs), torch.from_numpy(y))
        loader = DataLoader(ds, batch_size=self.batch_size, shuffle=True)

        self.model.train()
        for _ in range(self.n_epochs):
            for xb, yb in loader:
                xb, yb = xb.to(self.device), yb.to(self.device)
                opt.zero_grad()
                p = self.model(xb)
                loss = loss_fn(p, yb)
                loss.backward()
                opt.step()

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("MLP not fit yet")
        Xs = self.scaler.transform(X).astype(np.float32)
        self.model.eval()
        with torch.no_grad():
            p = self.model(torch.from_numpy(Xs).to(self.device)).cpu().numpy()
        return p
