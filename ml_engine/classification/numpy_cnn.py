"""Pure NumPy Convolutional Neural Network (CNN) for local material classification.

Provides real convolutional layers (im2col Conv2D + ReLU + MaxPool2D + Dense +
Softmax) with genuine forward/backward propagation and Adam optimization so the
platform executes a verifiable CNN locally even when PyTorch/TensorFlow are not
installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


def _im2col(x: np.ndarray, kh: int, kw: int, stride: int = 1, pad: int = 0) -> np.ndarray:
    """Transform (N, C, H, W) tensor into columns for fast vectorized convolution."""
    n, c, h, w = x.shape
    if pad > 0:
        x = np.pad(x, ((0, 0), (0, 0), (pad, pad), (pad, pad)), mode="constant")
    out_h = (h + 2 * pad - kh) // stride + 1
    out_w = (w + 2 * pad - kw) // stride + 1
    cols = np.empty((n, c, kh, kw, out_h, out_w), dtype=x.dtype)
    for y in range(kh):
        y_max = y + stride * out_h
        for x_i in range(kw):
            x_max = x_i + stride * out_w
            cols[:, :, y, x_i, :, :] = x[:, :, y:y_max:stride, x_i:x_max:stride]
    return cols.transpose(0, 4, 5, 1, 2, 3).reshape(n * out_h * out_w, -1)


def _col2im(
    cols: np.ndarray, x_shape: tuple[int, int, int, int], kh: int, kw: int, stride: int = 1, pad: int = 0
) -> np.ndarray:
    n, c, h, w = x_shape
    out_h = (h + 2 * pad - kh) // stride + 1
    out_w = (w + 2 * pad - kw) // stride + 1
    cols = cols.reshape(n, out_h, out_w, c, kh, kw).transpose(0, 3, 4, 5, 1, 2)
    img = np.zeros((n, c, h + 2 * pad, w + 2 * pad), dtype=cols.dtype)
    for y in range(kh):
        y_max = y + stride * out_h
        for x_i in range(kw):
            x_max = x_i + stride * out_w
            img[:, :, y:y_max:stride, x_i:x_max:stride] += cols[:, :, y, x_i, :, :]
    if pad > 0:
        return img[:, :, pad:-pad, pad:-pad]
    return img


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / (np.sum(exp, axis=1, keepdims=True) + 1e-12)


@dataclass
class CNNConfig:
    input_size: int = 32
    conv1_filters: int = 8
    conv2_filters: int = 16
    kernel_size: int = 3
    hidden_dim: int = 48
    num_classes: int = 6
    learning_rate: float = 0.008
    weight_decay: float = 1e-4
    seed: int = 42


class NumpyMaterialCNN:
    """Compact 2-block CNN: Conv-ReLU-Pool -> Conv-ReLU-Pool -> GAP/Flatten -> Dense -> Softmax."""

    def __init__(self, config: CNNConfig) -> None:
        self.config = config
        rng = np.random.default_rng(config.seed)
        k = config.kernel_size
        self.params: dict[str, np.ndarray] = {
            "W1": rng.normal(0.0, np.sqrt(2.0 / (3 * k * k)), (config.conv1_filters, 3, k, k)).astype(np.float32),
            "b1": np.zeros(config.conv1_filters, dtype=np.float32),
            "W2": rng.normal(
                0.0, np.sqrt(2.0 / (config.conv1_filters * k * k)), (config.conv2_filters, config.conv1_filters, k, k)
            ).astype(np.float32),
            "b2": np.zeros(config.conv2_filters, dtype=np.float32),
            "W3": rng.normal(
                0.0, np.sqrt(2.0 / (config.conv2_filters * 4)), (config.conv2_filters * 4, config.hidden_dim)
            ).astype(np.float32),
            "b3": np.zeros(config.hidden_dim, dtype=np.float32),
            "W4": rng.normal(0.0, np.sqrt(2.0 / config.hidden_dim), (config.hidden_dim, config.num_classes)).astype(
                np.float32
            ),
            "b4": np.zeros(config.num_classes, dtype=np.float32),
        }
        # Adam state
        self._m = {k: np.zeros_like(v) for k, v in self.params.items()}
        self._v = {k: np.zeros_like(v) for k, v in self.params.items()}
        self._t = 0

    def _conv_forward(
        self, x: np.ndarray, w: np.ndarray, b: np.ndarray, pad: int = 1
    ) -> tuple[np.ndarray, tuple[Any, ...]]:
        n, _, h, width = x.shape
        f, _, kh, kw = w.shape
        cols = _im2col(x, kh, kw, stride=1, pad=pad)
        w_col = w.reshape(f, -1).T
        out = cols @ w_col + b
        out = out.reshape(n, h, width, f).transpose(0, 3, 1, 2)
        return out, (x.shape, cols, w, pad)

    def _conv_backward(
        self, dout: np.ndarray, cache: tuple[Any, ...]
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x_shape, cols, w, pad = cache
        f, _, kh, kw = w.shape
        dout_flat = dout.transpose(0, 2, 3, 1).reshape(-1, f)
        db = dout_flat.sum(axis=0)
        dw = (cols.T @ dout_flat).T.reshape(w.shape)
        dcols = dout_flat @ w.reshape(f, -1)
        dx = _col2im(dcols, x_shape, kh, kw, stride=1, pad=pad)
        return dx, dw, db

    def _maxpool2x2_forward(self, x: np.ndarray) -> tuple[np.ndarray, tuple[Any, ...]]:
        n, c, h, w = x.shape
        out_h, out_w = h // 2, w // 2
        reshaped = x[:, :, : out_h * 2, : out_w * 2].reshape(n, c, out_h, 2, out_w, 2)
        out = reshaped.max(axis=(3, 5))
        return out, (x, reshaped, out)

    def _maxpool2x2_backward(self, dout: np.ndarray, cache: tuple[Any, ...]) -> np.ndarray:
        x, reshaped, out = cache
        mask = reshaped == out[:, :, :, None, :, None]
        grad = mask * dout[:, :, :, None, :, None]
        dx = np.zeros_like(x)
        n, c, out_h, _, out_w, _ = reshaped.shape
        dx[:, :, : out_h * 2, : out_w * 2] = grad.reshape(n, c, out_h * 2, out_w * 2)
        return dx

    def _spatial_pyramid_pool2x2(self, x: np.ndarray) -> tuple[np.ndarray, tuple[int, int, int, int]]:
        """Pool any spatial feature map to a fixed 2x2 grid per channel."""
        n, c, h, w = x.shape
        hm, wm = h // 2, w // 2
        out = np.empty((n, c, 2, 2), dtype=x.dtype)
        out[:, :, 0, 0] = x[:, :, :hm, :wm].mean(axis=(2, 3))
        out[:, :, 0, 1] = x[:, :, :hm, wm:].mean(axis=(2, 3))
        out[:, :, 1, 0] = x[:, :, hm:, :wm].mean(axis=(2, 3))
        out[:, :, 1, 1] = x[:, :, hm:, wm:].mean(axis=(2, 3))
        return out.reshape(n, c * 4), (n, c, h, w)

    def _spatial_pyramid_pool2x2_backward(
        self, dout: np.ndarray, shape: tuple[int, int, int, int]
    ) -> np.ndarray:
        n, c, h, w = shape
        hm, wm = h // 2, w // 2
        dgrid = dout.reshape(n, c, 2, 2)
        dx = np.zeros(shape, dtype=dout.dtype)
        dx[:, :, :hm, :wm] = dgrid[:, :, 0:1, 0:1] / max(1, hm * wm)
        dx[:, :, :hm, wm:] = dgrid[:, :, 0:1, 1:2] / max(1, hm * (w - wm))
        dx[:, :, hm:, :wm] = dgrid[:, :, 1:2, 0:1] / max(1, (h - hm) * wm)
        dx[:, :, hm:, wm:] = dgrid[:, :, 1:2, 1:2] / max(1, (h - hm) * (w - wm))
        return dx

    def forward(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
        """Run forward pass. Input x shape: (N, 3, H, W)."""
        z1, c1_cache = self._conv_forward(x, self.params["W1"], self.params["b1"], pad=1)
        a1 = np.maximum(0.0, z1)
        p1, p1_cache = self._maxpool2x2_forward(a1)

        z2, c2_cache = self._conv_forward(p1, self.params["W2"], self.params["b2"], pad=1)
        a2 = np.maximum(0.0, z2)
        p2, p2_cache = self._maxpool2x2_forward(a2)

        flat, spp_shape = self._spatial_pyramid_pool2x2(p2)
        h1_pre = flat @ self.params["W3"] + self.params["b3"]
        h1 = np.maximum(0.0, h1_pre)
        logits = h1 @ self.params["W4"] + self.params["b4"]
        probs = _softmax(logits)

        cache = {
            "z1": z1,
            "c1_cache": c1_cache,
            "p1_cache": p1_cache,
            "z2": z2,
            "c2_cache": c2_cache,
            "p2_cache": p2_cache,
            "flat": flat,
            "spp_shape": spp_shape,
            "h1_pre": h1_pre,
            "h1": h1,
            "probs": probs,
        }
        return probs, h1, cache

    def backward_and_step(self, y_true: np.ndarray, cache: dict[str, Any], lr: float | None = None) -> float:
        """Compute cross-entropy loss, backpropagate gradients, and update via Adam."""
        probs = cache["probs"]
        n = probs.shape[0]
        eps = 1e-12
        loss = float(-np.mean(np.log(probs[np.arange(n), y_true] + eps)))

        dlogits = probs.copy()
        dlogits[np.arange(n), y_true] -= 1.0
        dlogits /= float(n)

        grads: dict[str, np.ndarray] = {}
        grads["W4"] = cache["h1"].T @ dlogits + self.config.weight_decay * self.params["W4"]
        grads["b4"] = dlogits.sum(axis=0)
        dh1 = dlogits @ self.params["W4"].T
        dh1_pre = dh1 * (cache["h1_pre"] > 0.0)

        grads["W3"] = cache["flat"].T @ dh1_pre + self.config.weight_decay * self.params["W3"]
        grads["b3"] = dh1_pre.sum(axis=0)
        dflat = dh1_pre @ self.params["W3"].T

        dp2 = self._spatial_pyramid_pool2x2_backward(dflat, cache["spp_shape"])
        da2 = self._maxpool2x2_backward(dp2, cache["p2_cache"])
        dz2 = da2 * (cache["z2"] > 0.0)
        dp1, dw2, db2 = self._conv_backward(dz2, cache["c2_cache"])
        grads["W2"] = dw2 + self.config.weight_decay * self.params["W2"]
        grads["b2"] = db2

        da1 = self._maxpool2x2_backward(dp1, cache["p1_cache"])
        dz1 = da1 * (cache["z1"] > 0.0)
        _, dw1, db1 = self._conv_backward(dz1, cache["c1_cache"])
        grads["W1"] = dw1 + self.config.weight_decay * self.params["W1"]
        grads["b1"] = db1

        # Adam update
        step_lr = lr if lr is not None else self.config.learning_rate
        beta1, beta2, adam_eps = 0.9, 0.999, 1e-8
        self._t += 1
        for key in self.params:
            g = np.clip(grads[key], -5.0, 5.0)
            self._m[key] = beta1 * self._m[key] + (1.0 - beta1) * g
            self._v[key] = beta2 * self._v[key] + (1.0 - beta2) * (g * g)
            m_hat = self._m[key] / (1.0 - beta1 ** self._t)
            v_hat = self._v[key] / (1.0 - beta2 ** self._t)
            self.params[key] -= step_lr * m_hat / (np.sqrt(v_hat) + adam_eps)

        return loss

    def fit(
        self,
        x_train: np.ndarray,
        y_train: np.ndarray,
        x_val: np.ndarray | None = None,
        y_val: np.ndarray | None = None,
        epochs: int = 12,
        batch_size: int = 16,
        seed: int = 42,
    ) -> dict[str, list[float]]:
        """Train CNN using mini-batch Adam optimizer and return training history."""
        rng = np.random.default_rng(seed)
        history: dict[str, list[float]] = {
            "train_loss": [],
            "train_accuracy": [],
            "val_loss": [],
            "val_accuracy": [],
        }
        n = x_train.shape[0]
        for epoch in range(epochs):
            perm = rng.permutation(n)
            epoch_losses: list[float] = []
            epoch_correct = 0
            lr = self.config.learning_rate * (0.94 ** epoch)
            for start in range(0, n, batch_size):
                idx = perm[start : start + batch_size]
                xb = x_train[idx]
                yb = y_train[idx]
                probs, _, cache = self.forward(xb)
                loss = self.backward_and_step(yb, cache, lr=lr)
                epoch_losses.append(loss)
                epoch_correct += int(np.sum(np.argmax(probs, axis=1) == yb))
            history["train_loss"].append(round(float(np.mean(epoch_losses)), 4))
            history["train_accuracy"].append(round(epoch_correct / max(1, n), 4))

            if x_val is not None and y_val is not None and len(y_val) > 0:
                val_probs, _, _ = self.forward(x_val)
                val_loss = float(-np.mean(np.log(val_probs[np.arange(len(y_val)), y_val] + 1e-12)))
                val_acc = float(np.mean(np.argmax(val_probs, axis=1) == y_val))
                history["val_loss"].append(round(val_loss, 4))
                history["val_accuracy"].append(round(val_acc, 4))
        return history

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        probs, _, _ = self.forward(x)
        return probs

    def extract_embeddings(self, x: np.ndarray) -> np.ndarray:
        _, emb, _ = self.forward(x)
        return emb

    def to_state_dict(self) -> dict[str, Any]:
        return {
            "config": self.config.__dict__,
            "params": self.params,
        }

    @classmethod
    def from_state_dict(cls, state: dict[str, Any]) -> "NumpyMaterialCNN":
        cfg = CNNConfig(**state["config"])
        model = cls(cfg)
        model.params = {k: np.asarray(v, dtype=np.float32) for k, v in state["params"].items()}
        return model
