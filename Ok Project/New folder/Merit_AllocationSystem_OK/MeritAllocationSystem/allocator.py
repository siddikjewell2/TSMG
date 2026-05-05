from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple
import random

from data_loader import StudentRow

from PyQt6.QtWidgets import QProgressDialog
from PyQt6.QtCore import Qt

def allocate_until_converge_with_progress(
    students: List[StudentRow],
    unit_rank_counts: Dict[str, Dict[str, int]],
    target_avg: float,
    parent_widget=None,
    **kwargs
) -> AllocationResult:
    """Run allocation with progress bar"""
    
    max_iters = kwargs.get('max_iters', 80)
    
    # Create progress dialog
    progress = QProgressDialog(
        "Running allocation algorithm...",
        "Cancel",
        0,
        max_iters,
        parent_widget
    )
    progress.setWindowTitle("Processing")
    progress.setWindowModality(Qt.WindowModality.WindowModal)
    progress.setMinimumDuration(0)
    progress.setValue(0)
    
    best: AllocationResult | None = None
    best_score = float("inf")
    
    for it in range(max_iters):
        if progress.wasCanceled():
            break
        
        # Update progress
        progress.setValue(it + 1)
        progress.setLabelText(f"Iteration {it + 1}/{max_iters}\nBest score: {best_score:.6f}")
        
        # Run allocation
        res = allocate_students_unit_rank_fixedunit(
            students=students,
            unit_rank_counts=unit_rank_counts,
            target_avg=target_avg,
            seed=kwargs.get('seed', 1) + it * 13,
            improve_rounds=kwargs.get('improve_rounds', 60),
            swap_trials_per_round=kwargs.get('swap_trials_per_round', 12000),
            strict=kwargs.get('strict', False),
            debug_print=False
        )
        
        score = res.max_abs_dev
        if score < best_score - 1e-6:
            best = res
            best_score = score
        
        if best_score <= kwargs.get('goal_max_abs_dev', 0.05):
            break
        
        QApplication.processEvents()  # Keep UI responsive
    
    progress.close()
    
    if best is None:
        raise RuntimeError("No allocation produced")
    
    return best

@dataclass
class AllocationResult:
    assignments: Dict[str, List[StudentRow]]
    unit_sums: Dict[str, int]
    unit_avgs: Dict[str, float]
    overall_avg: float
    locked_counts: Dict[str, int]
    max_abs_dev: float
    debug: Dict[str, object]


INVALID_FIXED = {"", "0", "NO", "N/A", "NONE", "NULL"}


def norm_unit(x: str) -> str:
    return " ".join((x or "").strip().split())


def norm_unit_key(x: str) -> str:
    return norm_unit(x).lower()


def norm_rank(x: str) -> str:
    return (x or "").strip().upper()


def _calc_stats(assignments: Dict[str, List[StudentRow]]) -> Tuple[Dict[str, int], Dict[str, float], float]:
    unit_sums: Dict[str, int] = {}
    unit_avgs: Dict[str, float] = {}
    all_merit = 0
    all_cnt = 0
    
    for u, lst in assignments.items():
        s = sum(int(getattr(x, "merit", 0) or 0) for x in lst)
        c = len(lst)
        unit_sums[u] = s
        unit_avgs[u] = (s / c) if c else 0.0
        all_merit += s
        all_cnt += c
    
    overall = (all_merit / all_cnt) if all_cnt else 0.0
    return unit_sums, unit_avgs, overall


def _max_abs_dev(unit_avgs: Dict[str, float], target_avg: float) -> float:
    return max(abs(v - target_avg) for v in unit_avgs.values()) if unit_avgs else 0.0


def _unit_score_after_add(cur_sum: int, cur_cnt: int, add_merit: int, target: float) -> float:
    new_avg = (cur_sum + add_merit) / (cur_cnt + 1)
    return abs(float(new_avg) - float(target))


def _has_valid_fixed_unit(s: StudentRow) -> bool:
    fu_raw = (getattr(s, "fixed_unit", "") or "").strip()
    if fu_raw == "":
        return False
    return fu_raw.upper() not in INVALID_FIXED


def allocate_students_unit_rank_fixedunit(
    students: List[StudentRow],
    unit_rank_counts: Dict[str, Dict[str, int]],
    target_avg: float,
    seed: int = 1,
    improve_rounds: int = 25,
    swap_trials_per_round: int = 3000,
    strict: bool = False,
    debug_print: bool = False,
) -> AllocationResult:
    rng = random.Random(seed)
    
    debug: Dict[str, object] = {
        "students_total": 0, "fixed_total": 0, "free_total": 0,
        "quota_units": 0, "quota_ranks": [],
        "mismatch_units_sample": [], "mismatch_ranks_sample": [], "notes": []
    }
    
    if students is None:
        raise ValueError("students is None")
    if unit_rank_counts is None or not unit_rank_counts:
        raise ValueError("unit_rank_counts is empty/None")
    
    debug["students_total"] = len(students)
    debug["quota_units"] = len(unit_rank_counts)
    
    if len(students) == 0:
        raise ValueError("students list is empty")
    
    quota_units_original = list(unit_rank_counts.keys())
    unit_key_map: Dict[str, str] = {norm_unit_key(u): u for u in quota_units_original}
    
    ranks = sorted({norm_rank(rk) for u in quota_units_original for rk in unit_rank_counts[u].keys()})
    debug["quota_ranks"] = ranks
    if not ranks:
        raise ValueError("Quota has no ranks")
    
    remaining: Dict[str, Dict[str, int]] = {}
    for u_orig in quota_units_original:
        u_key = norm_unit_key(u_orig)
        remaining[u_key] = {}
        for rk in ranks:
            cnt = 0
            for qk, qv in unit_rank_counts[u_orig].items():
                if norm_rank(qk) == rk:
                    cnt += int(qv)
            remaining[u_key][rk] = int(cnt)
    
    assignments: Dict[str, List[StudentRow]] = {u: [] for u in quota_units_original}
    locked_counts: Dict[str, int] = {u: 0 for u in quota_units_original}
    
    fixed: List[StudentRow] = []
    free: List[StudentRow] = []
    
    for s in students:
        if _has_valid_fixed_unit(s):
            fixed.append(s)
        else:
            free.append(s)
    
    debug["fixed_total"] = len(fixed)
    debug["free_total"] = len(free)
    
    for s in fixed:
        fu_raw = norm_unit(getattr(s, "fixed_unit", ""))
        fu_key = norm_unit_key(fu_raw)
        rk = norm_rank(getattr(s, "rank", ""))
        
        if fu_key not in remaining:
            debug["mismatch_units_sample"] = (debug["mismatch_units_sample"][:20] + [fu_raw])[:20]
            free.append(s)
            continue
        
        if rk == "" or rk not in remaining[fu_key]:
            debug["mismatch_ranks_sample"] = (debug["mismatch_ranks_sample"][:20] + [rk])[:20]
            free.append(s)
            continue
        
        if remaining[fu_key][rk] <= 0:
            free.append(s)
            continue
        
        u_orig = unit_key_map[fu_key]
        assignments[u_orig].append(s)
        remaining[fu_key][rk] -= 1
        locked_counts[u_orig] += 1
    
    by_rank: Dict[str, List[StudentRow]] = {}
    for s in free:
        rk = norm_rank(getattr(s, "rank", ""))
        if rk == "" or rk not in ranks:
            continue
        by_rank.setdefault(rk, []).append(s)
    
    unit_sum_key: Dict[str, int] = {norm_unit_key(u): 0 for u in quota_units_original}
    unit_cnt_key: Dict[str, int] = {norm_unit_key(u): 0 for u in quota_units_original}
    
    for u_orig, lst in assignments.items():
        k = norm_unit_key(u_orig)
        unit_sum_key[k] = sum(int(getattr(x, "merit", 0) or 0) for x in lst)
        unit_cnt_key[k] = len(lst)
    
    unit_keys = list(unit_key_map.keys())
    
    for rk, lst in by_rank.items():
        lst_sorted = sorted(lst, key=lambda x: int(getattr(x, "merit", 0) or 0))
        
        i, j = 0, len(lst_sorted) - 1
        take_high = True
        
        while i <= j:
            s = lst_sorted[j] if take_high else lst_sorted[i]
            if take_high:
                j -= 1
            else:
                i += 1
            take_high = not take_high
            
            candidates = [uk for uk in unit_keys if remaining[uk].get(rk, 0) > 0]
            if not candidates:
                raise ValueError(f"No quota left for rank '{rk}'")
            
            best_uk = None
            best_score = None
            m = int(getattr(s, "merit", 0) or 0)
            
            for uk in candidates:
                score = _unit_score_after_add(unit_sum_key[uk], unit_cnt_key[uk], m, target_avg)
                if best_score is None or score < best_score:
                    best_score = score
                    best_uk = uk
            
            uk = best_uk or candidates[0]
            u_orig = unit_key_map[uk]
            
            assignments[u_orig].append(s)
            unit_sum_key[uk] += m
            unit_cnt_key[uk] += 1
            remaining[uk][rk] -= 1
    
    for uk in unit_keys:
        for rk in ranks:
            if remaining[uk][rk] != 0:
                raise ValueError(f"Quota not filled: unit '{unit_key_map[uk]}' rank '{rk}' remaining {remaining[uk][rk]}")
    
    if improve_rounds > 0 and swap_trials_per_round > 0:
        for _round in range(improve_rounds):
            rk = rng.choice(ranks)
            
            unit_members: Dict[str, List[StudentRow]] = {}
            for u in quota_units_original:
                unit_members[u] = [
                    x for x in assignments[u]
                    if norm_rank(getattr(x, "rank", "")) == rk and (not _has_valid_fixed_unit(x))
                ]
            
            non_empty_units = [u for u in quota_units_original if unit_members[u]]
            if len(non_empty_units) < 2:
                continue
            
            for _t in range(swap_trials_per_round):
                u1, u2 = rng.sample(non_empty_units, 2)
                a = rng.choice(unit_members[u1])
                b = rng.choice(unit_members[u2])
                
                uk1 = norm_unit_key(u1)
                uk2 = norm_unit_key(u2)
                
                cur1 = abs((unit_sum_key[uk1] / unit_cnt_key[uk1]) - target_avg) if unit_cnt_key[uk1] else 0.0
                cur2 = abs((unit_sum_key[uk2] / unit_cnt_key[uk2]) - target_avg) if unit_cnt_key[uk2] else 0.0
                cur_score = max(cur1, cur2)
                
                new_sum1 = unit_sum_key[uk1] - int(getattr(a, "merit", 0) or 0) + int(getattr(b, "merit", 0) or 0)
                new_sum2 = unit_sum_key[uk2] - int(getattr(b, "merit", 0) or 0) + int(getattr(a, "merit", 0) or 0)
                new1 = abs((new_sum1 / unit_cnt_key[uk1]) - target_avg) if unit_cnt_key[uk1] else 0.0
                new2 = abs((new_sum2 / unit_cnt_key[uk2]) - target_avg) if unit_cnt_key[uk2] else 0.0
                new_score = max(new1, new2)
                
                if new_score + 1e-12 < cur_score:
                    lst1 = assignments[u1]
                    lst2 = assignments[u2]
                    i1 = lst1.index(a)
                    i2 = lst2.index(b)
                    lst1[i1], lst2[i2] = b, a
                    
                    unit_sum_key[uk1] = new_sum1
                    unit_sum_key[uk2] = new_sum2
                    
                    unit_members[u1].remove(a)
                    unit_members[u1].append(b)
                    unit_members[u2].remove(b)
                    unit_members[u2].append(a)
    
    unit_sums, unit_avgs, overall = _calc_stats(assignments)
    mad = _max_abs_dev(unit_avgs, target_avg)
    
    if debug_print:
        print("DEBUG:", debug)
        print("max_abs_dev:", mad)
    
    return AllocationResult(
        assignments=assignments, unit_sums=unit_sums, unit_avgs=unit_avgs,
        overall_avg=overall, locked_counts=locked_counts, max_abs_dev=mad, debug=debug
    )


def allocate_until_converge(
    students: List[StudentRow],
    unit_rank_counts: Dict[str, Dict[str, int]],
    target_avg: float,
    seed: int = 1,
    improve_rounds: int = 60,
    swap_trials_per_round: int = 12000,
    strict: bool = False,
    goal_max_abs_dev: float = 0.05,
    max_iters: int = 80,
    no_improve_limit: int = 10,
    min_delta: float = 1e-6,
    seed_step: int = 13,
    verbose: bool = True,
) -> AllocationResult:
    best: AllocationResult | None = None
    best_score = float("inf")
    no_improve = 0
    
    for it in range(max_iters):
        res = allocate_students_unit_rank_fixedunit(
            students=students, unit_rank_counts=unit_rank_counts, target_avg=target_avg,
            seed=seed + it * seed_step, improve_rounds=improve_rounds,
            swap_trials_per_round=swap_trials_per_round, strict=strict, debug_print=False
        )
        
        score = res.max_abs_dev
        
        improved = score < (best_score - min_delta)
        if improved:
            best = res
            best_score = score
            no_improve = 0
        else:
            no_improve += 1
        
        if verbose:
            print(f"[iter {it+1}/{max_iters}] score={score:.6f} best={best_score:.6f} no_improve={no_improve}")
        
        if best_score <= goal_max_abs_dev:
            if verbose:
                print(f"✅ Goal reached: {best_score:.6f} <= {goal_max_abs_dev}")
            break
        
        if no_improve >= no_improve_limit:
            if verbose:
                print(f"⏹ Stopped: no improvement for {no_improve_limit} iterations.")
            break
    
    if best is None:
        raise RuntimeError("No allocation produced.")
    
    if verbose:
        print("✅ Final best max_abs_dev:", best.max_abs_dev)
    
    return best