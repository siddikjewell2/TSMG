from __future__ import annotations

import os
from datetime import datetime
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PyQt6.QtCore import Qt

from license.license_manager import LicenseManager, LicenseError


class RenewalDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.license_manager = LicenseManager()
        self.setup_ui()
        self.load_license_info()
    
    def setup_ui(self):
        self.setWindowTitle("License Information")
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("License Status")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # License info
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("font-size: 12px; margin: 10px;")
        layout.addWidget(self.info_label)
        
        # Days remaining
        self.days_label = QLabel()
        self.days_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.days_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(self.days_label)
        
        # Renew button
        self.renew_btn = QPushButton("Renew License")
        self.renew_btn.clicked.connect(self.renew_license)
        layout.addWidget(self.renew_btn)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def load_license_info(self):
        """লাইসেন্স তথ্য লোড"""
        if self.license_manager.verify_license():
            data = self.license_manager._license_data
            expiry = datetime.fromisoformat(data['expiry'])
            days = self.license_manager.days_remaining()
            
            self.info_label.setText(
                f"Machine: {data.get('machine_name', 'Unknown')}\n"
                f"License Key: {data['license_key'][:8]}...\n"
                f"Expiry: {expiry.strftime('%Y-%m-%d')}"
            )
            self.days_label.setText(f"{days} days remaining")
            
            if days < 30:
                self.days_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #FF9800;")
            if days < 7:
                self.days_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        else:
            self.info_label.setText("No valid license found")
            self.days_label.setText("EXPIRED")
            self.days_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
    
    def renew_license(self):
        """লাইসেন্স রিনিউ"""
        # TODO: Implement actual renewal logic
        QMessageBox.information(
            self,
            "Renew License",
            "Please contact the developer for license renewal:\n\n"
            f"{config.DEVELOPER_NAME}\n"
            f"Phone: {config.DEVELOPER_PHONE_1}\n"
            f"Email: {config.DEVELOPER_EMAIL}"
        )