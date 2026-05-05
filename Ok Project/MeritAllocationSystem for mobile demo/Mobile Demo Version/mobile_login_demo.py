#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Merit Allocation System - Mobile Demo Version
ফাইনাল ফিক্সড ভার্সন - লোগো ওয়েলকাম ব্যাকের সেন্টার বরাবর
"""

from __future__ import annotations

import sys
import os
import random
import logging
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QMessageBox, 
    QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRect
from PyQt6.QtGui import QPixmap, QColor, QFont, QFontDatabase, QPainter

# লগিং কনফিগারেশন
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# কনফিগারেশন
APP_NAME = "Merit Allocation System (Mobile Demo)"


def get_bangla_font() -> str:
    """Get the best available Bangla font"""
    fonts = QFontDatabase.families()
    bangla_fonts = ["Siyam Rupali", "SolaimanLipi", "Nikosh", "Bangla", "Vrinda", "SutonnyMJ"]
    for font in bangla_fonts:
        if font in fonts:
            return font
    return "Arial"


class MobileScrollingBanner(QLabel):
    """Mobile version scrolling banner - ছোট আকারে"""
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Mobile demo text - ছোট লাইন
        self.lines = [
            "📱 Mobile Demo Version",
            "Merit Allocation System",
            "আর্টিলারি সেন্টার অ্যান্ড স্কুল",
            "ট্রেনিং রেজিমেন্ট",
            "📞 01646236310, 01919250491",
            "📧 siddikjewell2@gmail.com",
            "RootTOP Limited, Mohakhali DOHS",
            "👇 Click for Contact",
            "TSMG - Total Sum Multiple Great",
            "টিএসএমজি - টোটাল সাম মাল্টিপল গ্রেট",
        ]
        self.current_index = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_text)
        
        # Set up banner style - ছোট ফন্ট
        bangla_font = get_bangla_font()
        self.setStyleSheet(f"""
            background-color: #4361ee;
            color: white;
            font-family: '{bangla_font}', 'Segoe UI', Arial, sans-serif;
            font-size: 12px;
            font-weight: 500;
            padding: 8px;
            border-radius: 6px;
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setFixedHeight(60)
        
        # Make it clickable
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mousePressEvent = self.show_contact
        
        # Start scrolling
        self.start_scrolling()
    
    def start_scrolling(self):
        """Start scrolling timer"""
        self.update_text()
        self.timer.start(2500)
    
    def update_text(self):
        """Update banner text"""
        self.setText(self.lines[self.current_index])
        self.current_index = (self.current_index + 1) % len(self.lines)
    
    def show_contact(self, event):
        """Show contact info when clicked"""
        QMessageBox.information(
            self,
            "Contact Developer",
            "📱 Mobile Demo Version\n\n"
            "Developer: মোঃ আবু বকর ছিদ্দিক (Sgt RTD)\n"
            "Service No: 1222976\n"
            "📞 01646236310\n"
            "📞 01919250491\n"
            "📧 siddikjewell2@gmail.com\n\n"
            "Company: RootTOP Limited\n"
            "House 263, Road 19, Mohakhali DOHS, Dhaka"
        )


class MobileLoginWindow(QWidget):
    """Mobile version login window - লোগো ওয়েলকাম ব্যাকের সেন্টার বরাবর"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle(APP_NAME)
        self.setFixedSize(360, 700)
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                font-family: 'Segoe UI', 'Siyam Rupali', Arial, sans-serif;
            }
        """)
        
        self._setup_ui()
        logger.info("Mobile login window initialized")
    
    def _setup_ui(self):
        """Setup mobile UI with proper layout"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)
        
        # ===== TOP SECTION - Logo Centered Exactly =====
        top_container = QVBoxLayout()
        top_container.setSpacing(5)
        top_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Main Logo (three.png) - সেন্টার বরাবর
        logo_container = QHBoxLayout()
        logo_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        logo_label = QLabel()
        logo_label.setFixedSize(90, 90)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        logo_path = "mobile_assets/three.png"
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path)
            if not pix.isNull():
                scaled_pix = pix.scaled(85, 85, Qt.AspectRatioMode.KeepAspectRatio, 
                                        Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(scaled_pix)
            else:
                logo_label.setText("🏢")
                logo_label.setStyleSheet("font-size: 55px; color: #4361ee;")
        else:
            logo_label.setText("🏢")
            logo_label.setStyleSheet("font-size: 55px; color: #4361ee;")
        
        logo_container.addWidget(logo_label)
        top_container.addLayout(logo_container)
        
        # Welcome Back Text - সেন্টার বরাবর (লোগোর সাথে সেন্টার)
        welcome_container = QHBoxLayout()
        welcome_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        welcome_label = QLabel("Welcome Back!")
        welcome_label.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #333333;
        """)
        welcome_container.addWidget(welcome_label)
        top_container.addLayout(welcome_container)
        
        # Subtitle - সেন্টার বরাবর
        subtitle_container = QHBoxLayout()
        subtitle_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        subtitle_label = QLabel("Please login to your account")
        subtitle_label.setStyleSheet("""
            font-size: 13px;
            color: #666666;
        """)
        subtitle_container.addWidget(subtitle_label)
        top_container.addLayout(subtitle_container)
        
        main_layout.addLayout(top_container)
        
        # Add spacing between top and middle
        main_layout.addSpacing(5)
        
        # ===== MIDDLE SECTION - Form Fields =====
        form_container = QVBoxLayout()
        form_container.setSpacing(10)
        
        # Icon Row with TSMG
        icon_row = QHBoxLayout()
        icon_row.setSpacing(8)
        icon_row.setContentsMargins(0, 5, 0, 5)
        
        # Icon Logo (two.png)
        icon_logo = QLabel()
        icon_logo.setFixedSize(40, 40)
        icon_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_path = "mobile_assets/two.png"
        if os.path.exists(icon_path):
            pix = QPixmap(icon_path)
            if not pix.isNull():
                scaled_pix = pix.scaled(38, 38, Qt.AspectRatioMode.KeepAspectRatio, 
                                        Qt.TransformationMode.SmoothTransformation)
                icon_logo.setPixmap(scaled_pix)
            else:
                icon_logo.setText("⚔️")
                icon_logo.setStyleSheet("font-size: 28px; color: #667eea;")
        else:
            icon_logo.setText("⚔️")
            icon_logo.setStyleSheet("font-size: 28px; color: #667eea;")
        
        icon_row.addWidget(icon_logo)
        
        # TSMG Text
        tsmg_layout = QVBoxLayout()
        tsmg_layout.setSpacing(2)
        
        tsmg_text = QLabel("TSMG")
        tsmg_text.setStyleSheet("""
            font-size: 24px;
            font-weight: 800;
            color: #667eea;
            letter-spacing: 1px;
        """)
        tsmg_layout.addWidget(tsmg_text)
        
        tsmg_full = QLabel("Total Sum Multiple Great")
        tsmg_full.setStyleSheet("""
            font-size: 10px;
            color: #8899aa;
            font-style: italic;
        """)
        tsmg_layout.addWidget(tsmg_full)
        
        icon_row.addLayout(tsmg_layout)
        icon_row.addStretch()
        
        form_container.addLayout(icon_row)
        
        # Scrolling Banner
        banner = MobileScrollingBanner(self)
        form_container.addWidget(banner)
        
        # Username
        username_label = QLabel("Username")
        username_label.setStyleSheet("color: #333333; font-size: 12px; font-weight: 600; margin-left: 2px;")
        form_container.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.setStyleSheet("""
            QLineEdit {
                background-color: #f8f9fa;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #667eea;
                background-color: white;
            }
        """)
        form_container.addWidget(self.username_input)
        
        # Password
        password_label = QLabel("Password")
        password_label.setStyleSheet("color: #333333; font-size: 12px; font-weight: 600; margin-left: 2px; margin-top: 5px;")
        form_container.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #f8f9fa;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #667eea;
                background-color: white;
            }
        """)
        form_container.addWidget(self.password_input)
        
        # Remember me and Forgot password
        options_layout = QHBoxLayout()
        options_layout.setContentsMargins(0, 5, 0, 5)
        
        self.remember_check = QPushButton("✓ Remember me")
        self.remember_check.setCheckable(True)
        self.remember_check.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #666666;
                border: none;
                font-size: 12px;
                text-align: left;
            }
            QPushButton:hover {
                color: #667eea;
            }
        """)
        options_layout.addWidget(self.remember_check)
        
        options_layout.addStretch()
        
        forgot_btn = QPushButton("Forgot Password?")
        forgot_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #667eea;
                border: none;
                font-size: 12px;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        """)
        forgot_btn.clicked.connect(self.show_contact)
        options_layout.addWidget(forgot_btn)
        
        form_container.addLayout(options_layout)
        
        main_layout.addLayout(form_container)
        
        # ===== BOTTOM SECTION =====
        bottom_container = QVBoxLayout()
        bottom_container.setSpacing(10)
        
        # Login Button
        self.login_btn = QPushButton("SIGN IN")
        self.login_btn.setFixedHeight(48)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                          stop: 0 #667eea, stop: 1 #764ba2);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                          stop: 0 #764ba2, stop: 1 #667eea);
            }
        """)
        self.login_btn.clicked.connect(self.try_login)
        bottom_container.addWidget(self.login_btn)
        
        # Status Label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #f44336; font-size: 12px; min-height: 25px;")
        bottom_container.addWidget(self.status_label)
        
        # Copyright
        copyright_label = QLabel("© 2024 All Rights Reserved")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copyright_label.setStyleSheet("color: #999999; font-size: 10px; margin-top: 10px;")
        bottom_container.addWidget(copyright_label)
        
        main_layout.addLayout(bottom_container)
        
        self.setLayout(main_layout)
        
        # Enter key triggers login
        self.password_input.returnPressed.connect(self.try_login)
        self.username_input.returnPressed.connect(lambda: self.password_input.setFocus())
    
    def try_login(self):
        """Try login - always shows contact message"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username:
            self.status_label.setText("⚠ Please enter username")
            self.username_input.setFocus()
            return
        
        if not password:
            self.status_label.setText("⚠ Please enter password")
            self.password_input.setFocus()
            return
        
        # Show developer contact message
        self.show_contact()
        
        # Clear fields
        self.password_input.clear()
        self.username_input.clear()
        self.status_label.setText("✓ Demo version - Contact developer")
        self.status_label.setStyleSheet("color: #4caf50; font-size: 12px;")
        self.username_input.setFocus()
    
    def show_contact(self):
        """Show developer contact information"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Contact Developer")
        msg.setText(
            "📱 Mobile Demo Version\n\n"
            "This is a demo version for mobile.\n"
            "To get the full software, please contact:\n\n"
            "👨‍💻 Developer: মোঃ আবু বকর ছিদ্দিক (Sgt RTD)\n"
            "🆔 Service No: 1222976\n"
            "📞 Phone 1: 01646236310\n"
            "📞 Phone 2: 01919250491\n"
            "📧 Email: siddikjewell2@gmail.com\n\n"
            "🏢 Company: RootTOP Limited\n"
            "📍 House 263, Road 19, Mohakhali DOHS, Dhaka\n\n"
            "💻 Full software available on request."
        )
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QLabel {
                color: #333333;
                font-size: 13px;
                min-width: 280px;
                padding: 10px;
            }
        """)
        msg.exec()
    
    def keyPressEvent(self, event):
        """Handle key press events"""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.try_login()
        else:
            super().keyPressEvent(event)


def main():
    """Main function"""
    app = QApplication(sys.argv)
    
    # Set application attributes
    app.setApplicationName(APP_NAME)
    
    # Create and show mobile login window
    window = MobileLoginWindow()
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())