from __future__ import annotations

from typing import Dict, Tuple, Optional, List, Set
import pandas as pd


def _norm(s: str) -> str:
    return " ".join(str(s).strip().split())


def _find_col(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    cols = {c.strip().lower(): c for c in df.columns}
    for cand in candidates:
        k = cand.strip().lower()
        if k in cols:
            return cols[k]
    for cand in candidates:
        k = cand.strip().lower()
        for ck, orig in cols.items():
            if k in ck:
                return orig
    return None


def load_quota_excel(path: str) -> Tuple[
    bool, str, Optional[Dict[str, Dict[str, int]]],
    Optional[Dict[str, int]], Optional[List[str]], Optional[List[str]]
]:
    try:
        df = pd.read_excel(path)
        
        unit_col = _find_col(df, ["Unit", "UNIT", "Unit Name", "UNIT NAME", "UNITNAME"])
        if not unit_col:
            return False, "Quota Excel missing columns: Unit", None, None, None, None
        
        rank_col = _find_col(df, ["Rank", "RANK", "Designation", "DESIGNATION", "Post", "POST"])
        count_col = _find_col(df, ["Count", "COUNT", "Quota", "QUOTA", "Seats", "SEATS"])
        
        if rank_col and count_col:
            q = df[[unit_col, rank_col, count_col]].copy()
            q.columns = ["UNIT", "RANK", "COUNT"]
            
            q["UNIT"] = q["UNIT"].astype(str).map(_norm)
            q["RANK"] = q["RANK"].astype(str).str.strip().str.upper()
            q["COUNT"] = pd.to_numeric(q["COUNT"], errors="coerce")
            q = q[q["UNIT"].notna() & (q["UNIT"] != "") & q["COUNT"].notna()]
            q["COUNT"] = q["COUNT"].astype(int)
            
            if q.empty:
                return False, "Quota Excel has no valid rows.", None, None, None, None
            
            ranks_set: Set[str] = set(q["RANK"].unique().tolist())
            units_set: Set[str] = set(q["UNIT"].unique().tolist())
            
            ranks = sorted(ranks_set)
            units = sorted(units_set)
            
            unit_rank_counts: Dict[str, Dict[str, int]] = {}
            for _, row in q.iterrows():
                unit = str(row["UNIT"])
                rk = str(row["RANK"])
                cnt = int(row["COUNT"])
                unit_rank_counts.setdefault(unit, {})
                unit_rank_counts[unit][rk] = unit_rank_counts[unit].get(rk, 0) + cnt
            
            for u in units:
                unit_rank_counts.setdefault(u, {})
                for rk in ranks:
                    unit_rank_counts[u].setdefault(rk, 0)
            
            unit_totals: Dict[str, int] = {u: sum(unit_rank_counts[u].values()) for u in units}
            zeros = [u for u, t in unit_totals.items() if t == 0]
            if zeros:
                return False, f"Quota error: these units have total 0: {', '.join(zeros[:10])}", None, None, None, None
            
            return True, "Quota Excel loaded (LONG format).", unit_rank_counts, unit_totals, units, ranks
        
        wide_cols = [c for c in df.columns if c != unit_col]
        
        ignore_names = {"total", "remarks", "note", "comments"}
        cleaned_wide_cols = []
        for c in wide_cols:
            c_norm = str(c).strip().lower()
            if c_norm in ignore_names:
                continue
            cleaned_wide_cols.append(c)
        
        if not cleaned_wide_cols:
            return False, "Quota Excel format not recognized.", None, None, None, None
        
        q2 = df[[unit_col] + cleaned_wide_cols].copy()
        q2 = q2.rename(columns={unit_col: "UNIT"})
        q2["UNIT"] = q2["UNIT"].astype(str).map(_norm)
        
        ranks = [str(c).strip().upper() for c in cleaned_wide_cols]
        units = sorted([u for u in q2["UNIT"].dropna().tolist() if str(u).strip() != ""])
        
        unit_rank_counts: Dict[str, Dict[str, int]] = {}
        
        for _, row in q2.iterrows():
            unit = str(row["UNIT"]).strip()
            if not unit:
                continue
            unit_rank_counts.setdefault(unit, {})
            for col, rk in zip(cleaned_wide_cols, ranks):
                val = row[col]
                if pd.isna(val) or str(val).strip() == "":
                    cnt = 0
                else:
                    cnt = int(pd.to_numeric(val, errors="coerce") or 0)
                if cnt < 0:
                    return False, f"Negative quota found at unit '{unit}', rank '{rk}'.", None, None, None, None
                unit_rank_counts[unit][rk] = unit_rank_counts[unit].get(rk, 0) + cnt
        
        for u in units:
            unit_rank_counts.setdefault(u, {})
            for rk in ranks:
                unit_rank_counts[u].setdefault(rk, 0)
        
        unit_totals: Dict[str, int] = {u: sum(unit_rank_counts[u].values()) for u in units}
        
        zeros = [u for u, t in unit_totals.items() if t == 0]
        if zeros:
            return False, f"Quota error: these units have total 0: {', '.join(zeros[:10])}", None, None, None, None
        
        ranks = sorted(list({r for r in ranks}))
        
        return True, "Quota Excel loaded (WIDE format).", unit_rank_counts, unit_totals, sorted(unit_rank_counts.keys()), ranks
    
    except Exception as e:
        return False, f"Failed to load quota Excel: {e}", None, None, None, None