from __future__ import annotations

from typing import Dict, List

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QDoubleSpinBox
)

from constraints import ConstraintsMap, UnitConstraint


class ConstraintsDialog(QDialog):
    def __init__(self, units: List[str], existing: ConstraintsMap):
        super().__init__()
        self.setWindowTitle("Unit Constraints & Priority")
        self.setMinimumSize(860, 600)
        self.setModal(True)
        
        self.units = units
        self.constraints: ConstraintsMap = {u: existing.get(u, UnitConstraint(None, 1.0)) for u in units}
        
        root = QVBoxLayout()
        root.setSpacing(10)
        
        title = QLabel("Unit Constraints & Priority")
        title.setStyleSheet("font-size:16px; font-weight:800;")
        root.addWidget(title)
        
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search unit...")
        self.search.textChanged.connect(self._apply_filter)
        top.addWidget(self.search)
        
        root.addLayout(top)
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["UNIT", "MAX_DEV (blank=no limit)", "WEIGHT"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.table, stretch=1)
        
        btns = QHBoxLayout()
        self.btn_clear = QPushButton("Clear All Limits")
        self.btn_clear.clicked.connect(self._clear_limits)
        btns.addWidget(self.btn_clear)
        
        btns.addStretch(1)
        
        self.btn_save = QPushButton("Save")
        self.btn_save.clicked.connect(self._save)
        btns.addWidget(self.btn_save)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        btns.addWidget(self.btn_cancel)
        
        root.addLayout(btns)
        
        self.setLayout(root)
        self._populate(self.units)
    
    def _populate(self, visible_units: List[str]):
        self.table.setRowCount(len(visible_units))
        for r, u in enumerate(visible_units):
            self.table.setItem(r, 0, QTableWidgetItem(u))
            
            max_box = QDoubleSpinBox()
            max_box.setDecimals(4)
            max_box.setMinimum(-1.0)
            max_box.setMaximum(9999.0)
            max_box.setSingleStep(0.1)
            max_box.setSpecialValueText("NO LIMIT")
            c = self.constraints[u]
            if c.max_dev is None:
                max_box.setValue(-1.0)
            else:
                max_box.setValue(float(c.max_dev))
            max_box.valueChanged.connect(lambda _v, unit=u: self._on_change(unit))
            self.table.setCellWidget(r, 1, max_box)
            
            w_box = QDoubleSpinBox()
            w_box.setDecimals(3)
            w_box.setMinimum(0.1)
            w_box.setMaximum(100.0)
            w_box.setSingleStep(0.1)
            w_box.setValue(float(c.weight))
            w_box.valueChanged.connect(lambda _v, unit=u: self._on_change(unit))
            self.table.setCellWidget(r, 2, w_box)
        
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(0, 420)
    
    def _apply_filter(self):
        q = self.search.text().strip().lower()
        if not q:
            self._populate(self.units)
        else:
            self._populate([u for u in self.units if q in u.lower()])
    
    def _on_change(self, unit: str):
        for r in range(self.table.rowCount()):
            item = self.table.item(r, 0)
            if item and item.text() == unit:
                max_box: QDoubleSpinBox = self.table.cellWidget(r, 1)
                w_box: QDoubleSpinBox = self.table.cellWidget(r, 2)
                
                max_val = float(max_box.value())
                max_dev = None if max_val < 0 else max_val
                weight = float(w_box.value())
                self.constraints[unit] = UnitConstraint(max_dev=max_dev, weight=weight)
                break
    
    def _clear_limits(self):
        for u in self.units:
            c = self.constraints[u]
            self.constraints[u] = UnitConstraint(max_dev=None, weight=c.weight)
        self._apply_filter()
    
    def _save(self):
        self.accept()
    
    def get_constraints(self) -> ConstraintsMap:
        return dict(self.constraints)