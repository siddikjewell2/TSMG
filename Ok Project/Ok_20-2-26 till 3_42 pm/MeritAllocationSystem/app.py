from __future__ import annotations

import os
from PyQt6.QtWidgets import QApplication


def apply_theme(app: QApplication) -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    qss_path = os.path.join(base_dir, "ui", "theme.qss")
    
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())