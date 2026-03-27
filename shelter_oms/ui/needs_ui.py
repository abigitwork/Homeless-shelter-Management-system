from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem,
    QHeaderView
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt


class NeedsUI(QWidget):
    def __init__(self, inventory_manager, shelters_manager):
        super().__init__()
        self.inventory = inventory_manager
        self.shelters = shelters_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Needs Analysis")
        header.setStyleSheet(
            "font-size:24px;font-weight:bold;color:#2c3e50;"
        )
        layout.addWidget(header)

        self.info = QLabel(
            "Automatically calculated based on inventory, per-person/day usage, "
            "and total shelter capacity."
        )
        self.info.setStyleSheet("color:#7f8c8d;")
        layout.addWidget(self.info)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Item", "Quantity", "Days Left", "Priority"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)

    def refresh_data(self):
        self.table.clearContents()
        self.table.setRowCount(0)

        items = self.inventory.get_all_items()
        total_capacity = self.shelters.get_total_capacity()

        if total_capacity <= 0:
            return  

        rows = []

        for name, data in items.items():
            try:
                qty = float(data.get("quantity", 0))
                ppd = float(data.get("per_person_per_day", 0))
            except (ValueError, TypeError):
                continue

            if qty <= 0 or ppd <= 0:
                continue

            people_supported_per_day = qty / ppd
            days_left = people_supported_per_day / total_capacity

            if days_left <= 0:
                priority = "High"
                color = QColor("#f8d7da")
            elif days_left < 1:
                priority = "High"
                color = QColor("#f5c6cb")
            elif days_left < 3:
                priority = "Medium"
                color = QColor("#fff3cd")
            else:
                continue 

            rows.append((name, qty, round(days_left, 2), priority, color))

        self.table.setRowCount(len(rows))

        for row, (name, qty, days, priority, color) in enumerate(rows):
            items = [
                QTableWidgetItem(name),
                QTableWidgetItem(str(qty)),
                QTableWidgetItem(str(days)),
                QTableWidgetItem(priority)
            ]

            for col, item in enumerate(items):
                item.setBackground(color)
                if col == 3:
                    item.setForeground(Qt.GlobalColor.black)
                self.table.setItem(row, col, item)
