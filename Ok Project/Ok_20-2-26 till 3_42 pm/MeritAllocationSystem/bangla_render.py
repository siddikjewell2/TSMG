from __future__ import annotations
import re
from PyQt6.QtGui import QFont, QFontDatabase
from PyQt6.QtWidgets import QTableWidgetItem

# Unicode Bangla range
_BN_UNICODE_RE = re.compile(r"[\u0980-\u09FF]")

# Common Bangla fonts in order of preference
BANGLA_FONTS = [
    "Siyam Rupali",
    "SolaimanLipi",
    "Nikosh",
    "Bangla",
    "Vrinda",
    "Shonar Bangla",
    "SutonnyMJ",  # Fallback for Bijoy
]

def _has_bn_unicode(s: str) -> bool:
    return bool(_BN_UNICODE_RE.search(s or ""))

def _looks_like_bijoy(s: str) -> bool:
    if not s:
        return False
    if _has_bn_unicode(s):
        return False
    if re.fullmatch(r"[0-9\s\-\+\.]+", s):
        return False
    # Bijoy text typically has more capital letters
    capital_ratio = sum(1 for c in s if c.isupper()) / len(s) if s else 0
    return capital_ratio > 0.3

def convert_to_unicode(text: str) -> str:
    """Convert Bijoy to Unicode if needed"""
    if not text or _has_bn_unicode(text):
        return text
    
    if _looks_like_bijoy(text):
        from bijoy_converter import bijoy_to_unicode
        return bijoy_to_unicode(text)
    
    return text

def get_best_bangla_font() -> str:
    """Get the best available Bangla font"""
    available = set(QFontDatabase.families())
    for font in BANGLA_FONTS:
        if font in available:
            return font
    return QFont().family()

def make_item(text: str, *, size: int = 10, convert_bangla: bool = True) -> QTableWidgetItem:
    """Create table item with Bangla support"""
    if convert_bangla:
        text = convert_to_unicode(text)
    
    item = QTableWidgetItem("" if text is None else str(text))
    
    if _has_bn_unicode(item.text()):
        bangla_font = get_best_bangla_font()
        if bangla_font:
            item.setFont(QFont(bangla_font, size))
    
    return item

def make_label(text: str, size: int = 10, bold: bool = False) -> QLabel:
    """Create label with Bangla support"""
    from PyQt6.QtWidgets import QLabel
    
    converted = convert_to_unicode(text) if text else ""
    label = QLabel(converted)
    
    if _has_bn_unicode(converted):
        bangla_font = get_best_bangla_font()
        if bangla_font:
            font = QFont(bangla_font, size)
            font.setBold(bold)
            label.setFont(font)
    
    return label