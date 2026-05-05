from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox,
    QPushButton
)


class ExportOptionsDialog(QDialog):
    def __init__(self, *, allow_name: bool):
        super().__init__()
        self.setWindowTitle("Export Options")
        self.setMinimumWidth(420)
        self.setModal(True)
        
        root = QVBoxLayout()
        root.setSpacing(10)
        
        title = QLabel("Choose what to include in export")
        title.setStyleSheet("font-size:14px; font-weight:800;")
        root.addWidget(title)
        
        self.cb_name = QCheckBox("Include Name column")
        self.cb_name.setEnabled(allow_name)
        self.cb_name.setChecked(bool(allow_name))
        root.addWidget(self.cb_name)
        
        self.cb_dept = QCheckBox("Include Department column")
        self.cb_dept.setChecked(True)
        root.addWidget(self.cb_dept)
        
        self.cb_height = QCheckBox("Include Height column")
        self.cb_height.setChecked(False)
        root.addWidget(self.cb_height)
        
        self.cb_fixed = QCheckBox("Include FixedUnit column")
        self.cb_fixed.setChecked(True)
        root.addWidget(self.cb_fixed)
        
        btns = QHBoxLayout()
        btns.addStretch(1)
        ok = QPushButton("OK")
        ok.clicked.connect(self.accept)
        btns.addWidget(ok)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btns.addWidget(cancel)
        root.addLayout(btns)
        
        self.setLayout(root)
    
    def options(self) -> dict:
        return {
            "include_name": self.cb_name.isChecked(),
            "include_dept": self.cb_dept.isChecked(),
            "include_height": self.cb_height.isChecked(),
            "include_fixed": self.cb_fixed.isChecked(),
        }