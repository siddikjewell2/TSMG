from __future__ import annotations

from typing import Dict, List, Optional, Tuple
import pandas as pd


def _norm_text(x: object) -> str:
    if x is None:
        return ""
    s = str(x).strip()
    s = " ".join(s.split())
    return s


def _col_key(name: str) -> str:
    return _norm_text(name).replace("_", "").replace(" ", "").lower()


def _find_sheet_with_headers(xls: pd.ExcelFile) -> Tuple[str, int, List[str]]:
    header_candidates = [
        {"department", "dept"},
        {"trade", "trades"},
        {"count", "quota", "qty", "number"},
    ]
    
    for sheet in xls.sheet_names:
        df0 = pd.read_excel(xls, sheet_name=sheet, header=None, nrows=25)
        for r in range(min(10, len(df0))):
            row = df0.iloc[r].tolist()
            cols = [_norm_text(c) for c in row]
            keys = [_col_key(c) for c in cols]
            
            has_dept = any(k in {"department", "dept"} for k in keys)
            has_trade = any(k in {"trade", "trades"} for k in keys)
            has_count = any(k in {"count", "quota", "qty", "number"} for k in keys)
            
            if has_dept and has_trade and has_count:
                return sheet, r, cols
    
    first = xls.sheet_names[0]
    dfh = pd.read_excel(xls, sheet_name=first, header=0, nrows=1)
    return first, 0, list(dfh.columns)


def load_trade_quota_excel(path: str):
    try:
        xls = pd.ExcelFile(path)
    except Exception as e:
        return False, f"Cannot open quota excel: {e}", None, None, None, None
    
    sheet, header_row, _ = _find_sheet_with_headers(xls)
    
    try:
        df = pd.read_excel(xls, sheet_name=sheet, header=header_row)
    except Exception as e:
        return False, f"Failed to read sheet '{sheet}': {e}", None, None, None, None
    
    df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]
    
    col_map: Dict[str, str] = {}
    for c in df.columns:
        k = _col_key(str(c))
        if k in {"department", "dept"} and "department" not in col_map:
            col_map["department"] = c
        elif k in {"trade", "trades"} and "trade" not in col_map:
            col_map["trade"] = c
        elif k in {"count", "quota", "qty", "number"} and "count" not in col_map:
            col_map["count"] = c
    
    missing = [k for k in ["department", "trade", "count"] if k not in col_map]
    if missing:
        return False, f"Trade Quota Excel missing columns: {', '.join(missing)}", None, None, None, None
    
    dept_col = col_map["department"]
    trade_col = col_map["trade"]
    count_col = col_map["count"]
    
    alias_map: Dict[str, str] = {}
    if "Aliases" in xls.sheet_names:
        try:
            adf = pd.read_excel(xls, sheet_name="Aliases")
            raw_col, can_col = None, None
            for c in adf.columns:
                ck = _col_key(str(c))
                if ck in {"raw", "source", "from"}:
                    raw_col = c
                if ck in {"canonical", "to", "target", "standard"}:
                    can_col = c
            if raw_col and can_col:
                for _, row in adf.iterrows():
                    raw = _norm_text(row.get(raw_col))
                    can = _norm_text(row.get(can_col))
                    if raw and can:
                        alias_map[raw.upper()] = can
        except Exception:
            alias_map = {}
    
    def canon_dept(d: object) -> str:
        s = _norm_text(d)
        if not s:
            return ""
        u = s.upper()
        if u in alias_map:
            return alias_map[u]
        return s
    
    df = df.copy()
    df[dept_col] = df[dept_col].apply(canon_dept)
    df[trade_col] = df[trade_col].apply(_norm_text)
    
    df = df[df[dept_col].astype(str).str.strip() != ""]
    df = df[df[trade_col].astype(str).str.strip() != ""]
    df = df[df[count_col].notna()]
    
    def to_int(x):
        try:
            return int(float(str(x).strip()))
        except Exception:
            return 0
    
    df[count_col] = df[count_col].apply(to_int)
    df = df[df[count_col] > 0]
    
    if df.empty:
        return False, f"No valid quota rows found in sheet '{sheet}'.", None, None, None, None
    
    dept_trade_counts: Dict[str, Dict[str, int]] = {}
    dept_totals: Dict[str, int] = {}
    departments: List[str] = []
    trades_set = set()
    
    for _, row in df.iterrows():
        d = canon_dept(row.get(dept_col))
        t = _norm_text(row.get(trade_col))
        c = int(row.get(count_col, 0) or 0)
        
        if not d or not t or c <= 0:
            continue
        
        dept_trade_counts.setdefault(d, {})
        dept_trade_counts[d][t] = dept_trade_counts[d].get(t, 0) + c
        dept_totals[d] = dept_totals.get(d, 0) + c
        trades_set.add(t)
    
    departments = sorted(dept_trade_counts.keys())
    trades = sorted(trades_set)
    
    msg = f"Loaded quota from sheet '{sheet}'. Departments: {len(departments)} | Trades: {len(trades)}"
    return True, msg, dept_trade_counts, dept_totals, departments, trades