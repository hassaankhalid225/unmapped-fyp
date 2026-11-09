from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from unmapped_ml.paths import CONFIGS


def load_config(name_or_path: str) -> dict[str, Any]:
    p = Path(name_or_path)
    if not p.exists():
        p = CONFIGS / f"{name_or_path}.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))
