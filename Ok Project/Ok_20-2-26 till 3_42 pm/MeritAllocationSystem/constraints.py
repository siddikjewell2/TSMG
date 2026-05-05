from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import config
import utils


@dataclass
class UnitConstraint:
    max_dev: Optional[float] = None
    weight: float = 1.0


ConstraintsMap = Dict[str, UnitConstraint]


def _path() -> Path:
    return utils.get_app_data_dir() / config.CONSTRAINTS_FILE


def load_constraints() -> ConstraintsMap:
    p = _path()
    if not p.exists():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        out: ConstraintsMap = {}
        for unit, v in raw.items():
            max_dev = v.get("max_dev", None)
            weight = float(v.get("weight", config.DEFAULT_UNIT_WEIGHT))
            out[unit] = UnitConstraint(
                max_dev=max_dev if max_dev is None else float(max_dev),
                weight=weight
            )
        return out
    except Exception:
        return {}


def save_constraints(constraints: ConstraintsMap) -> None:
    p = _path()
    raw = {}
    for unit, c in constraints.items():
        raw[unit] = {"max_dev": c.max_dev, "weight": float(c.weight)}
    p.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")