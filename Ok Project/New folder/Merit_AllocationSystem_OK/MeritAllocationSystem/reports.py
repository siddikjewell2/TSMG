from __future__ import annotations

from dataclasses import dataclass
from typing import List

import config
from allocator import AllocationResult
from deviation_rules import classify_deviation


@dataclass
class UnitReportRow:
    unit: str
    count: int
    avg: float
    dev: float
    abs_dev: float
    dev_class: str
    ok: bool


@dataclass
class QualityReport:
    overall_avg: float
    mean_abs_dev: float
    max_abs_dev: float
    within_tolerance_pct: float
    worst_units: List[UnitReportRow]
    all_units: List[UnitReportRow]
    dev_values: List[float]
    tolerance_used: float


def build_quality_report(result: AllocationResult, tolerance: float | None = None) -> QualityReport:
    overall = float(result.overall_avg)
    tol = float(tolerance) if tolerance is not None else float(getattr(config, "CLASS1_TOLERANCE", 0.05))
    
    rows: List[UnitReportRow] = []
    for u, members in result.assignments.items():
        cnt = len(members)
        avg = float(result.unit_avgs[u])
        di = classify_deviation(avg, overall)
        
        rows.append(UnitReportRow(
            unit=u, count=cnt, avg=avg, dev=di.dev,
            abs_dev=di.abs_dev, dev_class=di.cls, ok=di.ok
        ))
    
    dev_values = [r.dev for r in rows]
    abs_devs = [r.abs_dev for r in rows] if rows else [0.0]
    
    mean_abs_dev = (sum(abs_devs) / len(abs_devs)) if abs_devs else 0.0
    max_abs_dev = max(abs_devs) if abs_devs else 0.0
    within = sum(1 for r in rows if r.abs_dev <= tol)
    within_pct = (within / len(rows) * 100.0) if rows else 0.0
    
    rows_sorted = sorted(rows, key=lambda r: r.abs_dev, reverse=True)
    worst = rows_sorted[: int(getattr(config, "REPORT_TOP_WORST_UNITS", 10))]
    
    return QualityReport(
        overall_avg=overall, mean_abs_dev=mean_abs_dev, max_abs_dev=max_abs_dev,
        within_tolerance_pct=within_pct, worst_units=worst, all_units=rows,
        dev_values=dev_values, tolerance_used=tol
    )