"""Linear-chain CRF (PyTorch training) + NumPy Viterbi (ONNX/CPU serving).

BIO constraints are hard-coded: O -> I-X and B-X/I-X -> I-Y (X != Y) and START -> I-X
are forbidden, so decoding can never produce an invalid tag sequence.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

NEG = -1e4


def allowed_transitions(labels: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
    """(start_allowed[L], trans_allowed[L, L]) boolean masks for BIO."""
    n = len(labels)
    start = np.array([not lab.startswith("I-") for lab in labels])
    trans = np.ones((n, n), dtype=bool)
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            if b.startswith("I-") and (a == "O" or a[2:] != b[2:]):
                trans[i, j] = False
    return start, trans


def viterbi_numpy(emissions: np.ndarray, start: np.ndarray, trans: np.ndarray, end: np.ndarray) -> list[int]:
    """emissions [T, L] (one sequence, no padding) -> best tag path."""
    t_len = emissions.shape[0]
    if t_len == 0:
        return []
    score = start + emissions[0]
    back = np.zeros((t_len, emissions.shape[1]), dtype=np.int64)
    for t in range(1, t_len):
        cand = score[:, None] + trans + emissions[t][None, :]
        back[t] = cand.argmax(0)
        score = cand.max(0)
    best = [int((score + end).argmax())]
    for t in range(t_len - 1, 0, -1):
        best.append(int(back[t, best[-1]]))
    return best[::-1]


def _torch_crf():  # imported lazily: torch is an optional extra
    import torch
    from torch import nn

    class CRF(nn.Module):
        def __init__(self, labels: Sequence[str]) -> None:
            super().__init__()
            n = len(labels)
            self.num_tags = n
            self.start = nn.Parameter(torch.zeros(n))
            self.end = nn.Parameter(torch.zeros(n))
            self.trans = nn.Parameter(torch.zeros(n, n))
            s_ok, t_ok = allowed_transitions(labels)
            self.register_buffer("start_mask", torch.tensor(np.where(s_ok, 0.0, NEG), dtype=torch.float32))
            self.register_buffer("trans_mask", torch.tensor(np.where(t_ok, 0.0, NEG), dtype=torch.float32))

        def params(self) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
            return self.start + self.start_mask, self.trans + self.trans_mask, self.end

        def nll(self, em: torch.Tensor, tags: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
            """Per-sequence negative log-likelihood. em [B,T,L], tags [B,T] (>=0), mask [B,T] bool.
            Sequences must start unmasked (word 0 is always real)."""
            start, trans, end = self.params()
            em = em.float()
            b_idx = torch.arange(em.size(0), device=em.device)
            # gold path score
            score = start[tags[:, 0]] + em[b_idx, 0, tags[:, 0]]
            for t in range(1, em.size(1)):
                m = mask[:, t]
                step = trans[tags[:, t - 1], tags[:, t]] + em[b_idx, t, tags[:, t]]
                score = score + step * m
            last = tags.gather(1, (mask.sum(1) - 1).clamp(min=0).unsqueeze(1)).squeeze(1)
            score = score + end[last]
            # partition function
            alpha = start + em[:, 0]
            for t in range(1, em.size(1)):
                nxt = torch.logsumexp(alpha.unsqueeze(2) + trans.unsqueeze(0) + em[:, t].unsqueeze(1), dim=1)
                alpha = torch.where(mask[:, t].unsqueeze(1), nxt, alpha)
            log_z = torch.logsumexp(alpha + end, dim=1)
            return log_z - score

        @torch.no_grad()
        def decode(self, em: torch.Tensor, mask: torch.Tensor) -> list[list[int]]:
            start, trans, end = (p.detach().cpu().numpy() for p in self.params())
            em_np, lens = em.float().cpu().numpy(), mask.sum(1).tolist()
            return [viterbi_numpy(em_np[i, : int(n)], start, trans, end) for i, n in enumerate(lens)]

    return CRF


def make_crf(labels: Sequence[str]):
    return _torch_crf()(labels)
