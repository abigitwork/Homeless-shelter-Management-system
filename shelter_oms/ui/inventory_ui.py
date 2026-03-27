from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFormLayout
)
from PyQt6.QtGui import QColor


class InventoryUI(QWidget):
    def __init__(self, inventory_manager, shelters_manager):
        super().__init__()
        self.manager = inventory_manager
        self.shelters = shelters_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header_layout = QHBoxLayout()
        header = QLabel("Inventory Management")
        header.setStyleSheet("font-size:24px;font-weight:bold;color:#2c3e50;")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search inventory...")
        self.search_input.setFixedWidth(250)

        header_layout.addWidget(header)
        header_layout.addStretch()
        header_layout.addWidget(self.search_input)
        layout.addLayout(header_layout)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        self.name_input = QLineEdit()
        self.category_input = QComboBox()
        self.category_input.addItems(
            ["Food", "Clothes", "Medicine", "Bedding", "Hygiene", "Other"]
        )

        self.qty_input = QLineEdit()
        self.qty_input.setPlaceholderText("e.g. 25")

        self.unit_input = QComboBox()
        self.unit_input.addItems(
            ["kg", "g", "litre", "ml", "pcs", "packets", "boxes"]
        )

        self.ppd_input = QLineEdit()
        self.ppd_input.setPlaceholderText("e.g. 0.25 (per person per day)")

        form_layout.addRow("Item Name:", self.name_input)
        form_layout.addRow("Category:", self.category_input)
        form_layout.addRow("Quantity:", self.qty_input)
        form_layout.addRow("Unit:", self.unit_input)
        form_layout.addRow("Per Person / Day:", self.ppd_input)

        btn_layout = QHBoxLayout()

        self.add_btn = QPushButton("Add Item")
        self.add_btn.setStyleSheet(
            "background:#27ae60;color:white;padding:10px;font-weight:bold;"
        )
        self.add_btn.clicked.connect(self.add_item)

        self.update_btn = QPushButton("Update Item")
        self.update_btn.setStyleSheet(
            "background:#f39c12;color:white;padding:10px;font-weight:bold;"
        )
        self.update_btn.setEnabled(False)
        self.update_btn.clicked.connect(self.update_item)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.update_btn)
        form_layout.addRow(btn_layout)

        layout.addWidget(form_widget)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Item", "Category", "Quantity", "Unit", "Last Updated"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)

        self.search_input.textChanged.connect(self.filter_table)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

    def add_item(self):
        name = self.name_input.text().strip().title()
        category = self.category_input.currentText()

        try:
            qty = float(self.qty_input.text().strip())
        except ValueError:
            return

        if qty <= 0:
            return

        ppd_text = self.ppd_input.text().strip()
        ppd = float(ppd_text) if ppd_text else 0

        unit = self.unit_input.currentText()
        if not name or not unit:
            return

        items = self.manager.get_all_items()

        if name in items:
            self.populate_form(name, items[name])
            return

        self.manager.add_item(name, category, qty, unit, ppd)
        self.clear_form()
        self.refresh_data()

    def update_item(self):
        name = self.name_input.text().strip().title()
        if not name:
            return

        try:
            qty = float(self.qty_input.text().strip())
        except ValueError:
            return

        category = self.category_input.currentText()
        unit = self.unit_input.currentText()
        ppd_text = self.ppd_input.text().strip()
        ppd = float(ppd_text) if ppd_text else 0

        items = self.manager.get_all_items()
        if name not in items:
            return

        current_qty = items[name]["quantity"]
        delta = qty - current_qty

        success, _ = self.manager.update_quantity(name, delta)
        if not success:
            return

        items = self.manager.get_all_items()
        if name in items:
            items[name]["category"] = category
            items[name]["unit"] = unit
            items[name]["per_person_per_day"] = ppd
            self.manager._save_data(items)

        self.clear_form()
        self.refresh_data()

    def on_row_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return

        item = self.table.item(row, 0)
        if not item:
            return

        name = item.text()
        items = self.manager.get_all_items()

        if name in items:
            self.populate_form(name, items[name])

    def refresh_data(self):
        self.table.blockSignals(True)
        self.table.clearSelection()
        self.table.clearContents()
        self.table.setRowCount(0)
        self.table.blockSignals(False)

        items = self.manager.get_all_items()
        total_capacity = self.shelters.get_total_capacity()

        self.table.setRowCount(len(items))

        for i, (name, data) in enumerate(items.items()):
            qty = float(data.get("quantity", 0))
            ppd = float(data.get("per_person_per_day", 0))

            bg = None
            if total_capacity > 0 and ppd > 0:
                days_left = (qty / ppd) / total_capacity
                if days_left <= 0:
                    bg = QColor("#f8d7da")      # out
                elif days_left < 1:
                    bg = QColor("#f5c6cb")      # critical
                elif days_left < 3:
                    bg = QColor("#fff3cd")      # low

            row_items = [
                QTableWidgetItem(name),
                QTableWidgetItem(data.get("category", "")),
                QTableWidgetItem(str(qty)),
                QTableWidgetItem(data.get("unit", "")),
                QTableWidgetItem(data.get("last_updated", "")),
            ]

            for col, item in enumerate(row_items):
                if bg:
                    item.setBackground(bg)
                self.table.setItem(i, col, item)

        self.search_input.clear()

    def populate_form(self, name, data):
        self.name_input.setText(name)
        self.category_input.setCurrentText(data.get("category", ""))
        self.qty_input.setText(str(data.get("quantity", 0)))
        self.unit_input.setCurrentText(data.get("unit", ""))
        self.ppd_input.setText(str(data.get("per_person_per_day", 0)))

        self.add_btn.setEnabled(False)
        self.update_btn.setEnabled(True)

    def clear_form(self):
        self.name_input.clear()
        self.qty_input.clear()
        self.ppd_input.clear()
        self.unit_input.setCurrentIndex(0)

        self.add_btn.setEnabled(True)
        self.update_btn.setEnabled(False)
        self.table.clearSelection()

    def filter_table(self, text):
        text = text.lower()
        for row in range(self.table.rowCount()):
            visible = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and text in item.text().lower():
                    visible = True
                    break
            self.table.setRowHidden(row, not visible)
