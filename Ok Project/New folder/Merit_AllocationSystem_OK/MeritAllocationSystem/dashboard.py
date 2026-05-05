from __future__ import annotations

from typing import Dict, Optional, List
from datetime import datetime
import os
import traceback

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem,
    QComboBox, QDialog, QFrame, QHeaderView
)

import config
from data_loader import load_excel, MeritDataset
from exporter import export_allocation_to_excel
from allocator import allocate_students_unit_rank_fixedunit, AllocationResult
from dialogs.export_options_dialog import ExportOptionsDialog
from dialogs.renewal_dialog import RenewalDialog
from dialogs.admin_panel import AdminPanelDialog
from quota_loader import load_quota_excel


class DashboardWindow(QWidget):
    def __init__(self, user):
        """user প্যারামিটার হিসেবে ডিকশনারি বা অবজেক্ট নিতে পারে"""
        super().__init__()
        
        # user ডিকশনারি থেকে তথ্য নিন
        if isinstance(user, dict):
            self.user_data = user
            self.username = user.get('username', 'User')
            self.role = user.get('role', 'user')
            self.user_id = user.get('id', 0)
        else:
            # যদি অবজেক্ট হয়
            self.user_data = {}
            self.username = getattr(user, 'username', 'User')
            self.role = getattr(user, 'role', 'user')
            self.user_id = getattr(user, 'id', 0)
            self.user_data = {
                'username': self.username,
                'role': self.role,
                'id': self.user_id
            }
        
        self.dataset: Optional[MeritDataset] = None
        self.allocation: Optional[AllocationResult] = None
        
        self.unit_rank_counts: Dict[str, Dict[str, int]] = {}
        self.unit_totals: Dict[str, int] = {}
        self.quota_units: List[str] = []
        self.quota_ranks: List[str] = []
        
        self.setWindowTitle("Unit Distribution")
        self.setMinimumSize(900, 500)
        
        # আপনার পছন্দের থিম থেকে UI সেটআপ
        self.setup_ui()
    
    def setup_ui(self):
        """আপনার দেওয়া থিম অনুযায়ী UI"""
        root = QVBoxLayout()
        root.setSpacing(3)
        root.setContentsMargins(5, 5, 5, 5)
        
        # ===== Control Bar =====
        control_frame = QFrame()
        control_frame.setObjectName("controlFrame")
        control_frame.setStyleSheet("""
            QFrame#controlFrame {
                background-color: #252535;
                border-radius: 4px;
                padding: 4px;
                margin: 2px 0;
            }
        """)
        control_layout = QHBoxLayout(control_frame)
        control_layout.setSpacing(4)
        control_layout.setContentsMargins(4, 2, 4, 2)
        
        self.btn_load = QPushButton("📂 Student")
        self.btn_load.setObjectName("primary")
        self.btn_load.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
            QPushButton#primary {
                background-color: #4361ee;
                border: none;
            }
        """)
        self.btn_load.clicked.connect(self._load_excel)
        control_layout.addWidget(self.btn_load)
        
        self.btn_load_quota = QPushButton("📋 Unit Quota")
        self.btn_load_quota.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
        """)
        self.btn_load_quota.clicked.connect(self._load_quota_excel)
        self.btn_load_quota.setEnabled(False)
        control_layout.addWidget(self.btn_load_quota)
        
        self.btn_run = QPushButton("⚙️ Run")
        self.btn_run.setObjectName("primary")
        self.btn_run.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
            QPushButton#primary {
                background-color: #4361ee;
                border: none;
            }
        """)
        self.btn_run.clicked.connect(self._run_allocation)
        self.btn_run.setEnabled(False)
        control_layout.addWidget(self.btn_run)
        
        self.btn_export = QPushButton("💾 Export")
        self.btn_export.setObjectName("primary")
        self.btn_export.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
            QPushButton#primary {
                background-color: #4361ee;
                border: none;
            }
        """)
        self.btn_export.clicked.connect(self._export_excel)
        self.btn_export.setEnabled(False)
        control_layout.addWidget(self.btn_export)
        
        self.btn_renew = QPushButton("🔄 License")
        self.btn_renew.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
        """)
        self.btn_renew.clicked.connect(self._open_renewal)
        control_layout.addWidget(self.btn_renew)
        
        self.btn_admin = QPushButton("🔧 Admin")
        self.btn_admin.setStyleSheet("""
            QPushButton {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: 600;
                min-width: 70px;
                max-width: 100px;
            }
            QPushButton:hover {
                background-color: #3a3a4c;
            }
        """)
        self.btn_admin.clicked.connect(self._open_admin_panel)
        self.btn_admin.setEnabled(self.role == "admin")  # self.role ব্যবহার করুন
        control_layout.addWidget(self.btn_admin)
        
        self.status_label = QLabel("⚡ Ready")
        self.status_label.setStyleSheet("color: #a0a8c0; padding: 2px 5px; font-size: 11px;")
        control_layout.addWidget(self.status_label)
        
        root.addWidget(control_frame)
        
        # ===== Unit Selector =====
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(5)
        selector_layout.setContentsMargins(0, 2, 0, 2)
        
        selector_layout.addWidget(QLabel("🏢 Unit:"))
        selector_layout.itemAt(0).widget().setStyleSheet("font-size: 11px; color: #ffffff;")
        
        self.unit_combo = QComboBox()
        self.unit_combo.setStyleSheet("""
            QComboBox {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 3px 5px;
                font-size: 11px;
                min-width: 120px;
                max-height: 22px;
            }
            QComboBox:hover {
                background-color: #3a3a4c;
            }
        """)
        self.unit_combo.setEditable(True)
        self.unit_combo.currentTextChanged.connect(self._on_unit_changed)
        self.unit_combo.setEnabled(False)
        selector_layout.addWidget(self.unit_combo, stretch=1)
        
        self.unit_stats = QLabel("")
        self.unit_stats.setStyleSheet("color: #a0a8c0; padding: 2px 5px; font-size: 11px;")
        selector_layout.addWidget(self.unit_stats)
        
        root.addLayout(selector_layout)
        
        # ===== Tables =====
        tables_layout = QHBoxLayout()
        tables_layout.setSpacing(5)
        
        # Left side - Unit Overview Table
        self.table_units = QTableWidget()
        self.table_units.setStyleSheet("""
            QTableWidget {
                background-color: #2a2a3c;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                font-size: 11px;
                gridline-color: #3a3a4c;
            }
            QTableWidget::item {
                padding: 4px;
                border-bottom: 1px solid #3a3a4c;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #1e1e2e;
                color: #a0a8c0;
                padding: 4px;
                border: none;
                border-bottom: 2px solid #4361ee;
                font-weight: 700;
                font-size: 11px;
            }
        """)
        self.table_units.setColumnCount(7)
        self.table_units.setHorizontalHeaderLabels(["UNIT", "CNT", "LOCK", "SUM", "AVG", "DEV", "OK"])
        self.table_units.verticalHeader().setVisible(False)
        self.table_units.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tables_layout.addWidget(self.table_units, stretch=2)
        
        # Right side - Unit Members Table
        self.table_members = QTableWidget()
        self.table_members.setStyleSheet("""
            QTableWidget {
                background-color: #2a2a3c;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                font-size: 11px;
                gridline-color: #3a3a4c;
            }
            QTableWidget::item {
                padding: 4px;
                border-bottom: 1px solid #3a3a4c;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #1e1e2e;
                color: #a0a8c0;
                padding: 4px;
                border: none;
                border-bottom: 2px solid #4361ee;
                font-weight: 700;
                font-size: 11px;
            }
        """)
        self.table_members.setColumnCount(4)
        self.table_members.setHorizontalHeaderLabels(["ID", "NAME", "RANK", "MERIT"])
        self.table_members.verticalHeader().setVisible(False)
        self.table_members.horizontalHeader().setStretchLastSection(True)
        tables_layout.addWidget(self.table_members, stretch=1)
        
        root.addLayout(tables_layout, stretch=1)
        
        # ===== Status Note =====
        self.note_label = QLabel("📌 Load Student → Load Quota → Run")
        self.note_label.setStyleSheet("color: #a0a8c0; font-size: 10px; padding: 2px;")
        root.addWidget(self.note_label)
        
        self.setLayout(root)
    
    # ========== আপনার অপরিবর্তিত লজিক ==========
    
    def _load_excel(self):
        """Load Student Excel"""
        path, _ = QFileDialog.getOpenFileName(self, "Select Student Excel", "", "Excel Files (*.xlsx *.xls)")
        if not path:
            return
        
        try:
            ok, msg, ds = load_excel(path)
            if not ok or ds is None:
                QMessageBox.critical(self, "Error", msg)
                return
            
            self.dataset = ds
            self.allocation = None
            self.unit_rank_counts = {}
            self.unit_totals = {}
            self.quota_units = []
            self.quota_ranks = []
            
            self.btn_load_quota.setEnabled(True)
            self.btn_run.setEnabled(False)
            self.btn_export.setEnabled(False)
            self.unit_combo.setEnabled(False)
            self.unit_combo.clear()
            self.table_units.setRowCount(0)
            self.table_members.setRowCount(0)
            self.unit_stats.setText("")
            
            self.status_label.setText(f"📊 {ds.total_students} students")
            self.note_label.setText("✅ Student loaded. Load quota.")
            QMessageBox.information(self, "Success", f"Loaded {ds.total_students} students")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def _load_quota_excel(self):
        """Load Unit Quota Excel"""
        if not self.dataset:
            QMessageBox.warning(self, "Warning", "Load student Excel first")
            return
        
        path, _ = QFileDialog.getOpenFileName(self, "Select Unit Quota", "", "Excel Files (*.xlsx *.xls)")
        if not path:
            return
        
        try:
            ok, msg, unit_rank_counts, unit_totals, units, ranks = load_quota_excel(path)
            if not ok:
                QMessageBox.critical(self, "Error", msg)
                return
            
            self.unit_rank_counts = unit_rank_counts
            self.unit_totals = unit_totals
            self.quota_units = units
            self.quota_ranks = ranks or []
            
            self.btn_run.setEnabled(True)
            self.note_label.setText(f"📋 Quota loaded: {len(units)} units")
            QMessageBox.information(self, "Success", "Quota loaded")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def _run_allocation(self):
        """Run allocation algorithm"""
        if not self.dataset or not self.unit_rank_counts:
            QMessageBox.warning(self, "Warning", "Load both files first")
            return
        
        self.btn_run.setText("⏳...")
        self.btn_run.setEnabled(False)
        
        try:
            target = self.dataset.overall_avg
            res = allocate_students_unit_rank_fixedunit(
                students=self.dataset.students,
                unit_rank_counts=self.unit_rank_counts,
                target_avg=target,
                seed=getattr(config, "ALLOC_SEED", 1)
            )
            
            self.allocation = res
            self.btn_export.setEnabled(True)
            
            self._fill_unit_table()
            self._fill_unit_dropdown()
            
            self.status_label.setText("✅ Done")
            self.note_label.setText("✅ Allocation complete")
            QMessageBox.information(self, "Success", "Allocation completed")
            
        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            self.btn_run.setText("⚙️ Run")
            self.btn_run.setEnabled(True)
    
    def _fill_unit_dropdown(self):
        """Fill unit dropdown"""
        if not self.allocation:
            return
        self.unit_combo.setEnabled(True)
        self.unit_combo.clear()
        units = sorted(self.allocation.assignments.keys())
        self.unit_combo.addItems(units)
        if units:
            self.unit_combo.setCurrentIndex(0)
    
    def _fill_unit_table(self):
        """Fill unit table"""
        if not self.allocation:
            return
        
        units = sorted(self.allocation.assignments.keys())
        self.table_units.setRowCount(len(units))
        overall = self.allocation.overall_avg
        tol = float(getattr(config, "TARGET_TOLERANCE", 0.05))
        
        for r, u in enumerate(units):
            members = self.allocation.assignments[u]
            cnt = len(members)
            locked = int(self.allocation.locked_counts.get(u, 0))
            s = self.allocation.unit_sums[u]
            avg = self.allocation.unit_avgs[u]
            dev = float(avg) - float(overall)
            ok = "✓" if abs(dev) <= tol else "✗"
            
            self.table_units.setItem(r, 0, QTableWidgetItem(u))
            self.table_units.setItem(r, 1, QTableWidgetItem(str(cnt)))
            self.table_units.setItem(r, 2, QTableWidgetItem(str(locked)))
            self.table_units.setItem(r, 3, QTableWidgetItem(f"{s:.1f}"))
            self.table_units.setItem(r, 4, QTableWidgetItem(f"{avg:.3f}"))
            self.table_units.setItem(r, 5, QTableWidgetItem(f"{dev:+.3f}"))
            
            item = QTableWidgetItem(ok)
            item.setForeground(QColor("#4ade80") if ok == "✓" else QColor("#f87171"))
            item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.table_units.setItem(r, 6, item)
    
    def _on_unit_changed(self, unit):
        """Unit changed"""
        if not self.allocation or unit not in self.allocation.assignments:
            return
        
        members = self.allocation.assignments[unit]
        self.table_members.setRowCount(len(members))
        for i, s in enumerate(members):
            self.table_members.setItem(i, 0, QTableWidgetItem(str(s.sid)))
            self.table_members.setItem(i, 1, QTableWidgetItem(str(s.name)))
            self.table_members.setItem(i, 2, QTableWidgetItem(str(s.rank)))
            
            merit_item = QTableWidgetItem(f"{s.merit:.1f}")
            merit_item.setForeground(QColor("#fbbf24"))
            merit_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.table_members.setItem(i, 3, merit_item)
        
        cnt = len(members)
        s = self.allocation.unit_sums[unit]
        avg = self.allocation.unit_avgs[unit]
        self.unit_stats.setText(f"📊 {cnt} · {s:.1f} · {avg:.3f}")
    
    def _export_excel(self):
        """Export to Excel"""
        if not self.allocation:
            QMessageBox.warning(self, "Warning", "Run allocation first")
            return
        
        try:
            path, _ = QFileDialog.getSaveFileName(
                self, "Save Excel",
                f"unit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                "Excel Files (*.xlsx)"
            )
            if not path:
                return
            
            allow_name = (self.role == "admin")  # self.role ব্যবহার করুন
            dlg = ExportOptionsDialog(allow_name=allow_name)
            if dlg.exec() != QDialog.DialogCode.Accepted:
                return
            
            opts = dlg.options()
            if not allow_name:
                opts["include_name"] = False
            
            # Export function call with error handling
            try:
                export_allocation_to_excel(path, self.allocation, options=opts)
                QMessageBox.information(self, "Success", f"Saved to {path}")
                self.note_label.setText(f"💾 Exported")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export: {str(e)}")
                traceback.print_exc()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")
            traceback.print_exc()
    
    def _open_renewal(self):
        """Open renewal dialog"""
        try:
            dlg = RenewalDialog()
            dlg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def _open_admin_panel(self):
        """Open admin panel"""
        if self.role != "admin":  # self.role ব্যবহার করুন
            QMessageBox.warning(self, "Access Denied", "Admin only")
            return
        try:
            dlg = AdminPanelDialog(self.user_data)  # self.user_data পাস করুন
            dlg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))