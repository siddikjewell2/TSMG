from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton
)
from PyQt6.QtCore import Qt

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from reports import QualityReport


class ReportDialog(QDialog):
    def __init__(self, report: QualityReport, tolerance: float):
        super().__init__()
        self.setWindowTitle("Allocation Quality Report")
        self.setMinimumSize(980, 620)
        self.setModal(True)
        
        root = QVBoxLayout()
        root.setSpacing(10)
        
        title = QLabel("Allocation Quality Report")
        title.setStyleSheet("font-size:16px; font-weight:800;")
        root.addWidget(title)
        
        kpi = QLabel(
            f"Overall Avg: {report.overall_avg:.4f} | "
            f"Mean |dev|: {report.mean_abs_dev:.4f} | "
            f"Max |dev|: {report.max_abs_dev:.4f} | "
            f"Within ±{tolerance}: {report.within_tolerance_pct:.1f}%"
        )
        kpi.setStyleSheet("color:#333;")
        root.addWidget(kpi)
        
        mid = QHBoxLayout()
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["UNIT", "COUNT", "AVG", "DEV", "|DEV|"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setRowCount(len(report.worst_units))
        
        for r, row in enumerate(report.worst_units):
            self.table.setItem(r, 0, QTableWidgetItem(row.unit))
            self.table.setItem(r, 1, QTableWidgetItem(str(row.count)))
            self.table.setItem(r, 2, QTableWidgetItem(f"{row.avg:.4f}"))
            self.table.setItem(r, 3, QTableWidgetItem(f"{row.dev:+.4f}"))
            self.table.setItem(r, 4, QTableWidgetItem(f"{row.abs_dev:.4f}"))
        
        self.table.resizeColumnsToContents()
        mid.addWidget(self.table, stretch=2)
        
        fig = Figure(figsize=(5, 4), tight_layout=True)
        ax = fig.add_subplot(111)
        ax.hist(report.dev_values, bins=20)
        ax.axvline(0, linestyle="--")
        ax.set_title("Deviation Distribution")
        ax.set_xlabel("Deviation")
        ax.set_ylabel("Number of Units")
        
        self.canvas = FigureCanvas(fig)
        mid.addWidget(self.canvas, stretch=1)
        
        root.addLayout(mid, stretch=1)
        
        btns = QHBoxLayout()
        btns.addStretch(1)
        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        btns.addWidget(close)
        root.addLayout(btns)
        
        self.setLayout(root)