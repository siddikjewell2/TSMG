from __future__ import annotations

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap

from dashboard import DashboardWindow
from dialogs.trade_distribution_window import TradeDistributionWindow


class MainDashboardWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        
        self.user = user
        self.dev_timer = QTimer()
        self.dev_timer.setSingleShot(True)
        self.dev_timer.timeout.connect(self.hide_dev_info)
        
        self.setWindowTitle("Merit Allocation System")
        self.setMinimumSize(1200, 700)
        
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)
        
        # ===== Header with logos (শুধু এখানে) =====
        header = QHBoxLayout()
        
        # Left Logo
        self.left_logo = QLabel()
        self.left_logo.setFixedSize(60, 60)
        self.left_logo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.left_logo.mousePressEvent = lambda e: self.show_dev_info()
        
        if os.path.exists("assets/two.png"):
            pix = QPixmap("assets/two.png")
            if not pix.isNull():
                self.left_logo.setPixmap(pix.scaled(55, 55, Qt.AspectRatioMode.KeepAspectRatio))
        else:
            self.left_logo.setText("⚔️")
            self.left_logo.setStyleSheet("font-size: 30px; color: #ffd700;")
        header.addWidget(self.left_logo)
        
        # Title
        title = QLabel("ARTILLERY CENTRE AND SCHOOL TRAINING REGIMENT")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(title, stretch=1)
        
        # Right Logo
        self.right_logo = QLabel()
        self.right_logo.setFixedSize(60, 60)
        self.right_logo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.right_logo.mousePressEvent = lambda e: self.show_dev_info()
        
        if os.path.exists("assets/one.png"):
            pix = QPixmap("assets/one.png")
            if not pix.isNull():
                self.right_logo.setPixmap(pix.scaled(55, 55, Qt.AspectRatioMode.KeepAspectRatio))
        else:
            self.right_logo.setText("🎯")
            self.right_logo.setStyleSheet("font-size: 30px; color: #ffd700;")
        header.addWidget(self.right_logo)
        
        main_layout.addLayout(header)
        
        # ===== Developer Info (Hidden by default) =====
        self.dev_frame = QFrame()
        self.dev_frame.setVisible(False)
        self.dev_frame.setStyleSheet("""
            QFrame {
                background-color: #2a3f5e;
                border: 2px solid #4a6fa5;
                border-radius: 8px;
                padding: 8px;
                margin: 5px 0;
            }
        """)
        dev_layout = QHBoxLayout(self.dev_frame)
        
        dev_icon = QLabel("👨‍💻")
        dev_icon.setStyleSheet("font-size: 24px; color: #ffd700;")
        dev_layout.addWidget(dev_icon)
        
        dev_text = QLabel(
            "No: 1222976, Sgt(RTD), Md Abu Bokar Siddique\n"
            "📞 01646236310, 01919250491 | 📧 siddikjewell2@gmail.com"
        )
        dev_text.setStyleSheet("color: #ffd700; font-size: 12px; font-weight: 600;")
        dev_layout.addWidget(dev_text, stretch=1)
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c82333; }
        """)
        close_btn.clicked.connect(self.hide_dev_info)
        dev_layout.addWidget(close_btn)
        
        main_layout.addWidget(self.dev_frame)
        
        # ===== User Info + Logout =====
        user_bar = QHBoxLayout()
        user_bar.addWidget(QLabel(f"👤 {self.user.username} · {self.user.role}"))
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
        
        tab_style = """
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
            QPushButton:hover { background-color: #3a3a4c; }
            QPushButton#active {
                background-color: #4361ee;
                border: none;
            }
        """
        self.btn_unit.setStyleSheet(tab_style)
        self.btn_trade.setStyleSheet(tab_style)
        
        tab_row.addWidget(self.btn_unit)
        tab_row.addWidget(self.btn_trade)
        tab_row.addStretch()
        
        main_layout.addLayout(tab_row)
        
        # ===== Content Area (শুধু কন্টেন্ট, কোন লোগো নেই) =====
        self.stack = QStackedWidget()
        self.page_unit = DashboardWindow(self.user)
        self.page_trade = TradeDistributionWindow()
        self.stack.addWidget(self.page_unit)
        self.stack.addWidget(self.page_trade)
        main_layout.addWidget(self.stack, stretch=1)
        
        self.btn_unit.clicked.connect(lambda: self.switch_tab(0))
        self.btn_trade.clicked.connect(lambda: self.switch_tab(1))
        self.switch_tab(0)
    
    def show_dev_info(self):
        self.dev_frame.setVisible(True)
        self.dev_timer.start(5000)
    
    def hide_dev_info(self):
        self.dev_frame.setVisible(False)
    
    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        self.btn_unit.setObjectName("active" if index == 0 else "")
        self.btn_trade.setObjectName("active" if index == 1 else "")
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