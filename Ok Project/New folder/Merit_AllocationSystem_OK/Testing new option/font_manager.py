from __future__ import annotations

from PyQt6.QtGui import QFont, QFontDatabase


def available_fonts() -> list[str]:
    return QFontDatabase.families()


def pick_best_bangla_font(preferred: str | None = None) -> str:
    fonts = set(available_fonts())
    
    if preferred and preferred in fonts:
        return preferred
    
    for f in ["SutonnyMJ", "SolaimanLipi", "Nikosh", "Nirmala UI", "Vrinda", "Arial Unicode MS"]:
        if f in fonts:
            return f
    
    return QFont().family()


def make_app_font(size: int = 10, preferred: str | None = None) -> QFont:
    fam = pick_best_bangla_font(preferred)
    return QFont(fam, size)