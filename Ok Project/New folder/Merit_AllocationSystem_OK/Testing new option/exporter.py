from __future__ import annotations

from typing import Dict, Any, Optional, List
from datetime import datetime

import pandas as pd


def export_allocation_to_excel(
    path: str,
    allocation,
    options: Optional[Dict[str, Any]] = None
) -> None:
    options = options or {}
    include_name = bool(options.get("include_name", True))
    include_rank = bool(options.get("include_rank", True))
    include_unit_stats_sheet = bool(options.get("include_unit_stats_sheet", True))
    include_member_sheet = bool(options.get("include_member_sheet", True))
    sheet_members = str(options.get("sheet_members", "ALLOCATION"))
    sheet_summary = str(options.get("sheet_summary", "SUMMARY"))
    
    if allocation is None:
        raise ValueError("Allocation result is None.")
    
    assignments = getattr(allocation, "assignments", None)
    if not isinstance(assignments, dict) or not assignments:
        raise ValueError("Invalid allocation.assignments")
    
    overall_avg = float(getattr(allocation, "overall_avg", 0.0))
    unit_sums = getattr(allocation, "unit_sums", {}) or {}
    unit_avgs = getattr(allocation, "unit_avgs", {}) or {}
    locked_counts = getattr(allocation, "locked_counts", {}) or {}
    
    member_rows: List[Dict[str, Any]] = []
    for unit, members in assignments.items():
        for st in members:
            sid = getattr(st, "sid", getattr(st, "id", ""))
            name = getattr(st, "name", "")
            rank = getattr(st, "rank", "")
            merit = getattr(st, "merit", None)
            
            row: Dict[str, Any] = {"UNIT": unit, "ID": str(sid), "MERIT": float(merit) if merit is not None else None}
            if include_name:
                row["NAME"] = str(name)
            if include_rank:
                row["RANK"] = str(rank)
            
            member_rows.append(row)
    
    df_members = pd.DataFrame(member_rows)
    
    cols = ["UNIT", "ID"]
    if include_name:
        cols.append("NAME")
    if include_rank:
        cols.append("RANK")
    cols.append("MERIT")
    df_members = df_members[cols]
    
    if "MERIT" in df_members.columns:
        df_members = df_members.sort_values(["UNIT", "MERIT"], ascending=[True, False])
    
    summary_rows: List[Dict[str, Any]] = []
    for unit in sorted(assignments.keys()):
        cnt = len(assignments[unit])
        locked = int(locked_counts.get(unit, 0)) if isinstance(locked_counts, dict) else 0
        s = float(unit_sums.get(unit, 0.0)) if isinstance(unit_sums, dict) else 0.0
        avg = float(unit_avgs.get(unit, 0.0)) if isinstance(unit_avgs, dict) else 0.0
        dev = avg - overall_avg
        
        summary_rows.append({
            "UNIT": unit, "COUNT": cnt, "LOCKED": locked,
            "SUM": round(s, 4), "AVG": round(avg, 6), "DEV": round(dev, 6)
        })
    
    df_summary = pd.DataFrame(summary_rows)
    
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        if include_member_sheet:
            df_members.to_excel(writer, index=False, sheet_name=sheet_members)
        if include_unit_stats_sheet:
            df_summary.to_excel(writer, index=False, sheet_name=sheet_summary)
        
        meta = pd.DataFrame([{
            "EXPORTED_AT": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "OVERALL_AVG": overall_avg, "TOTAL_STUDENTS": len(df_members), "TOTAL_UNITS": len(assignments)
        }])
        meta.to_excel(writer, index=False, sheet_name="META")