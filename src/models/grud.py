"""GRU-D — gated recurrent unit with decay for missing values.

Reference: Che et al. 2018, 'Recurrent Neural Networks for Multivariate Time Series with Missing Values'.

This is a minimal reference implementation. For the audit it is sufficient that the
model is a deterministic time-series baseline; we do not modify GRU-D itself.
"""
from __future__ import annotations
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset


class GRUDCell(nn.Module):
    def __init__(self, input_size: int, hidden_size: int):
        super().__init__()
        self.input_size = input_size
        self.hidden_size = hidden_size

        # GRU update / reset / candidate.
        self.W_z = nn.Linear(input_size + hidden_size + input_size, hidden_size)
        self.W_r = nn.Linear(input_size + hidden_size + input_size, hidden_size)
        self.W_h = nn.Linear(input_size + hidden_size + input_size, hidden_size)

        # Decay for inputs and hidden state.
        self.W_dx = nn.Linear(input_size, input_size)
        self.W_dh = nn.Linear(input_size, hidden_size)

    def forward(self, x_t, m_t, dt_t, h_prev, x_mean, x_last):
        # Decay rates.
        gamma_x = torch.exp(-torch.relu(self.W_dx(dt_t)))
        gamma_h = torch.exp(-torch.relu(self.W_dh(dt_t)))

        # Imputation.
        x_hat = m_t * x_t + (1 - m_t) * (gamma_x * x_last + (1 - gamma_x) * x_mean)
        h_decayed = gamma_h * h_prev

        cat = torch.cat([x_hat, h_decayed, m_t], dim=-1)
        z = torch.sigmoid(self.W_z(cat))
        r = torch.sigmoid(self.W_r(cat))
        cat_r = torch.cat([x_hat, r * h_decayed, m_t], dim=-1)
        h_tilde = torch.tanh(self.W_h(cat_r))
        h_new = (1 - z) * h_decayed + z * h_tilde
        return h_new, x_hat


class GRUDNet(nn.Module):
    def __init__(self, input_size: int, hidden_size: int = 64):
        super().__init__()
        self.cell = GRUDCell(input_size, hidden_size)
        self.head = nn.Linear(hidden_size, 1)
        self.hidden_size = hidden_size

    def forward(self, X, M, DT, x_mean):
        # X, M, DT: (B, T, F). x_mean: (F,).
        B, T, F = X.shape
        h = torch.zeros(B, self.hidden_size, device=X.device)
        x_last = torch.zeros(B, F, device=X.device)
        for t in range(T):
            h, x_hat = self.cell(X[:, t], M[:, t], DT[:, t], h, x_mean, x_last)
            x_last = x_hat
        return torch.sigmoid(self.head(h)).squeeze(-1)


class GRUDModel:
    """Wrapper exposing the same fit/predict_proba API as LogReg/XGB.

    Inputs are (B, T, F) tensors with values, masks, and time-deltas packed in the
    last dim by convention: caller passes a flat (B, T*F*3) numpy array and we reshape.
    """

    name = "grud"

    def __init__(self, seed: int = 0, hidden_size: int = 64, n_epochs: int = 20, lr: float = 1e-3, batch_size: int = 256):
        self.seed = seed
        self.hidden_size = hidden_size
        self.n_epochs = n_epochs
        self.lr = lr
        self.batch_size = batch_size
        torch.manual_seed(seed)
        np.random.seed(seed)
        self.model: GRUDNet | None = None
        self.x_mean: torch.Tensor | None = None
        self.input_size: int | None = None
        self.timesteps: int | None = None

    def _unpack(self, X_flat: np.ndarray) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        # Assume caller provides (B, T*F*3) packed as [values | mask | dt].
        if self.input_size is None or self.timesteps is None:
            raise RuntimeError("input_size/timesteps not set; call fit first or set externally.")
        B = X_flat.shape[0]
        F = self.input_size
        T = self.timesteps
        x = X_flat[:, : T * F].reshape(B, T, F).astype(np.float32)
        m = X_flat[:, T * F : 2 * T * F].reshape(B, T, F).astype(np.float32)
        dt = X_flat[:, 2 * T * F : 3 * T * F].reshape(B, T, F).astype(np.float32)
        return torch.from_numpy(x), torch.from_numpy(m), torch.from_numpy(dt)

    def fit(self, X_train: np.ndarray, y_train: np.ndarray, X_val=None, y_val=None, timesteps: int | None = None) -> None:
        if timesteps is None:
            timesteps = 24  # default 24 hourly buckets
        self.timesteps = timesteps
        flat_dim = X_train.shape[1]
        if flat_dim % (3 * timesteps) != 0:
            raise ValueError(f"flat dim {flat_dim} not divisible by 3*timesteps={3 * timesteps}")
        self.input_size = flat_dim // (3 * timesteps)

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = GRUDNet(self.input_size, self.hidden_size).to(device)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        loss_fn = nn.BCELoss()

        x, m, dt = self._unpack(X_train)
        y = torch.from_numpy(y_train.astype(np.float32))
        self.x_mean = (x * m).sum(dim=(0, 1)) / m.sum(dim=(0, 1)).clamp(min=1)
        self.x_mean = self.x_mean.to(device)

        ds = TensorDataset(x, m, dt, y)
        loader = DataLoader(ds, batch_size=self.batch_size, shuffle=True)

        for _ in range(self.n_epochs):
            self.model.train()
            for xb, mb, dtb, yb in loader:
                xb, mb, dtb, yb = xb.to(device), mb.to(device), dtb.to(device), yb.to(device)
                opt.zero_grad()
                p = self.model(xb, mb, dtb, self.x_mean)
                loss = loss_fn(p, yb)
                loss.backward()
                opt.step()

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.model is None or self.x_mean is None:
            raise RuntimeError("Model not fit yet.")
        device = next(self.model.parameters()).device
        x, m, dt = self._unpack(X)
        x, m, dt = x.to(device), m.to(device), dt.to(device)
        self.model.eval()
        with torch.no_grad():
            p = self.model(x, m, dt, self.x_mean).cpu().numpy()
        return p
