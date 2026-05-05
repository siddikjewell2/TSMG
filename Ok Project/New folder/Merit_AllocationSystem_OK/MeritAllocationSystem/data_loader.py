from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional

import pandas as pd


CANON = {
    "id": ["ID", "Id", "StudentId", "STUDENT_ID", "ROLL", "ROLLNO"],
    "name": ["NAME", "Name", "StudentName", "STUDENT_NAME"],
    "dept": ["DEPARTMENT", "Department", "DEPT", "DIVISION", "SECTION"],
    "merit": ["MERIT", "Merit", "MERIT_POSITION", "MARIT POSITION", "POSITION"],
    "fixed": ["FIXEDUNIT", "FixedUnit", "FIXED_UNIT", "UNIT_FIXED"],
    "height": ["HEIGHT", "Height"],
    "rank": ["RANK", "Rank", "POST", "DESIGNATION"],
    "trade": ["TRADE", "Trade", "TRD"],
}

from exceptions import FileLoadError, QuotaMismatchError

def load_excel(file_path: str) -> Tuple[bool, str, Optional[MeritDataset]]:
    try:
        # ... existing code ...
        
        if quota_total != total_students:
            raise QuotaMismatchError(total_students, quota_total)
            
    except QuotaMismatchError as e:
        return False, str(e), None
    except pd.errors.EmptyDataError:
        return False, f"File '{file_path}' is empty", None
    except pd.errors.ParserError as e:
        return False, f"Cannot parse Excel file: {e}", None
    except Exception as e:
        return False, f"Unexpected error: {e}", None
    
def _norm(s: str) -> str:
    return " ".join(str(s).strip().upper().split())


def _find_column(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    norm_map = {_norm(c): c for c in df.columns}
    for cand in candidates:
        key = _norm(cand)
        if key in norm_map:
            return norm_map[key]
    cols_norm = list(norm_map.keys())
    for cand in candidates:
        key = _norm(cand)
        for cn in cols_norm:
            if key in cn:
                return norm_map[cn]
    return None


@dataclass
class StudentRow:
    sid: str
    name: str
    dept: str
    merit: int
    fixed_unit: str
    height: str
    rank: str
    trade: str


@dataclass
class MeritDataset:
    df: pd.DataFrame
    total_students: int
    total_merit: int
    overall_avg: float
    units: List[str]
    students: List[StudentRow]


def load_excel(file_path: str) -> Tuple[bool, str, Optional[MeritDataset]]:
    try:
        raw = pd.read_excel(file_path)
        
        id_col = _find_column(raw, CANON["id"])
        name_col = _find_column(raw, CANON["name"])
        dept_col = _find_column(raw, CANON["dept"])
        merit_col = _find_column(raw, CANON["merit"])
        fixed_col = _find_column(raw, CANON["fixed"])
        height_col = _find_column(raw, CANON["height"])
        rank_col = _find_column(raw, CANON["rank"])
        trade_col = _find_column(raw, CANON["trade"])
        
        missing = []
        if id_col is None: missing.append("Id")
        if name_col is None: missing.append("Name")
        if dept_col is None: missing.append("Department")
        if merit_col is None: missing.append("Merit")
        if missing:
            return False, f"Excel missing required columns: {', '.join(missing)}", None
        
        keep_cols = [id_col, name_col, dept_col, merit_col]
        if fixed_col: keep_cols.append(fixed_col)
        if height_col: keep_cols.append(height_col)
        if rank_col: keep_cols.append(rank_col)
        if trade_col: keep_cols.append(trade_col)
        
        df = raw[keep_cols].copy()
        
        cols_new = ["SID", "NAME", "DEPT", "MERIT"]
        if fixed_col: cols_new.append("FIXED_UNIT")
        if height_col: cols_new.append("HEIGHT")
        if rank_col: cols_new.append("RANK")
        if trade_col: cols_new.append("TRADE")
        df.columns = cols_new
        
        if "FIXED_UNIT" not in df.columns: df["FIXED_UNIT"] = ""
        if "HEIGHT" not in df.columns: df["HEIGHT"] = ""
        if "RANK" not in df.columns: df["RANK"] = ""
        if "TRADE" not in df.columns: df["TRADE"] = ""
        
        df["SID"] = df["SID"].astype(str).str.strip()
        df["NAME"] = df["NAME"].astype(str).str.strip()
        df["DEPT"] = df["DEPT"].astype(str).str.strip()
        df["FIXED_UNIT"] = df["FIXED_UNIT"].astype(str).str.strip()
        df["HEIGHT"] = df["HEIGHT"].astype(str).str.strip()
        df["RANK"] = df["RANK"].astype(str).str.strip()
        df["TRADE"] = df["TRADE"].astype(str).str.strip()
        
        df = df[(df["SID"] != "") & (df["NAME"] != "") & (df["DEPT"] != "")]
        
        df["MERIT"] = pd.to_numeric(df["MERIT"], errors="coerce")
        df = df[df["MERIT"].notna()]
        df["MERIT"] = df["MERIT"].astype(int)
        
        grp = df.groupby("SID")["NAME"].nunique()
        bad_ids = grp[grp > 1].index.tolist()
        if bad_ids:
            sample = ", ".join(bad_ids[:10])
            return False, f"Data error: same Id has multiple Names. Ids: {sample}", None
        
        df = df.drop_duplicates(subset=["SID"], keep="first")
        
        total_students = int(len(df))
        total_merit = int(df["MERIT"].sum())
        overall_avg = float(df["MERIT"].mean()) if total_students else 0.0
        
        units = sorted(df["DEPT"].unique().tolist())
        
        def norm_upper(x: str) -> str:
            return " ".join(str(x).strip().upper().split())
        
        df["RANK"] = df["RANK"].apply(norm_upper)
        df["TRADE"] = df["TRADE"].apply(norm_upper)
        
        students: List[StudentRow] = []
        for _, r in df.iterrows():
            students.append(StudentRow(
                sid=str(r["SID"]), name=str(r["NAME"]), dept=str(r["DEPT"]),
                merit=int(r["MERIT"]), fixed_unit=str(r["FIXED_UNIT"]),
                height=str(r["HEIGHT"]), rank=str(r["RANK"]), trade=str(r["TRADE"])
            ))
        
        return True, "Excel loaded successfully.", MeritDataset(
            df=df, total_students=total_students, total_merit=total_merit,
            overall_avg=overall_avg, units=units, students=students
        )
    
    except Exception as e:
        return False, f"Failed to load Excel: {e}", None