from __future__ import annotations

from dataclasses import dataclass
import config


@dataclass(frozen=True)
class DeviationInfo:
    dev: float
    abs_dev: float
    cls: str
    ok: bool


def classify_deviation(unit_avg: float, overall_avg: float) -> DeviationInfo:
    dev = float(unit_avg) - float(overall_avg)
    a = abs(dev)
    
    c1 = float(getattr(config, "CLASS1_TOLERANCE", 0.05))
    c2 = float(getattr(config, "CLASS2_TOLERANCE", 0.10))
    
    if a <= c1:
        cls = "CLASS 1"
        ok = True
    elif a <= c2:
        cls = "CLASS 2"
        ok = False
    else:
        cls = "CLASS 3"
        ok = False
    
    return DeviationInfo(dev=dev, abs_dev=a, cls=cls, ok=ok)