from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QHBoxLayout, QMessageBox, QComboBox
)

from auth.users import create_user, change_password, User


class AdminPanelDialog(QDialog):
    def __init__(self, admin_user: User):
        super().__init__()
        self.admin_user = admin_user
        
        self.setWindowTitle("Admin Panel")
        self.setMinimumWidth(520)
        self.setModal(True)
        
        root = QVBoxLayout()
        root.setSpacing(10)
        
        title = QLabel("Admin Panel")
        title.setStyleSheet("font-size:16px; font-weight:700;")
        root.addWidget(title)
        
        root.addWidget(QLabel("Create New User"))
        
        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText("username")
        root.addWidget(self.new_username)
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("password")
        root.addWidget(self.new_password)
        
        self.new_role = QComboBox()
        self.new_role.addItems(["user", "admin"])
        root.addWidget(self.new_role)
        
        btn_create = QPushButton("Create User")
        btn_create.clicked.connect(self._create_user)
        root.addWidget(btn_create)
        
        root.addWidget(QLabel(""))
        root.addWidget(QLabel("Change Password (Any User)"))
        
        self.target_username = QLineEdit()
        self.target_username.setPlaceholderText("target username")
        root.addWidget(self.target_username)
        
        self.target_new_password = QLineEdit()
        self.target_new_password.setPlaceholderText("new password")
        root.addWidget(self.target_new_password)
        
        btn_change = QPushButton("Change Password")
        btn_change.clicked.connect(self._change_password)
        root.addWidget(btn_change)
        
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.reject)
        root.addWidget(btn_close)
        
        self.setLayout(root)
    
    def _create_user(self):
        u = self.new_username.text().strip()
        p = self.new_password.text().strip()
        role = self.new_role.currentText().strip()
        
        ok, msg = create_user(u, p, role=role)
        if not ok:
            QMessageBox.warning(self, "Failed", msg)
            return
        QMessageBox.information(self, "Success", msg)
        self.new_username.clear()
        self.new_password.clear()
    
    def _change_password(self):
        t = self.target_username.text().strip()
        p = self.target_new_password.text().strip()
        
        ok, msg = change_password(t, p)
        if not ok:
            QMessageBox.warning(self, "Failed", msg)
            return
        QMessageBox.information(self, "Success", msg)
        self.target_username.clear()
        self.target_new_password.clear()