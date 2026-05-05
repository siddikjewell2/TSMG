from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem,
    QLineEdit, QComboBox, QMessageBox, QGroupBox,
    QFormLayout, QDialogButtonBox, QHeaderView
)
from PyQt6.QtCore import Qt

from auth.users import UserManager, User
from audit.audit_logger import AuditLogger


class AdminPanelDialog(QDialog):
    def __init__(self, current_user: User):
        super().__init__()
        self.current_user = current_user
        self.user_manager = UserManager()
        self.audit = AuditLogger()
        self.setWindowTitle("Admin Panel - User Management")
        self.setMinimumSize(800, 500)
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("User Management")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # User table
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(5)
        self.user_table.setHorizontalHeaderLabels([
            "Username", "Full Name", "Role", "Created", "Last Login"
        ])
        self.user_table.horizontalHeader().setStretchLastSection(True)
        self.user_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.user_table)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("Add User")
        self.add_btn.clicked.connect(self.show_add_user_dialog)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("Edit User")
        self.edit_btn.clicked.connect(self.show_edit_user_dialog)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("Delete User")
        self.delete_btn.clicked.connect(self.delete_user)
        self.delete_btn.setStyleSheet("background-color: #f44336; color: white;")
        btn_layout.addWidget(self.delete_btn)
        
        self.change_pass_btn = QPushButton("Change Password")
        self.change_pass_btn.clicked.connect(self.show_change_password_dialog)
        btn_layout.addWidget(self.change_pass_btn)
        
        btn_layout.addStretch()
        
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.load_users)
        btn_layout.addWidget(self.refresh_btn)
        
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        btn_layout.addWidget(self.close_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_users(self):
        """সব ইউজার লোড করে টেবিলে দেখানো"""
        users = self.user_manager.get_all_users()
        
        self.user_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            self.user_table.setItem(row, 0, QTableWidgetItem(user.username))
            self.user_table.setItem(row, 1, QTableWidgetItem(user.full_name))
            self.user_table.setItem(row, 2, QTableWidgetItem(user.role))
            
            created = user.created_at.split('T')[0] if 'T' in user.created_at else user.created_at
            self.user_table.setItem(row, 3, QTableWidgetItem(created))
            
            last_login = user.last_login.split('T')[0] if user.last_login and 'T' in user.last_login else (user.last_login or "Never")
            self.user_table.setItem(row, 4, QTableWidgetItem(last_login))
    
    def get_selected_user(self) -> str | None:
        """সিলেক্টেড ইউজারের username রিটার্ন করে"""
        selected = self.user_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a user")
            return None
        return selected[0].text()
    
    def show_add_user_dialog(self):
        """নতুন ইউজার যোগ করার ডায়ালগ"""
        dialog = UserDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            
            # ইউজার তৈরি
            success = self.user_manager.create_user(
                username=data['username'],
                password=data['password'],
                role=data['role'],
                full_name=data['full_name'],
                created_by=self.current_user.username
            )
            
            if success:
                QMessageBox.information(self, "Success", f"User '{data['username']}' created successfully")
                self.load_users()
            else:
                QMessageBox.critical(self, "Error", f"Username '{data['username']}' already exists")
    
    def show_edit_user_dialog(self):
        """ইউজার এডিট করার ডায়ালগ"""
        username = self.get_selected_user()
        if not username:
            return
        
        # ইউজার খুঁজে বের করা
        users = self.user_manager.get_all_users()
        selected_user = next((u for u in users if u.username == username), None)
        
        if not selected_user:
            QMessageBox.critical(self, "Error", "User not found")
            return
        
        dialog = UserDialog(self, selected_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            
            # TODO: Implement edit functionality
            QMessageBox.information(self, "Info", "Edit functionality coming soon")
    
    def delete_user(self):
        """ইউজার ডিলিট করা"""
        username = self.get_selected_user()
        if not username:
            return
        
        if username == self.current_user.username:
            QMessageBox.warning(self, "Warning", "You cannot delete yourself")
            return
        
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete user '{username}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if confirm == QMessageBox.StandardButton.Yes:
            success = self.user_manager.delete_user(username, self.current_user.username)
            if success:
                QMessageBox.information(self, "Success", f"User '{username}' deleted")
                self.load_users()
            else:
                QMessageBox.critical(self, "Error", f"Failed to delete user '{username}'")
    
    def show_change_password_dialog(self):
        """পাসওয়ার্ড পরিবর্তনের ডায়ালগ"""
        username = self.get_selected_user()
        if not username:
            return
        
        dialog = ChangePasswordDialog(self, username)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            
            success = self.user_manager.change_password(
                username=username,
                old_password=data['old_password'],
                new_password=data['new_password'],
                changed_by=self.current_user.username
            )
            
            if success:
                QMessageBox.information(self, "Success", f"Password changed for '{username}'")
            else:
                QMessageBox.critical(self, "Error", "Failed to change password")


class UserDialog(QDialog):
    def __init__(self, parent=None, user: User = None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("Add User" if not user else "Edit User")
        self.setFixedSize(400, 300)
        self.setup_ui()
        
        if user:
            self.populate_data()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("User Information")
        form_layout = QFormLayout()
        
        self.username_edit = QLineEdit()
        if self.user:  # এডিট মোডে ইউজারনেম পরিবর্তন করা যাবে না
            self.username_edit.setEnabled(False)
        form_layout.addRow("Username:", self.username_edit)
        
        self.fullname_edit = QLineEdit()
        form_layout.addRow("Full Name:", self.fullname_edit)
        
        self.role_combo = QComboBox()
        self.role_combo.addItems(["admin", "operator", "viewer"])
        form_layout.addRow("Role:", self.role_combo)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Leave empty to keep current" if self.user else "Enter password")
        form_layout.addRow("Password:", self.password_edit)
        
        self.confirm_edit = QLineEdit()
        self.confirm_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_edit.setPlaceholderText("Confirm password")
        form_layout.addRow("Confirm:", self.confirm_edit)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def populate_data(self):
        """এডিট মোডে ডাটা পপুলেট"""
        self.username_edit.setText(self.user.username)
        self.fullname_edit.setText(self.user.full_name)
        
        index = self.role_combo.findText(self.user.role)
        if index >= 0:
            self.role_combo.setCurrentIndex(index)
    
    def validate_and_accept(self):
        """ডাটা ভ্যালিডেশন"""
        username = self.username_edit.text().strip()
        fullname = self.fullname_edit.text().strip()
        password = self.password_edit.text()
        confirm = self.confirm_edit.text()
        
        if not username:
            QMessageBox.warning(self, "Error", "Username is required")
            return
        
        if not self.user and not password:
            QMessageBox.warning(self, "Error", "Password is required for new users")
            return
        
        if password and password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return
        
        if password and len(password) < 8:
            QMessageBox.warning(self, "Error", "Password must be at least 8 characters")
            return
        
        self.accept()
    
    def get_data(self):
        """ডায়ালগ থেকে ডাটা সংগ্রহ"""
        return {
            'username': self.username_edit.text().strip(),
            'full_name': self.fullname_edit.text().strip(),
            'role': self.role_combo.currentText(),
            'password': self.password_edit.text()
        }


class ChangePasswordDialog(QDialog):
    def __init__(self, parent=None, username: str = ""):
        super().__init__(parent)
        self.username = username
        self.setWindowTitle(f"Change Password - {username}")
        self.setFixedSize(350, 200)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Password Change")
        form_layout = QFormLayout()
        
        self.old_pass_edit = QLineEdit()
        self.old_pass_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Current Password:", self.old_pass_edit)
        
        self.new_pass_edit = QLineEdit()
        self.new_pass_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("New Password:", self.new_pass_edit)
        
        self.confirm_edit = QLineEdit()
        self.confirm_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Confirm New:", self.confirm_edit)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def validate_and_accept(self):
        """পাসওয়ার্ড ভ্যালিডেশন"""
        old_pass = self.old_pass_edit.text()
        new_pass = self.new_pass_edit.text()
        confirm = self.confirm_edit.text()
        
        if not old_pass:
            QMessageBox.warning(self, "Error", "Current password is required")
            return
        
        if not new_pass:
            QMessageBox.warning(self, "Error", "New password is required")
            return
        
        if new_pass != confirm:
            QMessageBox.warning(self, "Error", "New passwords do not match")
            return
        
        if len(new_pass) < 8:
            QMessageBox.warning(self, "Error", "Password must be at least 8 characters")
            return
        
        self.accept()
    
    def get_data(self):
        """ডায়ালগ থেকে ডাটা সংগ্রহ"""
        return {
            'old_password': self.old_pass_edit.text(),
            'new_password': self.new_pass_edit.text()
        }