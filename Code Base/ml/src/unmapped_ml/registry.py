"""Model registry: `artifacts/registry.json` records every trained model.

The API (services/api/app/ml/adapters.py) reads this manifest to find the active
version of each model, and stores `model_version` with every prediction
(Documentation/06 §5).
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from unmapped_ml.paths import ARTIFACTS

REGISTRY_FILE = "registry.json"


def _sha256(path: Path) -> str | None:
    if path.is_dir():
        files = sorted(
            p for p in path.rglob("*") if p.is_file() and p.suffix in {".onnx", ".txt", ".json", ".pt"}
        )
        h = hashlib.sha256()
        for p in files:
            h.update(p.name.encode())
            h.update(_sha256(p).encode())  # type: ignore[arg-type]
        return h.hexdigest()
    if not path.exists():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_registry(artifacts: Path = ARTIFACTS) -> dict[str, Any]:
    p = artifacts / REGISTRY_FILE
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def register(
    model_id: str,
    path: Path,
    *,
    metrics: dict[str, Any] | None = None,
    extra: dict[str, Any] | None = None,
    artifacts: Path = ARTIFACTS,
) -> dict[str, Any]:
    artifacts.mkdir(parents=True, exist_ok=True)
    reg = load_registry(artifacts)
    now = datetime.now(UTC)
    try:
        rel = str(Path(path).resolve().relative_to(artifacts.resolve())).replace("\\", "/")
    except ValueError:
        rel = str(path)
    entry = {
        "version": f"{model_id}-{now:%Y%m%dT%H%M%S}",
        "path": rel,
        "created_at": now.isoformat(),
        "sha256": _sha256(Path(path)),
        "metrics": metrics or {},
        **(extra or {}),
    }
    reg[model_id] = entry
    (artifacts / REGISTRY_FILE).write_text(json.dumps(reg, indent=2, default=float), encoding="utf-8")
    return entry


def evaluated_without_gold(test_rows: list[dict[str, Any]]) -> bool:
    """True when the test set is not purely human-annotated, so its metrics are a smoke
    test and must never be reported. `build-datasets` only puts synthetic rows in test
    when there is no gold data."""
    return not test_rows or any(r.get("label_source") != "gold" for r in test_rows)


def merge(paths: list[Path], out: Path) -> dict[str, Any]:
    """Merge registry.json files from several Kaggle runs; the newest entry per model wins."""
    merged: dict[str, Any] = {}
    for p in paths:
        for model_id, entry in json.loads(Path(p).read_text(encoding="utf-8")).items():
            if model_id not in merged or entry.get("created_at", "") > merged[model_id].get("created_at", ""):
                merged[model_id] = entry
    out.write_text(json.dumps(merged, indent=2, default=float), encoding="utf-8")
    return merged


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="Merge registry.json files (newest entry per model wins)")
    ap.add_argument("registries", nargs="+")
    ap.add_argument("--out", default=str(ARTIFACTS / REGISTRY_FILE))
    a = ap.parse_args()
    merged = merge([Path(p) for p in a.registries], Path(a.out))
    for k, v in merged.items():
        print(f"{k:20s} {v.get('version')}  synthetic={bool(v.get('synthetic'))}")


if __name__ == "__main__":
    main()
