"""M2 network (Documentation/06 §4): encoder([mention] </s> [context]) [CLS] ⊕ MLP(tabular)
-> two heads: 3-way class (hidden / known / not_a_place) and tourist_worthy (binary)."""

from __future__ import annotations

from typing import Any

import torch
from torch import nn
from transformers import AutoModel


class HiddenSpotNet(nn.Module):
    def __init__(
        self,
        model_name: str,
        n_tabular: int,
        n_classes: int = 3,
        *,
        dropout: float = 0.1,
        tab_hidden: int = 64,
        use_tabular: bool = True,
        config: Any | None = None,
    ) -> None:
        super().__init__()
        self.encoder = (
            AutoModel.from_config(config) if config is not None else AutoModel.from_pretrained(model_name)
        )
        h = self.encoder.config.hidden_size
        self.use_tabular = use_tabular
        self.tab = nn.Sequential(nn.Linear(n_tabular, tab_hidden), nn.GELU(), nn.Dropout(dropout))
        fused = h + (tab_hidden if use_tabular else 0)
        self.fuse = nn.Sequential(
            nn.Dropout(dropout), nn.Linear(fused, fused // 2), nn.GELU(), nn.Dropout(dropout)
        )
        self.cls_head = nn.Linear(fused // 2, n_classes)
        self.worthy_head = nn.Linear(fused // 2, 1)

    def forward(
        self, input_ids: torch.Tensor, attention_mask: torch.Tensor, tabular: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        h = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state[:, 0]
        if self.use_tabular:
            h = torch.cat([h, self.tab(tabular)], dim=-1)
        z = self.fuse(h)
        return self.cls_head(z), self.worthy_head(z).squeeze(-1)
