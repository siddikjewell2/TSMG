from __future__ import annotations

from typing import Dict, List, Optional
from datetime import datetime
import os
import traceback
import math
import pandas as pd

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem,
    QLineEdit, QFrame, QHeaderView, QComboBox
)

from trade_allocator import (
    TradeStudent, TradeAllocationResult, allocate_trade_department_quota,
    dept_group_from_department, normalize_merit
)


class TradeDistributionWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.students: List[TradeStudent] = []
        self.quota_by_trade: Dict[str, Dict[str, object]] = {}
        self.result: Optional[TradeAllocationResult] = None
        
        self.setWindowTitle("Trade Distribution")
        self.setMinimumSize(900, 500)
        
        self.setup_compact_theme()
        self.setup_ui()
    
    def setup_compact_theme(self):
        """Compact theme - শুধু UI, কোন লজিক পরিবর্তন নেই"""
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: #ffffff;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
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
            QLabel {
                font-size: 11px;
                color: #ffffff;
            }
            QLineEdit {
                background-color: #2a2a3c;
                color: white;
                border: 1px solid #3a3a4c;
                border-radius: 4px;
                padding: 3px 5px;
                font-size: 11px;
                max-height: 22px;
            }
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
            QFrame#controlFrame, QFrame#settingsFrame {
                background-color: #252535;
                border-radius: 4px;
                padding: 4px;
                margin: 2px 0;
            }
        """)
    
    def setup_ui(self):
        """Compact UI - শুধু UI কম্প্যাক্ট, কোন লজিক পরিবর্তন নেই"""
        root = QVBoxLayout()
        root.setSpacing(3)
        root.setContentsMargins(5, 5, 5, 5)
        
        # ===== Control Bar =====
        control_frame = QFrame()
        control_frame.setObjectName("controlFrame")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setSpacing(4)
        control_layout.setContentsMargins(4, 2, 4, 2)
        
        self.btn_load = QPushButton("📂 Student")
        self.btn_load.setObjectName("primary")
        self.btn_load.clicked.connect(self._load_students_excel)
        control_layout.addWidget(self.btn_load)
        
        self.btn_load_quota = QPushButton("📋 Trade Quota")
        self.btn_load_quota.setObjectName("primary")
        self.btn_load_quota.clicked.connect(self._load_quota_excel)
        control_layout.addWidget(self.btn_load_quota)
        
        self.btn_run = QPushButton("⚙️ Run")
        self.btn_run.setObjectName("primary")
        self.btn_run.clicked.connect(self._run_allocation)
        self.btn_run.setEnabled(False)
        control_layout.addWidget(self.btn_run)
        
        self.btn_export = QPushButton("💾 Export")
        self.btn_export.setObjectName("primary")
        self.btn_export.clicked.connect(self._export_excel)
        self.btn_export.setEnabled(False)
        control_layout.addWidget(self.btn_export)
        
        control_layout.addStretch()
        
        self.status_label = QLabel("⚡ Ready")
        self.status_label.setStyleSheet("color: #a0a8c0; padding: 2px 5px;")
        control_layout.addWidget(self.status_label)
        
        root.addWidget(control_frame)
        
        # ===== Settings Bar =====
        settings_frame = QFrame()
        settings_frame.setObjectName("settingsFrame")
        settings_layout = QHBoxLayout(settings_frame)
        settings_layout.setSpacing(5)
        settings_layout.setContentsMargins(4, 2, 4, 2)
        
        settings_layout.addWidget(QLabel("ID:"))
        self.col_id = QLineEdit("ID")
        self.col_id.setMaximumWidth(40)
        settings_layout.addWidget(self.col_id)
        
        settings_layout.addWidget(QLabel("Name:"))
        self.col_name = QLineEdit("Name")
        self.col_name.setMaximumWidth(50)
        settings_layout.addWidget(self.col_name)
        
        settings_layout.addWidget(QLabel("Dept:"))
        self.col_dept = QLineEdit("Department")
        self.col_dept.setMaximumWidth(60)
        settings_layout.addWidget(self.col_dept)
        
        settings_layout.addWidget(QLabel("Merit:"))
        self.col_merit = QLineEdit("Merit")
        self.col_merit.setMaximumWidth(50)
        settings_layout.addWidget(self.col_merit)
        
        settings_layout.addWidget(QLabel("Fixed:"))
        self.col_fixed = QLineEdit("Fixed")
        self.col_fixed.setMaximumWidth(50)
        settings_layout.addWidget(self.col_fixed)
        
        settings_layout.addStretch()
        
        settings_layout.addWidget(QLabel("Tol:"))
        self.tol_edit = QLineEdit("0.05")
        self.tol_edit.setMaximumWidth(40)
        settings_layout.addWidget(self.tol_edit)
        
        root.addWidget(settings_frame)
        
        # ===== Trade Selector =====
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(5)
        selector_layout.setContentsMargins(0, 2, 0, 2)
        
        selector_layout.addWidget(QLabel("🔄 Trade:"))
        
        self.trade_combo = QComboBox()
        self.trade_combo.setEditable(True)
        self.trade_combo.currentTextChanged.connect(self._on_trade_changed)
        self.trade_combo.setEnabled(False)
        selector_layout.addWidget(self.trade_combo, stretch=1)
        
        self.trade_stats = QLabel("")
        self.trade_stats.setStyleSheet("color: #a0a8c0; padding: 2px 5px;")
        selector_layout.addWidget(self.trade_stats)
        
        root.addLayout(selector_layout)
        
        # ===== Tables =====
        tables_layout = QHBoxLayout()
        tables_layout.setSpacing(5)
        
        self.table_summary = QTableWidget()
        self.table_summary.setColumnCount(6)
        self.table_summary.setHorizontalHeaderLabels(["GROUP", "TRADE", "CNT", "D.AVG", "T.AVG", "DEV"])
        self.table_summary.verticalHeader().setVisible(False)
        self.table_summary.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tables_layout.addWidget(self.table_summary, stretch=1)
        
        self.table_members = QTableWidget()
        self.table_members.setColumnCount(6)
        self.table_members.setHorizontalHeaderLabels(["ID", "NAME", "DEPT", "GROUP", "MERIT", "TRADE"])
        self.table_members.verticalHeader().setVisible(False)
        self.table_members.horizontalHeader().setStretchLastSection(True)
        tables_layout.addWidget(self.table_members, stretch=2)
        
        root.addLayout(tables_layout, stretch=1)
        
        # ===== Status Note =====
        self.note_label = QLabel("📌 Load Student → Load Trade Quota → Run")
        self.note_label.setStyleSheet("color: #a0a8c0; font-size: 10px; padding: 2px;")
        root.addWidget(self.note_label)
        
        self.setLayout(root)
    
    # ========== সম্পূর্ণ অপরিবর্তিত লজিক (Original dump file থেকে) ==========
    
    def _load_students_excel(self):
        """Load Student Excel - সম্পূর্ণ অপরিবর্তিত"""
        path, _ = QFileDialog.getOpenFileName(self, "Select Student Excel", "", "Excel Files (*.xlsx *.xls)")
        if not path:
            return
        
        try:
            df = pd.read_excel(path)
        except Exception as e:
            self._msg("Load Failed", str(e), "err")
            return
        
        id_col = self.col_id.text().strip()
        name_col = self.col_name.text().strip()
        dept_col = self.col_dept.text().strip()
        merit_col = self.col_merit.text().strip()
        fixed_col = self.col_fixed.text().strip()
        
        for c in [id_col, name_col, dept_col, merit_col]:
            if c not in df.columns:
                self._msg("Missing Column", f"Column '{c}' not found", "err")
                return
        
        has_fixed = fixed_col in df.columns
        
        merits_raw = []
        for v in df[merit_col].tolist():
            try:
                merits_raw.append(float(v))
            except Exception:
                merits_raw.append(float("nan"))
        
        if all(math.isnan(x) for x in merits_raw):
            self._msg("Error", "Merit column has no numeric values", "err")
            return
        
        scores = normalize_merit(
            [0.0 if math.isnan(x) else x for x in merits_raw],
            treat_as_merit_position=True
        )
        
        self.students = []
        for i, row in df.iterrows():
            sid = str(row[id_col]).strip()
            nm = str(row[name_col]).strip()
            dept = str(row[dept_col]).strip()
            dg = dept_group_from_department(dept)
            mr = merits_raw[i] if not math.isnan(merits_raw[i]) else 0.0
            sc = scores[i]
            fx = row[fixed_col] if has_fixed else None
            
            self.students.append(
                TradeStudent(
                    sid=sid, name=nm, department=dept, dept_group=dg,
                    merit_raw=mr, merit_score=sc,
                    fixed_trade=None if fx is None else str(fx).strip()
                )
            )
        
        self.result = None
        self.btn_run.setEnabled(bool(self.students) and bool(self.quota_by_trade))
        self.btn_export.setEnabled(False)
        self.trade_combo.setEnabled(False)
        self.trade_combo.clear()
        self.trade_stats.setText("")
        
        self.status_label.setText(f"📊 Students: {len(self.students)}")
        self.note_label.setText("✅ Students loaded. Load Quota.")
        self._msg("Success", f"Loaded {len(self.students)} students", "info")
    
    def _load_quota_excel(self):
        """Load Trade Quota Excel - সম্পূর্ণ অপরিবর্তিত"""
        path, _ = QFileDialog.getOpenFileName(self, "Select Trade Quota", "", "Excel Files (*.xlsx *.xls)")
        if not path:
            return
        
        try:
            df = pd.read_excel(path)
        except Exception as e:
            self._msg("Load Failed", str(e), "err")
            return
        
        required = ["Trade", "Total_Quota", "Science_Quota", "Arts_Quota", "Allowed_Departments"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            self._msg("Missing Columns", f"Missing: {', '.join(missing)}", "err")
            return
        
        quota_by_trade: Dict[str, Dict[str, object]] = {}
        for _, row in df.iterrows():
            tr = str(row["Trade"]).strip().upper()
            if not tr:
                continue
            quota_by_trade[tr] = {
                "Trade": tr,
                "Total_Quota": int(row["Total_Quota"]) if str(row["Total_Quota"]).strip() != "" else 0,
                "Science_Quota": int(row["Science_Quota"]) if str(row["Science_Quota"]).strip() != "" else 0,
                "Arts_Quota": int(row["Arts_Quota"]) if str(row["Arts_Quota"]).strip() != "" else 0,
                "Allowed_Departments": str(row["Allowed_Departments"]).strip().upper(),
            }
        
        self.quota_by_trade = quota_by_trade
        self.result = None
        self.btn_run.setEnabled(bool(self.students) and bool(self.quota_by_trade))
        self.btn_export.setEnabled(False)
        
        self.status_label.setText(f"📋 Trades: {len(quota_by_trade)}")
        self.note_label.setText("✅ Quota loaded. Ready to run.")
        self._msg("Success", f"Loaded {len(quota_by_trade)} trades", "info")
    
    def _run_allocation(self):
        """Run allocation - সম্পূর্ণ অপরিবর্তিত"""
        if not self.students:
            self._msg("Error", "Load students first", "err")
            return
        if not self.quota_by_trade:
            self._msg("Error", "Load quota first", "err")
            return
        
        try:
            tol = float(self.tol_edit.text().strip())
        except Exception:
            tol = 0.05
        
        self.btn_run.setText("⏳...")
        self.btn_run.setEnabled(False)
        
        try:
            res = allocate_trade_department_quota(
                students=self.students,
                quota_by_trade=self.quota_by_trade,
                tolerance=tol,
                seed=1,
                strict_deviation=True,
                fixed_trade_override_allowed=True,
            )
            
            self.result = res
            self.btn_export.setEnabled(True)
            
            self._fill_summary()
            self._fill_trade_dropdown()
            
            status = "✓ OK" if res.ok else "✗ OUT"
            self.status_label.setText(f"📊 MaxDev: {res.max_abs_dev:.4f} | {status}")
            self.note_label.setText("✅ Allocation complete")
            self._msg("Success", f"Allocation done. MaxDev: {res.max_abs_dev:.4f}", "info")
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._msg("Allocation Failed", str(e), "err")
        finally:
            self.btn_run.setText("⚙️ Run")
            self.btn_run.setEnabled(True)
    
    def _fill_trade_dropdown(self):
        """Fill trade dropdown"""
        if not self.result:
            return
        self.trade_combo.setEnabled(True)
        self.trade_combo.clear()
        trades = sorted(self.result.assignments.keys())
        self.trade_combo.addItems(trades)
        if trades:
            self.trade_combo.setCurrentIndex(0)
    
    def _fill_summary(self):
        """Fill summary table"""
        if not self.result:
            return
        
        rows = []
        for dept, trades in self.result.dept_trade_counts.items():
            for tr, cnt in trades.items():
                dept_avg = self.result.dept_avgs.get(dept, 0.0)
                tr_avg = self.result.dept_trade_avgs.get(dept, {}).get(tr, 0.0)
                dev = self.result.dept_trade_dev.get(dept, {}).get(tr, 0.0)
                rows.append((dept, tr, cnt, dept_avg, tr_avg, dev))
        
        self.table_summary.setRowCount(len(rows))
        for i, (dept, tr, cnt, da, ta, dev) in enumerate(rows):
            self.table_summary.setItem(i, 0, QTableWidgetItem(dept))
            self.table_summary.setItem(i, 1, QTableWidgetItem(tr))
            self.table_summary.setItem(i, 2, QTableWidgetItem(str(cnt)))
            self.table_summary.setItem(i, 3, QTableWidgetItem(f"{da:.4f}"))
            self.table_summary.setItem(i, 4, QTableWidgetItem(f"{ta:.4f}"))
            
            dev_item = QTableWidgetItem(f"{dev:+.4f}")
            try:
                tol = float(self.tol_edit.text().strip() or "0.05")
            except:
                tol = 0.05
            dev_item.setForeground(QColor("#4ade80") if abs(dev) <= tol else QColor("#f87171"))
            dev_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.table_summary.setItem(i, 5, dev_item)
    
    def _on_trade_changed(self, trade):
        """Trade changed"""
        if not self.result or trade not in self.result.assignments:
            return
        
        members = sorted(self.result.assignments[trade], key=lambda x: x.merit_score, reverse=True)
        self.table_members.setRowCount(len(members))
        for i, s in enumerate(members):
            self.table_members.setItem(i, 0, QTableWidgetItem(str(s.sid)))
            self.table_members.setItem(i, 1, QTableWidgetItem(str(s.name)))
            self.table_members.setItem(i, 2, QTableWidgetItem(str(s.department)))
            self.table_members.setItem(i, 3, QTableWidgetItem(str(s.dept_group)))
            merit_item = QTableWidgetItem(f"{s.merit_raw:.2f}")
            merit_item.setForeground(QColor("#fbbf24"))
            self.table_members.setItem(i, 4, merit_item)
            self.table_members.setItem(i, 5, QTableWidgetItem(trade))
        
        cnt = len(members)
        self.trade_stats.setText(f"📊 Count: {cnt}")
    
    def _export_excel(self):
        """Export to Excel"""
        if not self.result:
            self._msg("Error", "Run allocation first", "err")
            return
        
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Excel",
            f"trade_{datetime.now():%Y%m%d_%H%M%S}.xlsx",
            "Excel (*.xlsx)"
        )
        if not path:
            return
        
        try:
            rows = []
            for tr, lst in self.result.assignments.items():
                for s in lst:
                    rows.append({
                        "ID": s.sid,
                        "Name": s.name,
                        "Department": s.department,
                        "DeptGroup": s.dept_group,
                        "Merit": s.merit_raw,
                        "AssignedTrade": tr,
                        "FixedTrade": s.fixed_trade or ""
                    })
            
            df = pd.DataFrame(rows)
            df.to_excel(path, index=False)
            self.note_label.setText(f"💾 Saved")
            self._msg("Success", f"Saved to {path}", "info")
        except Exception as e:
            self._msg("Export Failed", str(e), "err")
    
    def _msg(self, title: str, text: str, kind: str = "info"):
        """Message box"""
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setText(text)
        if kind == "err":
            box.setIcon(QMessageBox.Icon.Critical)
        elif kind == "warn":
            box.setIcon(QMessageBox.Icon.Warning)
        else:
            box.setIcon(QMessageBox.Icon.Information)
        box.exec()