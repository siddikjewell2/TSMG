from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QMessageBox, QLineEdit
)

from license.license_manager import (
    check_license, renew_license, get_license_path
)
from license.machine_id import get_machine_code

import config


class RenewalDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("License / Renewal")
        self.setMinimumSize(720, 520)
        self.setModal(True)
        
        root = QVBoxLayout()
        root.setSpacing(10)
        
        title = QLabel("License Status & Renewal")
        title.setStyleSheet("font-size:18px; font-weight:900;")
        root.addWidget(title)
        
        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("color:#333;")
        root.addWidget(self.lbl_status)
        
        mc_row = QHBoxLayout()
        mc_row.addWidget(QLabel("Machine Code:"))
        self.machine_code = QLineEdit(get_machine_code())
        self.machine_code.setReadOnly(True)
        mc_row.addWidget(self.machine_code, stretch=1)
        
        btn_copy = QPushButton("Copy")
        btn_copy.clicked.connect(self._copy_machine_code)
        mc_row.addWidget(btn_copy)
        root.addLayout(mc_row)
        
        root.addWidget(QLabel("Paste Renew Key (from Admin):"))
        self.txt_key = QTextEdit()
        self.txt_key.setPlaceholderText("Paste renew key here...")
        root.addWidget(self.txt_key, stretch=1)
        
        btn_row = QHBoxLayout()
        self.btn_renew = QPushButton("Renew")
        self.btn_renew.clicked.connect(self._do_renew)
        btn_row.addWidget(self.btn_renew)
        
        self.btn_close = QPushButton("Close")
        self.btn_close.clicked.connect(self.accept)
        btn_row.addWidget(self.btn_close)
        
        btn_row.addStretch(1)
        root.addLayout(btn_row)
        
        dev = QLabel(
            f"Developer: {config.DEVELOPER_NAME} | Phone: {config.DEVELOPER_PHONE_1}, {config.DEVELOPER_PHONE_2} | Email: {config.DEVELOPER_EMAIL}"
        )
        dev.setWordWrap(True)
        dev.setStyleSheet("color:#000000; font-size:11px;")
        dev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(dev)
        
        path_lbl = QLabel(f"License file: {get_license_path()}")
        path_lbl.setStyleSheet("color:#000000; font-size:10px;")
        path_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(path_lbl)
        
        self.setLayout(root)
        self._refresh()
    
    def _refresh(self):
        st = check_license()
        if st.ok:
            self.lbl_status.setText(f"Status: ACTIVE | Expires: {st.expires_at} | Days left: {st.days_left}")
            self.lbl_status.setStyleSheet("color:#2e7d32; font-weight:800;")
        else:
            self.lbl_status.setText(f"Status: NOT ACTIVE | Reason: {st.reason}")
            self.lbl_status.setStyleSheet("color:#c62828; font-weight:800;")
    
    def _copy_machine_code(self):
        cb = self.clipboard()
        if cb:
            cb.setText(self.machine_code.text().strip())
            QMessageBox.information(self, "Copied", "Machine Code copied to clipboard.")
    
    def clipboard(self):
        try:
            from PyQt6.QtWidgets import QApplication
            return QApplication.clipboard()
        except Exception:
            return None
    
    def _do_renew(self):
        key = self.txt_key.toPlainText().strip()
        ok, msg = renew_license(key)
        if ok:
            QMessageBox.information(self, "Success", msg)
            self.txt_key.clear()
            self._refresh()
        else:
            QMessageBox.critical(self, "Failed", msg)