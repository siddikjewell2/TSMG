from __future__ import annotations

import sys
import io
import os
import threading
import time
from datetime import datetime
from PyQt6.QtWidgets import QApplication

# Windows console UTF-8 fix - improved version
if sys.platform == 'win32':
    try:
        if sys.stdout is not None and hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='ignore')
        if sys.stderr is not None and hasattr(sys.stderr, 'buffer'):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='ignore')
    except (AttributeError, TypeError):
        # Handle cases when stdout/stderr are None or don't have buffer
        pass

import config
from auth.login_window import LoginWindow
from auth.users import init_db
from backup.backup_manager import BackupManager


def apply_theme(app: QApplication) -> None:
    """Apply global styling"""
    qss = """
    QWidget {
        font-family: "Segoe UI", "Arial", sans-serif;
        font-size: 12px;
    }
    QPushButton {
        background: #FFFFFF;
        border: 1px solid #00000033;
        padding: 8px 12px;
        border-radius: 10px;
        font-weight: 600;
    }
    QPushButton:hover { background: #F3F3F3; }
    QPushButton:pressed { background: #E8E8E8; }
    """
    app.setStyleSheet(qss)


def backup_scheduler():
    """Run backup every day at 2 AM"""
    backup_mgr = BackupManager()
    while True:
        try:
            now = datetime.now()
            if now.hour == 2 and now.minute == 0:
                print(f"Running automatic backup...")
                backup_mgr.auto_backup()
                time.sleep(60)
            time.sleep(30)
        except Exception as e:
            print(f"Backup scheduler error: {e}")
            time.sleep(60)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(getattr(config, "APP_NAME", "Merit Allocation System"))
    apply_theme(app)
    
    try:
        init_db()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database init warning: {e}")
    
    # Start backup thread
    backup_thread = threading.Thread(target=backup_scheduler, daemon=True)
    backup_thread.start()
    
    w = LoginWindow()
    w.show()
    
    return app.exec()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AttributeError as e:
        # Fallback for NoneType errors
        if "'NoneType' object has no attribute 'buffer'" in str(e):
            # Re-run without stdout redirection
            os.environ["PYTHONIOENCODING"] = "utf-8"
            main()
        else:
            raise