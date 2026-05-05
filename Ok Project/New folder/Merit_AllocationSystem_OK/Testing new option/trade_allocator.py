from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import math
import random


@dataclass
class TradeStudent:
    sid: str
    name: str
    department: str
    dept_group: str
    merit_raw: float
    merit_score: float
    fixed_trade: Optional[str] = None


@dataclass
class TradeAllocationResult:
    assignments: Dict[str, List[TradeStudent]]
    dept_trade_counts: Dict[str, Dict[str, int]]
    dept_trade_avgs: Dict[str, Dict[str, float]]
    dept_avgs: Dict[str, float]
    dept_trade_dev: Dict[str, Dict[str, float]]
    max_abs_dev: float
    ok: bool


def normalize_merit(values: List[float], treat_as_merit_position: bool = True) -> List[float]:
    if not values:
        return []
    vmin = min(values)
    vmax = max(values)
    if math.isclose(vmin, vmax):
        return [0.5 for _ in values]
    
    if treat_as_merit_position:
        return [1.0 - ((v - vmin) / (vmax - vmin)) for v in values]
    return [(v - vmin) / (vmax - vmin) for v in values]


def dept_group_from_department(dept: str) -> str:
    d = (dept or "").strip().lower()
    
    if "science" in d:
        return "SCIENCE"
    
    if any(k in d for k in ["arts", "commerce", "business", "humanities"]):
        return "ARTS"
    
    return "OTHERS"


def allowed_ok(allowed: str, dept_group: str) -> bool:
    a = (allowed or "").strip().upper()
    if a == "SCIENCE_ONLY":
        return dept_group == "SCIENCE"
    if a == "OTHERS_ONLY":
        return dept_group != "SCIENCE"
    if a == "SCIENCE_AND_OTHERS":
        return True
    return True


def avg_score(studs: List[TradeStudent]) -> float:
    if not studs:
        return 0.0
    return sum(s.merit_score for s in studs) / len(studs)


def compute_metrics(
    assignments: Dict[str, List[TradeStudent]],
    dept_groups: List[str]
) -> Tuple[Dict[str, Dict[str, int]], Dict[str, Dict[str, float]], Dict[str, float], Dict[str, Dict[str, float]], float]:
    dept_all: Dict[str, List[TradeStudent]] = {g: [] for g in dept_groups}
    for tr, lst in assignments.items():
        for s in lst:
            dept_all[s.dept_group].append(s)
    
    dept_avgs: Dict[str, float] = {}
    for g, lst in dept_all.items():
        dept_avgs[g] = avg_score(lst) if lst else 0.0
    
    dept_trade_counts: Dict[str, Dict[str, int]] = {g: {} for g in dept_groups}
    dept_trade_avgs: Dict[str, Dict[str, float]] = {g: {} for g in dept_groups}
    dept_trade_dev: Dict[str, Dict[str, float]] = {g: {} for g in dept_groups}
    
    max_abs = 0.0
    for tr, lst in assignments.items():
        by_g: Dict[str, List[TradeStudent]] = {g: [] for g in dept_groups}
        for s in lst:
            by_g[s.dept_group].append(s)
        
        for g in dept_groups:
            if not by_g[g]:
                continue
            a = avg_score(by_g[g])
            dev = a - dept_avgs[g]
            dept_trade_counts[g][tr] = len(by_g[g])
            dept_trade_avgs[g][tr] = a
            dept_trade_dev[g][tr] = dev
            max_abs = max(max_abs, abs(dev))
    
    return dept_trade_counts, dept_trade_avgs, dept_avgs, dept_trade_dev, max_abs


def allocate_trade_department_quota(
    students: List[TradeStudent],
    quota_by_trade: Dict[str, Dict[str, object]],
    tolerance: float = 0.05,
    seed: int = 1,
    strict_deviation: bool = True,
    max_swaps: int = 40000,
    restarts: int = 12,
    fixed_trade_override_allowed: bool = True,
) -> TradeAllocationResult:
    random.seed(seed)
    
    dept_groups = ["SCIENCE", "ARTS", "OTHERS"]
    trades = list(quota_by_trade.keys())
    if not trades:
        raise ValueError("No trade quota loaded.")
    
    allowed: Dict[str, str] = {}
    remaining_sci: Dict[str, int] = {}
    remaining_ns: Dict[str, int] = {}
    
    for t in trades:
        row = quota_by_trade[t]
        allowed[t] = str(row.get("Allowed_Departments", "") or "").strip().upper()
        remaining_sci[t] = int(row.get("Science_Quota", 0) or 0)
        remaining_ns[t] = int(row.get("Arts_Quota", 0) or 0)
    
    def is_nan_trade(x: Optional[str]) -> bool:
        if x is None:
            return True
        s = str(x).strip()
        return s == "" or s.lower() == "nan"
    
    base: Dict[str, List[TradeStudent]] = {t: [] for t in trades}
    
    for s in students:
        if is_nan_trade(s.fixed_trade):
            continue
        
        ft = str(s.fixed_trade).strip().upper()
        if ft not in base:
            raise ValueError(f"FixedTrade '{ft}' not found in quota trades.")
        
        if not fixed_trade_override_allowed:
            if not allowed_ok(allowed[ft], s.dept_group):
                raise ValueError(f"FixedTrade '{ft}' not allowed for department '{s.dept_group}'.")
        
        if s.dept_group == "SCIENCE":
            if remaining_sci[ft] <= 0:
                raise ValueError(f"FixedTrade '{ft}' has no remaining SCIENCE quota.")
            remaining_sci[ft] -= 1
        else:
            if remaining_ns[ft] <= 0:
                raise ValueError(f"FixedTrade '{ft}' has no remaining NON-SCIENCE quota.")
            remaining_ns[ft] -= 1
        
        base[ft].append(s)
    
    free = [s for s in students if is_nan_trade(s.fixed_trade)]
    free_sci = [s for s in free if s.dept_group == "SCIENCE"]
    free_ns = [s for s in free if s.dept_group != "SCIENCE"]
    
    free_sci.sort(key=lambda x: x.merit_score, reverse=True)
    free_ns.sort(key=lambda x: x.merit_score, reverse=True)
    
    def initial_assign(rnd: random.Random) -> Dict[str, List[TradeStudent]]:
        ass = {t: list(base[t]) for t in trades}
        sci_slots = {t: remaining_sci[t] for t in trades}
        ns_slots = {t: remaining_ns[t] for t in trades}
        
        all_sci = list(free_sci) + [s for t in trades for s in ass[t] if s.dept_group == "SCIENCE"]
        all_ns = list(free_ns) + [s for t in trades for s in ass[t] if s.dept_group != "SCIENCE"]
        target_sci = (sum(s.merit_score for s in all_sci) / len(all_sci)) if all_sci else 0.0
        target_ns = (sum(s.merit_score for s in all_ns) / len(all_ns)) if all_ns else 0.0
        
        sums_sci = {t: sum(s.merit_score for s in ass[t] if s.dept_group == "SCIENCE") for t in trades}
        cnt_sci = {t: sum(1 for s in ass[t] if s.dept_group == "SCIENCE") for t in trades}
        sums_ns = {t: sum(s.merit_score for s in ass[t] if s.dept_group != "SCIENCE") for t in trades}
        cnt_ns = {t: sum(1 for s in ass[t] if s.dept_group != "SCIENCE") for t in trades}
        
        def place(student: TradeStudent, is_science: bool):
            if is_science:
                cands = [t for t in trades if sci_slots[t] > 0 and allowed_ok(allowed[t], "SCIENCE")]
                if not cands:
                    raise ValueError("No SCIENCE quota slots available.")
                def key(t):
                    return (sums_sci[t] / cnt_sci[t]) if cnt_sci[t] else target_sci
                tb = min(cands, key=key)
                ass[tb].append(student)
                sci_slots[tb] -= 1
                sums_sci[tb] += student.merit_score
                cnt_sci[tb] += 1
            else:
                cands = [t for t in trades if ns_slots[t] > 0 and allowed_ok(allowed[t], student.dept_group)]
                if not cands:
                    raise ValueError("No NON-SCIENCE quota slots available.")
                def key(t):
                    return (sums_ns[t] / cnt_ns[t]) if cnt_ns[t] else target_ns
                tb = min(cands, key=key)
                ass[tb].append(student)
                ns_slots[tb] -= 1
                sums_ns[tb] += student.merit_score
                cnt_ns[tb] += 1
        
        i, j = 0, len(free_sci) - 1
        flip = True
        while i <= j:
            st = free_sci[i] if flip else free_sci[j]
            place(st, True)
            if flip:
                i += 1
            else:
                j -= 1
            flip = not flip
        
        i, j = 0, len(free_ns) - 1
        flip = True
        while i <= j:
            st = free_ns[i] if flip else free_ns[j]
            place(st, False)
            if flip:
                i += 1
            else:
                j -= 1
            flip = not flip
        
        return ass
    
    def objective(ass: Dict[str, List[TradeStudent]]) -> float:
        _, _, _, dev, mx = compute_metrics(ass, dept_groups)
        sse = 0.0
        for g in dev:
            for tr, d in dev[g].items():
                sse += d*d
        return mx * 1000.0 + sse
    
    def max_dev(ass: Dict[str, List[TradeStudent]]) -> float:
        return compute_metrics(ass, dept_groups)[4]
    
    def swap_optimize(ass: Dict[str, List[TradeStudent]], rnd: random.Random) -> Tuple[Dict[str, List[TradeStudent]], float]:
        best = {t: list(ass[t]) for t in trades}
        best_obj = objective(best)
        
        for _ in range(max_swaps):
            _, _, dept_avgs, dev_map, mx = compute_metrics(best, dept_groups)
            if mx <= tolerance:
                return best, mx
            
            worst_g, worst_t, worst_dev = None, None, 0.0
            for g in dev_map:
                for t, dv in dev_map[g].items():
                    if abs(dv) > abs(worst_dev):
                        worst_g, worst_t, worst_dev = g, t, dv
            
            if worst_g is None or worst_t is None:
                break
            
            partners = []
            for t, dv in dev_map[worst_g].items():
                if t == worst_t:
                    continue
                if dv * worst_dev < 0:
                    partners.append((t, dv))
            if not partners:
                partners = [(t, dv) for t, dv in dev_map[worst_g].items() if t != worst_t]
            if not partners:
                break
            partner_t = max(partners, key=lambda x: abs(x[1]))[0]
            
            def is_swappable(s: TradeStudent) -> bool:
                return (s.fixed_trade is None) or (str(s.fixed_trade).strip() == "") or (str(s.fixed_trade).strip().lower() == "nan")
            
            A = [s for s in best[worst_t] if s.dept_group == worst_g and is_swappable(s)]
            B = [s for s in best[partner_t] if s.dept_group == worst_g and is_swappable(s)]
            if not A or not B:
                continue
            
            if worst_dev > 0:
                a = max(A, key=lambda x: x.merit_score)
                b = min(B, key=lambda x: x.merit_score)
            else:
                a = min(A, key=lambda x: x.merit_score)
                b = max(B, key=lambda x: x.merit_score)
            
            if not allowed_ok(allowed[partner_t], a.dept_group):
                continue
            if not allowed_ok(allowed[worst_t], b.dept_group):
                continue
            
            best[worst_t].remove(a)
            best[partner_t].remove(b)
            best[worst_t].append(b)
            best[partner_t].append(a)
            
            new_obj = objective(best)
            if new_obj <= best_obj:
                best_obj = new_obj
            else:
                best[worst_t].remove(b)
                best[partner_t].remove(a)
                best[worst_t].append(a)
                best[partner_t].append(b)
        
        return best, max_dev(best)
    
    global_best = None
    global_best_mx = 1e9
    
    for rr in range(restarts):
        rnd = random.Random(seed + rr * 17)
        try:
            init = initial_assign(rnd)
        except Exception:
            continue
        
        improved, mx = swap_optimize(init, rnd)
        if mx < global_best_mx:
            global_best_mx = mx
            global_best = improved
        if global_best_mx <= tolerance:
            break
    
    if global_best is None:
        raise ValueError("Trade allocation failed: could not build any feasible assignment.")
    
    dept_trade_counts, dept_trade_avgs, dept_avgs, dept_trade_dev, mx = compute_metrics(global_best, dept_groups)
    ok = mx <= tolerance
    
    if strict_deviation and not ok:
        raise ValueError(f"Strict deviation failed: best MaxAbsDev={mx:+.4f} (tolerance={tolerance})")
    
    return TradeAllocationResult(
        assignments=global_best, dept_trade_counts=dept_trade_counts,
        dept_trade_avgs=dept_trade_avgs, dept_avgs=dept_avgs,
        dept_trade_dev=dept_trade_dev, max_abs_dev=mx, ok=ok
    )