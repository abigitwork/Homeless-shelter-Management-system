from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QFormLayout, QSpinBox, QMessageBox)

class DistributionUI(QWidget):
    def __init__(self, distribution_manager, inventory_manager):
        super().__init__()
        self.manager = distribution_manager
        self.inventory = inventory_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Distribution Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(header)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        
        self.item_select = QComboBox()
        self.qty_input = QSpinBox()
        self.qty_input.setRange(1, 10000)
        self.recipient_input = QLineEdit()

        form_layout.addRow("Select Item:", self.item_select)
        form_layout.addRow("Quantity:", self.qty_input)
        form_layout.addRow("Recipient/Shelter:", self.recipient_input)

        submit_btn = QPushButton("Distribute Item")
        submit_btn.setStyleSheet("background-color: #e67e22; color: white; padding: 10px; font-weight: bold;")
        submit_btn.clicked.connect(self.distribute)
        form_layout.addRow(submit_btn)

        layout.addWidget(form_widget)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Date", "Item", "Quantity", "Recipient"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def distribute(self):
        item_name = self.item_select.currentText()
        qty = self.qty_input.value()
        recipient = self.recipient_input.text()

        if item_name and recipient:
            success, message = self.manager.distribute_item(item_name, qty, recipient)
            if success:
                self.recipient_input.clear()
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", message)

    def refresh_data(self):
        current_item = self.item_select.currentText()
        self.item_select.clear()
        items = self.inventory.get_all_items()
        self.item_select.addItems(list(items.keys()))
        if current_item in items:
            self.item_select.setCurrentText(current_item)

        distributions = self.manager.get_all_distributions()
        self.table.setRowCount(len(distributions))
        for i, d in enumerate(reversed(distributions)):
            self.table.setItem(i, 0, QTableWidgetItem(d['timestamp']))
            self.table.setItem(i, 1, QTableWidgetItem(d['item']))
            self.table.setItem(i, 2, QTableWidgetItem(str(d['quantity'])))
            self.table.setItem(i, 3, QTableWidgetItem(d['recipient']))
