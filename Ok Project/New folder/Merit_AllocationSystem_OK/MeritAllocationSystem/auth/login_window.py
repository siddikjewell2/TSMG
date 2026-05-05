from __future__ import annotations

import sys
import os
import random
import logging
import traceback
from typing import Optional
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRect
from PyQt6.QtGui import QPixmap, QColor, QFont, QFontDatabase, QPainter, QLinearGradient, QTextCursor, QIcon
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFrame, QTextEdit, QDialog, QApplication
)

import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnimatedLineEdit(QLineEdit):
    def __init__(self, placeholder="", icon_path=None, password=False):
        super().__init__()
        
        self.setPlaceholderText(placeholder)
        
        if password:
            self.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                padding: 14px 20px 14px 45px;
                font-size: 14px;
                color: #333333;
                font-family: 'Segoe UI', 'Siyam Rupali', 'SolaimanLipi', Arial, sans-serif;
            }
            QLineEdit:focus {
                border: 2px solid #667eea;
                background-color: #f8f9ff;
            }
        """)


class ModernButton(QPushButton):
    def __init__(self, text, primary=True):
        super().__init__(text)
        
        if primary:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                              stop: 0 #667eea, stop: 1 #764ba2);
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 15px 30px;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                              stop: 0 #764ba2, stop: 1 #667eea);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #667eea;
                    border: 2px solid #667eea;
                    border-radius: 10px;
                    padding: 13px 28px;
                    font-size: 14px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: rgba(102, 126, 234, 0.1);
                }
            """)


def get_bangla_font() -> str:
    """Get the best available font - always return English font"""
    fonts = QFontDatabase.families()
    english_fonts = ["Segoe UI", "Arial", "Helvetica", "Tahoma", "Verdana"]
    for font in english_fonts:
        if font in fonts:
            return font
    return fonts[0] if fonts else "Arial"


class TextFileViewerDialog(QDialog):
    """Dialog for viewing full text file with scroll and copy support"""
    def __init__(self, file_path, parent=None):
        super().__init__(parent)
        
        self.file_path = file_path
        self.setWindowTitle("TSMG Full Details")
        self.setMinimumSize(600, 500)
        self.setModal(True)
        
        # Apply styles
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QTextEdit {
                background-color: #f8f9fa;
                color: #333333;
                font-size: 13px;
                font-family: 'Siyam Rupali', 'SolaimanLipi', 'Segoe UI', Arial, sans-serif;
                border: 1px solid #e0e0e0;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton {
                background-color: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #764ba2;
            }
            QPushButton#copyBtn {
                background-color: #28a745;
            }
            QPushButton#copyBtn:hover {
                background-color: #218838;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Text edit widget (scrollable)
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        
        # Load text from file
        self.load_text()
        
        layout.addWidget(self.text_edit)
        
        # Button layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # Copy button
        copy_btn = QPushButton("📋 Copy All")
        copy_btn.setObjectName("copyBtn")
        copy_btn.clicked.connect(self.copy_text)
        button_layout.addWidget(copy_btn)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def load_text(self):
        """Load text from file"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.text_edit.setText(content)
            except Exception as e:
                logger.error(f"Error reading file: {e}")
                self.text_edit.setText(f"Error loading file: {e}")
        else:
            self.text_edit.setText("TSMG - Total Sum Multiple Grade\n\nFile not found: " + self.file_path)
    
    def copy_text(self):
        """Copy all text to clipboard"""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.text_edit.toPlainText())
        
        # Show temporary feedback
        msg = QMessageBox(self)
        msg.setWindowTitle("Copied")
        msg.setText("Text copied to clipboard!")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QLabel {
                color: #28a745;
                font-size: 14px;
            }
        """)
        msg.exec()


class VerticalScrollingBanner(QLabel):
    """Vertical scrolling banner for TSMG details - scrolls from bottom to top"""
    def __init__(self, text_file_path, parent=None):
        super().__init__(parent)
        
        self.text_file_path = text_file_path
        self.full_text = ""
        self.scroll_position = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_scroll)
        
        # Load text file
        self.load_text_file()
        
        # Set up banner style - only English font
        self.setStyleSheet(f"""
            background-color: rgba(0, 0, 0, 0.2);
            color: white;
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 14px;
            font-weight: 500;
            padding: 15px;
            border-radius: 10px;
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.setWordWrap(True)
        
        # Make it clickable
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mousePressEvent = self.open_full_file
        
        # Start scrolling
        self.start_scrolling()
    
    def load_text_file(self):
        """Load text from file - filter out Bangla text"""
        default_text = "TSMG - Total Sum Multiple Grade - Credit-Based Result Calculation System"
        
        if os.path.exists(self.text_file_path):
            try:
                with open(self.text_file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # Filter Bangla text
                self.full_text = self.filter_bangla(content)
                if not self.full_text.strip():
                    self.full_text = default_text
            except Exception as e:
                logger.error(f"Error reading text file: {e}")
                self.full_text = default_text
        else:
            self.full_text = default_text
        
        self.setText(self.full_text)
    
    def filter_bangla(self, text):
        """Filter out Bangla text, keep only English"""
        import re
        lines = text.split('\n')
        english_lines = []
        for line in lines:
            # Check if line contains Bangla characters
            if not re.search('[\u0980-\u09FF]', line):
                english_lines.append(line)
        return '\n'.join(english_lines)
    
    def start_scrolling(self):
        """Start the scrolling timer"""
        self.scroll_position = self.height()
        self.timer.start(50)
    
    def update_scroll(self):
        """Update scroll position (bottom to top)"""
        if not self.full_text:
            return
        
        self.scroll_position -= 2
        
        if self.scroll_position < -self.get_text_height():
            self.scroll_position = self.height()
        
        self.update()
    
    def get_text_height(self):
        """Get the height of the text"""
        font_metrics = self.fontMetrics()
        return font_metrics.boundingRect(QRect(0, 0, self.width() - 20, 0), 
                                        Qt.TextFlag.TextWordWrap, self.full_text).height()
    
    def paintEvent(self, event):
        """Custom paint event to draw text at scroll position"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Set font and color
        painter.setFont(self.font())
        painter.setPen(Qt.GlobalColor.white)
        
        # Draw text at scroll position
        rect = QRect(10, self.scroll_position, self.width() - 20, self.get_text_height())
        painter.drawText(rect, Qt.TextFlag.TextWordWrap, self.full_text)
    
    def resizeEvent(self, event):
        """Handle resize event"""
        super().resizeEvent(event)
        self.scroll_position = self.height()
    
    def open_full_file(self, event):
        """Open full text file in scrollable dialog when clicked"""
        dialog = TextFileViewerDialog(self.text_file_path, self.window())
        dialog.exec()


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.dashboard: Optional[QWidget] = None
        self.login_attempts = 0
        self.max_attempts = 5
        
        self.setWindowTitle(f"{getattr(config, 'APP_NAME', 'Merit Allocation System')}")
        self.setFixedSize(1100, 700)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self._setup_ui()
        
        logger.info("Login window initialized")
    
    def get_asset_path(self, filename):
        """Get correct path for asset files - PyInstaller friendly"""
        possible_paths = []
        
        # Current working directory
        possible_paths.append(Path.cwd() / 'assets' / filename)
        
        # Script directory
        possible_paths.append(Path(__file__).parent.parent / 'assets' / filename)
        
        # Executable directory (for PyInstaller)
        if getattr(sys, 'frozen', False):
            # PyInstaller temp folder
            if hasattr(sys, '_MEIPASS'):
                possible_paths.append(Path(sys._MEIPASS) / 'assets' / filename)
            # Executable directory
            possible_paths.append(Path(sys.executable).parent / 'assets' / filename)
        
        # Check all paths
        for path in possible_paths:
            if path and path.exists():
                logger.info(f"Found asset: {path}")
                return str(path)
        
        logger.warning(f"Asset not found: {filename}")
        return None

    def load_logo(self, image_name, size=None):
        """Load logo image"""
        path = self.get_asset_path(image_name)
        if path:
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                if size:
                    pixmap = pixmap.scaled(size[0], size[1], 
                                          Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
                return pixmap
        return None
    
    def _setup_ui(self):
        main_widget = QWidget(self)
        main_widget.setGeometry(50, 50, 1000, 600)
        main_widget.setStyleSheet("background-color: white; border-radius: 20px;")
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 10)
        main_widget.setGraphicsEffect(shadow)
        
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ===== Left Panel =====
        left_panel = QFrame()
        left_panel.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                          stop: 0 #667eea, stop: 1 #764ba2);
                border-top-left-radius: 20px;
                border-bottom-left-radius: 20px;
            }
        """)
        left_panel.setFixedWidth(450)
        
        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setSpacing(20)
        
        # Top stretch to push content to center
        left_layout.addStretch(2)
        
        # Welcome text
        welcome_label = QLabel("Welcome Back!")
        welcome_label.setStyleSheet("color: white; font-size: 30px; font-weight: bold; font-family: 'Segoe UI', Arial, sans-serif;")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(welcome_label)
        
        subtitle_label = QLabel("Please login to your account")
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.8); font-size: 15px; font-family: 'Segoe UI', Arial, sans-serif;")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(subtitle_label)
        
        left_layout.addSpacing(10)
        
        # ===== Main Logo (three.png) =====
        logo_container = QFrame()
        logo_container.setFixedSize(200, 150)
        logo_container.setStyleSheet("background: transparent; border: none;")
        
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Load logo using new function
        pixmap = self.load_logo('three.png', size=(120, 120))
        if pixmap:
            logo_label.setPixmap(pixmap)
            logo_label.setFixedSize(120, 120)
        else:
            # Fallback to text
            logo_label.setText("🏢")
            logo_label.setStyleSheet("font-size: 80px; color: white;")
            logo_label.setFixedSize(120, 120)
        
        logo_layout.addWidget(logo_label)
        left_layout.addWidget(logo_container, alignment=Qt.AlignmentFlag.AlignCenter)
        
        left_layout.addSpacing(30)
        
        # ===== Vertical Scrolling Banner =====
        tsmg_details_path = self.get_asset_path('TSMG_full_details.txt')
        if tsmg_details_path is None:
            tsmg_details_path = "assets/TSMG_full_details.txt"
        
        self.scrolling_banner = VerticalScrollingBanner(tsmg_details_path, self)
        self.scrolling_banner.setFixedWidth(400)
        self.scrolling_banner.setMinimumHeight(150)
        self.scrolling_banner.setMaximumHeight(180)
        left_layout.addWidget(self.scrolling_banner, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Bottom stretch to push content to center
        left_layout.addStretch(2)
        
        main_layout.addWidget(left_panel)
        
        # ===== Right Panel =====
        right_panel = QFrame()
        right_panel.setStyleSheet("background-color: white; border-top-right-radius: 20px; border-bottom-right-radius: 20px;")
        
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(50, 30, 50, 30)
        right_layout.setSpacing(12)
        
        # ===== Top Bar =====
        top_bar = QFrame()
        top_bar.setFixedHeight(80)
        top_bar.setStyleSheet("background-color: transparent; border: none;")
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(0, 0, 0, 0)
        top_bar_layout.setSpacing(10)
        
        # Icon Logo Container
        icon_container = QFrame()
        icon_container.setFixedSize(60, 60)
        icon_container.setStyleSheet("background-color: transparent; border: none;")
        icon_layout = QHBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon Logo (two.png)
        icon_logo = QLabel()
        icon_logo.setFixedSize(50, 50)
        icon_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Load icon using new function
        pixmap = self.load_logo('two.png', size=(45, 45))
        if pixmap:
            icon_logo.setPixmap(pixmap)
        else:
            icon_logo.setText("⚔️")
            icon_logo.setStyleSheet("font-size: 30px; color: #667eea;")
        
        icon_layout.addWidget(icon_logo)
        top_bar_layout.addWidget(icon_container)
        
        # TSMG Text
        tsmg_container = QVBoxLayout()
        tsmg_container.setSpacing(0)
        tsmg_container.setContentsMargins(0, 5, 0, 0)
        
        tsmg_text = QLabel("TSMG")
        tsmg_text.setStyleSheet("""
            font-size: 28px;
            font-weight: 800;
            color: #667eea;
            background: transparent;
            font-family: 'Segoe UI', Arial, sans-serif;
        """)
        tsmg_text.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        tsmg_container.addWidget(tsmg_text)
        
        tsmg_full = QLabel("Total Sum Multiple Great")
        tsmg_full.setStyleSheet("""
            font-size: 11px;
            color: #a0a8c0;
            background: transparent;
            font-style: italic;
            font-family: 'Segoe UI', Arial, sans-serif;
        """)
        tsmg_full.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        tsmg_container.addWidget(tsmg_full)
        
        top_bar_layout.addLayout(tsmg_container)
        top_bar_layout.addStretch()
        
        # Close Button
        close_container = QFrame()
        close_container.setFixedSize(45, 45)
        close_container.setStyleSheet("background-color: transparent; border: none;")
        close_layout = QHBoxLayout(close_container)
        close_layout.setContentsMargins(0, 0, 0, 0)
        close_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(35, 35)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0f0f0;
                color: #666666;
                border: none;
                border-radius: 17px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc3545;
                color: white;
            }
        """)
        close_btn.clicked.connect(self.close)
        
        close_layout.addWidget(close_btn)
        top_bar_layout.addWidget(close_container)
        
        right_layout.addWidget(top_bar)
        right_layout.addSpacing(20)
        
        # ===== Form =====
        form_title = QLabel("Sign In")
        form_title.setStyleSheet("font-size: 22px; font-weight: bold; color: #333333; font-family: 'Segoe UI', Arial, sans-serif;")
        right_layout.addWidget(form_title)
        
        self.username_input = AnimatedLineEdit("Username")
        right_layout.addWidget(self.username_input)
        
        self.password_input = AnimatedLineEdit("Password", password=True)
        right_layout.addWidget(self.password_input)
        
        # Options
        options_layout = QHBoxLayout()
        self.remember_check = QPushButton("✓ Remember me")
        self.remember_check.setCheckable(True)
        self.remember_check.setStyleSheet("background: transparent; color: #666666; border: none; font-family: 'Segoe UI', Arial, sans-serif;")
        options_layout.addWidget(self.remember_check)
        options_layout.addStretch()
        
        forgot_btn = QPushButton("Forgot Password?")
        forgot_btn.setStyleSheet("background: transparent; color: #667eea; border: none; font-family: 'Segoe UI', Arial, sans-serif;")
        forgot_btn.clicked.connect(self._show_forgot_password)
        options_layout.addWidget(forgot_btn)
        right_layout.addLayout(options_layout)
        
        # Login Button
        self.login_btn = ModernButton("SIGN IN", primary=True)
        self.login_btn.clicked.connect(self._login)
        right_layout.addWidget(self.login_btn)
        
        # Status Label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #f44336; font-size: 13px; min-height: 30px; font-family: 'Segoe UI', Arial, sans-serif;")
        right_layout.addWidget(self.status_label)
        
        # Info Frame
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 10px;
                margin-top: 15px;
            }
        """)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(3)
        
        bangla_font = get_bangla_font()
        
        admin_label = QLabel("👨‍💼 Administrator / প্রশাসক")
        admin_label.setStyleSheet(f"color: #2c3e50; font-size: 12px; font-weight: bold; font-family: '{bangla_font}', 'Segoe UI', Arial, sans-serif;")
        info_layout.addWidget(admin_label)
        
        dev_label = QLabel("মোঃ আবু বকর ছিদ্দিক (Sgt RTD)")
        dev_label.setStyleSheet(f"color: #34495e; font-size: 11px; font-family: '{bangla_font}', 'Segoe UI', Arial, sans-serif;")
        info_layout.addWidget(dev_label)
        
        contact_label = QLabel("📞 01646236310  |  01919250491")
        contact_label.setStyleSheet(f"color: #7f8c8d; font-size: 10px; font-family: '{bangla_font}', 'Segoe UI', Arial, sans-serif;")
        info_layout.addWidget(contact_label)
        
        email_label = QLabel("📧 siddikjewell2@gmail.com")
        email_label.setStyleSheet(f"color: #7f8c8d; font-size: 10px; font-family: '{bangla_font}', 'Segoe UI', Arial, sans-serif;")
        info_layout.addWidget(email_label)
        
        right_layout.addWidget(info_frame)
        right_layout.addStretch()
        
        # Copyright
        copyright_label = QLabel("© 2024 All Rights Reserved")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copyright_label.setStyleSheet("color: #999999; font-size: 10px; font-family: 'Segoe UI', Arial, sans-serif;")
        right_layout.addWidget(copyright_label)
        
        main_layout.addWidget(right_panel)
    
    def _login(self):
        """Login function"""
        if self.login_attempts >= self.max_attempts:
            QMessageBox.critical(self, "Account Locked", "Too many failed attempts. Please try again after 15 minutes.")
            return
        
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username:
            self._show_error("Please enter username")
            return
        
        if not password:
            self._show_error("Please enter password")
            return
        
        try:
            logger.info(f"Login attempt for user: {username}")
            
            from auth.users import authenticate_user
            user = authenticate_user(username, password)
            
            if not user:
                self.login_attempts += 1
                remaining = self.max_attempts - self.login_attempts
                self._show_error(f"Invalid credentials. {remaining} attempts remaining.")
                self.password_input.clear()
                self.password_input.setFocus()
                logger.warning(f"Failed login attempt for user: {username}")
                return
            
            logger.info(f"Successful login for user: {username}")
            self._open_dashboard(user)
            
        except ImportError as e:
            logger.error(f"Import error: {e}")
            QMessageBox.critical(
                self, 
                "Import Error", 
                f"Missing module: {e}\n\nPlease install required packages."
            )
        except Exception as e:
            logger.error(f"Login error: {traceback.format_exc()}")
            QMessageBox.critical(
                self, 
                "Error", 
                f"An unexpected error occurred.\n\nError details: {str(e)}"
            )
    
    def _open_dashboard(self, user):
        """Open dashboard"""
        try:
            from main_dashboard import MainDashboardWindow
            self.dashboard = MainDashboardWindow(user)
            self.dashboard.show()
            self.close()
        except Exception as e:
            logger.error(f"Dashboard open error: {e}")
            QMessageBox.critical(self, "Error", f"Could not open dashboard: {e}")
    
    def _show_error(self, message):
        """Show error message"""
        self.status_label.setText(f"⚠ {message}")
        QTimer.singleShot(3000, lambda: self.status_label.clear())
    
    def _show_forgot_password(self):
        """Show forgot password info"""
        QMessageBox.information(
            self,
            "Forgot Password",
            "Contact System Administrator:\n📧 admin@artillery.mil\n📞 09612-345678"
        )
    
    def mousePressEvent(self, event):
        self.drag_position = event.globalPosition().toPoint()
    
    def mouseMoveEvent(self, event):
        if hasattr(self, 'drag_position'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_position)
            self.drag_position = event.globalPosition().toPoint()
    
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._login()
        elif event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


# Export the class
__all__ = ['LoginWindow']