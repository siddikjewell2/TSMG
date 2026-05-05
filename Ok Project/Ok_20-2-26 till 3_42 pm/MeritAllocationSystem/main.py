#!/usr/bin/env python
from __future__ import annotations
import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auth.login_window import LoginWindow
from main_dashboard import DashboardWindow
from app import apply_theme

def main():
    app = QApplication(sys.argv)
    app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling)
    
    # Apply theme
    apply_theme(app)
    
    # Show login
    login = LoginWindow()
    if login.exec() == LoginWindow.DialogCode.Accepted:
        # Show main dashboard
        dashboard = DashboardWindow(login.current_user)
        dashboard.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()