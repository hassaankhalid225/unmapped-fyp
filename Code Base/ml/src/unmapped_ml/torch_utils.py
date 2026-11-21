"""Shared PyTorch training utilities for the transformer models (M1, M2)."""

from __future__ import annotations

import os
import random
from typing import Any

import numpy as np
import torch
from torch import nn


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)


def device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def llrd_param_groups(
    model: nn.Module,
    *,
    encoder_attr: str,
    lr: float,
    head_lr: float,
    decay: float,
    weight_decay: float,
) -> list[dict[str, Any]]:
    """Layer-wise LR decay: top encoder layer gets `lr`, each lower layer x`decay`,
    embeddings the smallest. Head / CRF parameters get `head_lr`. No weight decay on
    biases and LayerNorm (standard BERT recipe)."""
    encoder = getattr(model, encoder_attr)
    n_layers = getattr(encoder.config, "num_hidden_layers", 12)

    def layer_id(name: str) -> int:
        if "embeddings" in name:
            return 0
        for part in name.split("."):
            if part.isdigit():
                return int(part) + 1
        return n_layers + 1

    groups: dict[tuple[float, float], list[nn.Parameter]] = {}
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        no_decay = p.ndim < 2 or "LayerNorm" in name or "layer_norm" in name
        wd = 0.0 if no_decay else weight_decay
        if name.startswith(encoder_attr + "."):
            plr = lr * (decay ** (n_layers + 1 - layer_id(name[len(encoder_attr) + 1 :])))
        else:
            plr = head_lr
        groups.setdefault((plr, wd), []).append(p)
    return [{"params": ps, "lr": plr, "weight_decay": wd} for (plr, wd), ps in groups.items()]


def linear_warmup(optimizer: torch.optim.Optimizer, total_steps: int, warmup_ratio: float):
    warm = max(1, int(total_steps * warmup_ratio))

    def f(step: int) -> float:
        if step < warm:
            return step / warm
        return max(0.0, (total_steps - step) / max(1, total_steps - warm))

    return torch.optim.lr_scheduler.LambdaLR(optimizer, f)


class EarlyStopping:
    def __init__(self, patience: int) -> None:
        self.patience, self.best, self.bad = patience, -float("inf"), 0

    def step(self, score: float) -> tuple[bool, bool]:
        """-> (improved, should_stop)"""
        if score > self.best + 1e-6:
            self.best, self.bad = score, 0
            return True, False
        self.bad += 1
        return False, self.bad > self.patience
