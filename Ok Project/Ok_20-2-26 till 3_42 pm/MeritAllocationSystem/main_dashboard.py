from __future__ import annotations

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QPainter, QPainterPath

from dashboard import DashboardWindow
from dialogs.trade_distribution_window import TradeDistributionWindow
from asset_loader import get_asset_path, asset_exists  # ✅ asset_loader যোগ করা হয়েছে


class MainDashboardWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        
        self.user = user
        self.dev_timer = QTimer()
        self.dev_timer.setSingleShot(True)
        self.dev_timer.timeout.connect(self.hide_dev_info)
        
        self.setWindowTitle("Merit Allocation System")
        self.setMinimumSize(1200, 700)
        
        # ফোর্সড ডার্ক থিম (Windows theme সাদা হলেও)
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1a1e2c;
                color: #ffffff;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            
            QFrame {
                background-color: #1e1e2e;
                border: none;
            }
            
            QLabel {
                color: #ffffff;
                background-color: transparent;
            }
            
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: 600;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
            QPushButton#active {
                background-color: #4361ee;
                border: none;
            }
            
            QFrame#devInfoCard {
                background-color: #2a3f5e;
                border: 1px solid #4a6fa5;
                border-radius: 8px;
                padding: 10px;
                margin: 5px 0;
            }
        """)
        
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)
        
        # ===== Header with logos =====
        header = QHBoxLayout()
        
        # Left Logo (one.png)
        self.left_logo = QLabel()
        self.left_logo.setFixedSize(50, 50)
        self.left_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.left_logo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.left_logo.mousePressEvent = lambda e: self.show_dev_info()
        
        left_logo_path = get_asset_path("assets/one.png")
        if asset_exists("assets/one.png"):
            pix = QPixmap(left_logo_path)
            if not pix.isNull():
                scaled = pix.scaled(45, 45, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.left_logo.setPixmap(scaled)
            else:
                self.left_logo.setStyleSheet("background-color: #2a2a3c; border-radius: 22px;")
        else:
            self.left_logo.setStyleSheet("background-color: #2a2a3c; border-radius: 22px;")
        header.addWidget(self.left_logo)
        
        # Title
        title = QLabel("ARTILLERY CENTRE AND SCHOOL TRAINING REGIMENT")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: white; background: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(title, stretch=1)
        
        # Right Logo (two.png)
        self.right_logo = QLabel()
        self.right_logo.setFixedSize(50, 50)
        self.right_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_logo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.right_logo.mousePressEvent = lambda e: self.show_dev_info()
        
        right_logo_path = get_asset_path("assets/two.png")
        if asset_exists("assets/two.png"):
            pix = QPixmap(right_logo_path)
            if not pix.isNull():
                scaled = pix.scaled(45, 45, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.right_logo.setPixmap(scaled)
            else:
                self.right_logo.setStyleSheet("background-color: #2a2a3c; border-radius: 22px;")
        else:
            self.right_logo.setStyleSheet("background-color: #2a2a3c; border-radius: 22px;")
        header.addWidget(self.right_logo)
        
        main_layout.addLayout(header)
        
        # ===== Developer Info Card (Hidden by default) =====
        self.dev_frame = QFrame()
        self.dev_frame.setObjectName("devInfoCard")
        self.dev_frame.setVisible(False)
        self.dev_frame.setFixedHeight(140)  # কোম্পানির তথ্য বড় হওয়ায় হাইট বাড়ানো হয়েছে
        
        # Main horizontal layout for 50-50 split
        dev_main_layout = QHBoxLayout(self.dev_frame)
        dev_main_layout.setSpacing(20)
        dev_main_layout.setContentsMargins(15, 5, 15, 5)
        
        # ===== LEFT SIDE - Developer Info (50%) =====
        dev_left_widget = QWidget()
        dev_left_widget.setFixedHeight(120)
        dev_left_widget.setStyleSheet("background-color: transparent;")
        dev_left_layout = QHBoxLayout(dev_left_widget)
        dev_left_layout.setContentsMargins(0, 0, 0, 0)
        dev_left_layout.setSpacing(15)
        
        # Developer Photo - 90x90
        self.dev_photo = QLabel()
        self.dev_photo.setFixedSize(90, 90)
        self.dev_photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dev_photo.setStyleSheet("border-radius: 10px; background-color: #1e2a3a;")
        
        dev_photo_path = get_asset_path("assets/Developer Photo.png")
        if asset_exists("assets/Developer Photo.png"):
            pix = QPixmap(dev_photo_path)
            if not pix.isNull():
                scaled = pix.scaled(85, 85, Qt.AspectRatioMode.KeepAspectRatioByExpanding, 
                                     Qt.TransformationMode.SmoothTransformation)
                
                rounded_pix = QPixmap(85, 85)
                rounded_pix.fill(Qt.GlobalColor.transparent)
                painter = QPainter(rounded_pix)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                path = QPainterPath()
                path.addRoundedRect(0, 0, 85, 85, 10, 10)
                painter.setClipPath(path)
                painter.drawPixmap(0, 0, scaled)
                painter.end()
                
                final_pix = rounded_pix.scaled(90, 90, Qt.AspectRatioMode.KeepAspectRatio, 
                                                Qt.TransformationMode.SmoothTransformation)
                self.dev_photo.setPixmap(final_pix)
        dev_left_layout.addWidget(self.dev_photo)
        
        # Developer Text
        dev_text = QLabel(
            "No: 1222976\n"
            "Sgt(RTD), Md Abu Bokar Siddique\n"
            "📞 01646236310, 01919250491\n"
            "📧 siddikjewell2@gmail.com"
        )
        dev_text.setFixedHeight(90)
        dev_text.setStyleSheet("color: #ffd700; font-size: 11px; font-weight: 600; padding: 5px; background: transparent;")
        dev_text.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        dev_text.setWordWrap(True)
        dev_left_layout.addWidget(dev_text, stretch=1)
        
        dev_main_layout.addWidget(dev_left_widget, stretch=1)
        
        # ===== RIGHT SIDE - Company Info (50%) =====
        dev_right_widget = QWidget()
        dev_right_widget.setFixedHeight(120)
        dev_right_widget.setStyleSheet("background-color: transparent;")
        dev_right_layout = QHBoxLayout(dev_right_widget)
        dev_right_layout.setContentsMargins(0, 0, 0, 0)
        dev_right_layout.setSpacing(15)
        
        # Company Text
        company_text = QLabel(
            "RootTOP Limited\n"
            "House-263(1st Floor),Road-19\n"
            "Mohakhali DOHS,Dhaka Cantonment\n"
            "Dhaka-1206,Bangladesh\n"
            "📧 roottoplimited@gmail.com\n"
            "📞+8801746644478\n"
            "www.roottopltd.com"
        )
        company_text.setFixedHeight(110)
        company_text.setStyleSheet("color: #4a8fe5; font-size: 11px; font-weight: 600; padding: 5px; background: transparent;")
        company_text.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        company_text.setWordWrap(True)
        dev_right_layout.addWidget(company_text, stretch=1)
        
        # Company Logo - 90x90 (Center alignment)
        self.company_logo = QLabel()
        self.company_logo.setFixedSize(90, 90)
        self.company_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.company_logo.setStyleSheet("""
            border-radius: 10px; 
            background-color: #1e2a3a;
            margin: 0px;
            padding: 0px;
        """)
        
        company_logo_path = get_asset_path("assets/RootTOP.png")
        if asset_exists("assets/RootTOP.png"):
            pix = QPixmap(company_logo_path)
            if not pix.isNull():
                scaled = pix.scaled(85, 85, Qt.AspectRatioMode.KeepAspectRatio, 
                                     Qt.TransformationMode.SmoothTransformation)
                
                rounded_pix = QPixmap(85, 85)
                rounded_pix.fill(Qt.GlobalColor.transparent)
                painter = QPainter(rounded_pix)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                path = QPainterPath()
                path.addRoundedRect(0, 0, 85, 85, 10, 10)
                painter.setClipPath(path)
                painter.drawPixmap(0, 0, scaled)
                painter.end()
                
                final_pix = rounded_pix.scaled(90, 90, Qt.AspectRatioMode.KeepAspectRatio, 
                                                Qt.TransformationMode.SmoothTransformation)
                self.company_logo.setPixmap(final_pix)
        dev_right_layout.addWidget(self.company_logo)
        
        dev_main_layout.addWidget(dev_right_widget, stretch=1)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(22, 22)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 11px;
                font-size: 11px;
                font-weight: bold;
                margin: 0px;
                padding: 0px;
            }
            QPushButton:hover { background-color: #c82333; }
        """)
        close_btn.clicked.connect(self.hide_dev_info)
        dev_main_layout.addWidget(close_btn)
        
        main_layout.addWidget(self.dev_frame)
        
        # ===== User Info + Logout =====
        user_bar = QHBoxLayout()
        user_info = QLabel(f"👤 {self.user.username} · {self.user.role}")
        user_info.setStyleSheet("color: #a0a8c0; font-size: 12px; background: transparent;")
        user_bar.addWidget(user_info)
        
        user_bar.addStretch()
        
        self.btn_logout = QPushButton("🚪 Logout")
        self.btn_logout.setFixedSize(80, 28)
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #c82333; }
        """)
        self.btn_logout.clicked.connect(self.logout)
        user_bar.addWidget(self.btn_logout)
        
        main_layout.addLayout(user_bar)
        
        # ===== Tab Buttons =====
        tab_row = QHBoxLayout()
        
        self.btn_unit = QPushButton("📊 UNIT DISTRIBUTION")
        self.btn_trade = QPushButton("🔄 TRADE DISTRIBUTION")
        
        tab_row.addWidget(self.btn_unit)
        tab_row.addWidget(self.btn_trade)
        tab_row.addStretch()
        
        main_layout.addLayout(tab_row)
        
        # ===== Content Area =====
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("QStackedWidget { background-color: #1e1e2e; border: none; }")
        
        self.page_unit = DashboardWindow(self.user)
        self.page_trade = TradeDistributionWindow()
        self.stack.addWidget(self.page_unit)
        self.stack.addWidget(self.page_trade)
        main_layout.addWidget(self.stack, stretch=1)
        
        self.btn_unit.clicked.connect(lambda: self.switch_tab(0))
        self.btn_trade.clicked.connect(lambda: self.switch_tab(1))
        self.switch_tab(0)
    
    def show_dev_info(self):
        """Show developer information"""
        self.dev_frame.setVisible(True)
        self.dev_timer.start(5000)
    
    def hide_dev_info(self):
        """Hide developer information"""
        self.dev_frame.setVisible(False)
    
    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        if index == 0:
            self.btn_unit.setObjectName("active")
            self.btn_trade.setObjectName("")
        else:
            self.btn_unit.setObjectName("")
            self.btn_trade.setObjectName("active")
        
        self.btn_unit.style().unpolish(self.btn_unit)
        self.btn_unit.style().polish(self.btn_unit)
        self.btn_trade.style().unpolish(self.btn_trade)
        self.btn_trade.style().polish(self.btn_trade)
    
    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            from auth.login_window import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()