from __future__ import annotations

import json
import hmac
import hashlib
import base64
import sys
from datetime import datetime, timedelta, timezone
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QMessageBox, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QClipboard

SECRET_KEY = b"MERIT_SYSTEM_PRIVATE_SECRET_2025"


def _sign(payload_bytes: bytes) -> str:
    sig = hmac.new(SECRET_KEY, payload_bytes, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(sig).decode("utf-8").rstrip("=")


def _b32_encode_nopad(b: bytes) -> str:
    return base64.b32encode(b).decode("ascii").rstrip("=").upper()


def _group4(s: str) -> str:
    return "-".join(s[i:i + 4] for i in range(0, len(s), 4))


def make_renew_key(machine_code: str, extra_days: int = 365) -> str:
    mc = (machine_code or "").strip().upper()
    if not mc:
        raise ValueError("Machine code is required")
    
    issued = datetime.now(timezone.utc)
    expires = issued + timedelta(days=extra_days)
    
    payload = {
        "machine_code": mc,
        "issued_at": issued.isoformat().replace("+00:00", "Z"),
        "expires_at": expires.isoformat().replace("+00:00", "Z"),
    }
    
    payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
    signature = _sign(payload_bytes)
    
    pack = dict(payload)
    pack["signature"] = signature
    
    raw = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    b32 = _b32_encode_nopad(raw)
    
    return _group4(b32)


class AdminToolGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Renewal Tool")
        self.setFixedSize(600, 500)
        
        # Apply style
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: #ffffff;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }
            QLabel {
                color: #ffffff;
                padding: 5px;
            }
            QLineEdit, QSpinBox {
                background-color: #2a2a3c;
                color: #ffffff;
                border: 1px solid #3a3a4c;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
            }
            QLineEdit:focus, QSpinBox:focus {
                border: 1px solid #4361ee;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a2a3c, stop:1 #1e1e2e);
                color: #ffffff;
                border: 1px solid #3a3a4c;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 600;
                min-width: 100px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a3a4c, stop:1 #2a2a3c);
            }
            QPushButton#primary {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4361ee, stop:1 #3a56d9);
                border: none;
            }
            QTextEdit {
                background-color: #2a2a3c;
                color: #4ade80;
                border: 1px solid #3a3a4c;
                border-radius: 6px;
                padding: 10px;
                font-family: 'Courier New', monospace;
                font-size: 14px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("🔐 ADMIN RENEWAL TOOL")
        title.setStyleSheet("font-size: 22px; font-weight: 800; color: #4361ee;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Generate renewal keys for clients")
        subtitle.setStyleSheet("color: #a0a8c0; font-size: 14px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Machine Code Input
        layout.addWidget(QLabel("📱 Machine Code (from client):"))
        self.machine_code = QLineEdit()
        self.machine_code.setPlaceholderText("Paste machine code here...")
        layout.addWidget(self.machine_code)
        
        # Days Input
        days_layout = QHBoxLayout()
        days_layout.addWidget(QLabel("📅 Days to add:"))
        self.days = QSpinBox()
        self.days.setMinimum(1)
        self.days.setMaximum(3650)
        self.days.setValue(365)
        self.days.setSuffix(" days")
        days_layout.addWidget(self.days)
        days_layout.addStretch()
        layout.addLayout(days_layout)
        
        layout.addSpacing(10)
        
        # Generate Button
        self.generate_btn = QPushButton("🔑 GENERATE RENEW KEY")
        self.generate_btn.setObjectName("primary")
        self.generate_btn.clicked.connect(self.generate_key)
        layout.addWidget(self.generate_btn)
        
        layout.addSpacing(20)
        
        # Result
        layout.addWidget(QLabel("✅ Generated Renew Key:"))
        self.result = QLineEdit()
        self.result.setReadOnly(True)
        self.result.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e2e;
                color: #4ade80;
                border: 2px solid #4ade80;
                font-family: 'Courier New', monospace;
                font-size: 16px;
                font-weight: bold;
                padding: 12px;
            }
        """)
        layout.addWidget(self.result)
        
        # Copy Button
        copy_btn = QPushButton("📋 Copy to Clipboard")
        copy_btn.clicked.connect(self.copy_to_clipboard)
        layout.addWidget(copy_btn)
        
        layout.addStretch()
        
        # Footer
        footer = QLabel("© 2024 - Artillery Centre and School")
        footer.setStyleSheet("color: #a0a8c0; font-size: 11px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)
        
        self.setLayout(layout)
    
    def generate_key(self):
        mc = self.machine_code.text().strip().upper()
        if not mc:
            QMessageBox.warning(self, "Error", "Please enter machine code!")
            return
        
        try:
            days = self.days.value()
            key = make_renew_key(mc, days)
            self.result.setText(key)
            QMessageBox.information(self, "Success", f"Renew key generated successfully!\nValid for {days} days.")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def copy_to_clipboard(self):
        if self.result.text():
            clipboard = QApplication.clipboard()
            clipboard.setText(self.result.text())
            QMessageBox.information(self, "Copied", "Renew key copied to clipboard!")


def main():
    app = QApplication(sys.argv)
    window = AdminToolGUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()