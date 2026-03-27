from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFormLayout,
    QSpinBox,
    QMessageBox,
    QInputDialog,
)


class SheltersUI(QWidget):
    def __init__(self, shelters_manager):
        super().__init__()
        self.manager = shelters_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Shelters Management")
        header.setStyleSheet(
            "font-size:24px;font-weight:bold;color:#2c3e50;"
        )
        layout.addWidget(header)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        self.name_input = QLineEdit()
        self.location_input = QLineEdit()

        self.capacity_input = QSpinBox()
        self.capacity_input.setRange(1, 10_000)

        form_layout.addRow("Shelter Name:", self.name_input)
        form_layout.addRow("Location:", self.location_input)
        form_layout.addRow("Capacity:", self.capacity_input)

        add_btn = QPushButton("Add Shelter")
        add_btn.setStyleSheet(
            "background:#9b59b6;color:white;padding:10px;font-weight:bold;"
        )
        add_btn.clicked.connect(self.add_shelter)

        form_layout.addRow(add_btn)
        layout.addWidget(form_widget)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Location", "Capacity", "Occupancy", "Actions"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)

    def add_shelter(self):
        name = self.name_input.text().strip()
        location = self.location_input.text().strip()
        capacity = self.capacity_input.value()

        if not name or not location:
            QMessageBox.warning(
                self, "Invalid Input", "Name and location are required."
            )
            return

        success = self.manager.add_shelter(name, location, capacity)
        if not success:
            QMessageBox.warning(
                self, "Error", "Shelter already exists."
            )
            return

        self.name_input.clear()
        self.location_input.clear()
        self.capacity_input.setValue(1)

        self.refresh_data()

    def update_occupancy(self, shelter_name):
        shelters = self.manager._load_data()
        current = shelters.get(shelter_name, {}).get("occupancy", 0)

        value, ok = QInputDialog.getInt(
            self,
            "Update Occupancy",
            f"Occupancy for {shelter_name}:",
            current,
            0,
        )

        if not ok:
            return

        success, msg = self.manager.update_occupancy(shelter_name, value)
        if not success:
            QMessageBox.warning(self, "Error", msg)
            return

        self.refresh_data()

    def update_capacity(self, shelter_name):
        shelters = self.manager._load_data()
        current = shelters.get(shelter_name, {}).get("capacity", 0)

        value, ok = QInputDialog.getInt(
            self,
            "Update Capacity",
            f"Capacity for {shelter_name}:",
            current,
            1,
        )

        if not ok:
            return

        success, msg = self.manager.update_capacity(shelter_name, value)
        if not success:
            QMessageBox.warning(self, "Error", msg)
            return

        self.refresh_data()

    def refresh_data(self):
        self.table.clearContents()

        shelters = self.manager._load_data()
        self.table.setRowCount(len(shelters))

        for row, (name, data) in enumerate(shelters.items()):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(
                row, 1, QTableWidgetItem(data.get("location", ""))
            )
            self.table.setItem(
                row, 2, QTableWidgetItem(str(data.get("capacity", 0)))
            )
            self.table.setItem(
                row, 3, QTableWidgetItem(str(data.get("occupancy", 0)))
            )

            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(0, 0, 0, 0)

            occ_btn = QPushButton("Occupancy")
            occ_btn.clicked.connect(
                lambda _, n=name: self.update_occupancy(n)
            )

            cap_btn = QPushButton("Capacity")
            cap_btn.clicked.connect(
                lambda _, n=name: self.update_capacity(n)
            )

            action_layout.addWidget(occ_btn)
            action_layout.addWidget(cap_btn)

            self.table.setCellWidget(row, 4, action_widget)
