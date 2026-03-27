from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem,
    QHeaderView, QFormLayout, QMessageBox
)


class VolunteersUI(QWidget):
    def __init__(self, volunteers_manager):
        super().__init__()
        self.manager = volunteers_manager
        self.selected_index = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Volunteers Management")
        header.setStyleSheet("font-size:24px;font-weight:bold;color:#2c3e50;")
        layout.addWidget(header)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)

        self.name_input = QLineEdit()
        self.contact_input = QLineEdit()

        self.role_input = QComboBox()
        self.role_input.addItems([
            "General Relief",
            "Medical Staff",
            "Logistics",
            "Cook",
            "Counselor",
            "Driver",
            "Coordinator"
        ])

        self.availability_input = QComboBox()
        self.availability_input.addItems([
            "Full-time",
            "Part-time",
            "Day shift",
            "Night shift",
            "Weekend only",
            "On-call"
        ])

        form_layout.addRow("Name:", self.name_input)
        form_layout.addRow("Contact:", self.contact_input)
        form_layout.addRow("Role:", self.role_input)
        form_layout.addRow("Availability:", self.availability_input)

        self.add_btn = QPushButton("Add Volunteer")
        self.add_btn.setStyleSheet(
            "background:#f1c40f;color:black;padding:10px;font-weight:bold;"
        )
        self.add_btn.clicked.connect(self.add_volunteer)

        self.update_btn = QPushButton("Update")
        self.update_btn.setStyleSheet(
            "background:#3498db;color:white;padding:10px;font-weight:bold;"
        )
        self.update_btn.setEnabled(False)
        self.update_btn.clicked.connect(self.update_volunteer)

        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setStyleSheet(
            "background:#e74c3c;color:white;padding:10px;font-weight:bold;"
        )
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.delete_volunteer)

        form_layout.addRow(self.add_btn)

        btn_row = QHBoxLayout()
        btn_row.addWidget(self.update_btn)
        btn_row.addWidget(self.delete_btn)
        form_layout.addRow(btn_row)

        layout.addWidget(form_widget)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Contact", "Role", "Availability", "Joined Date"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        layout.addWidget(self.table)

    def add_volunteer(self):
        name = self.name_input.text().strip()
        contact = self.contact_input.text().strip()

        if not name or not contact:
            QMessageBox.warning(self, "Invalid Input", "Name and contact are required.")
            return

        success = self.manager.add_volunteer(
            name=name,
            contact=contact,
            role=self.role_input.currentText(),
            availability=self.availability_input.currentText()
        )

        if success:
            self.reset_state()
            self.refresh_data()

    def update_volunteer(self):
        if self.selected_index is None:
            return

        volunteers = self.manager.get_all_volunteers()
        if self.selected_index >= len(volunteers):
            self.reset_state()
            return

        volunteers[self.selected_index] = {
            "name": self.name_input.text().strip(),
            "contact": self.contact_input.text().strip(),
            "role": self.role_input.currentText(),
            "availability": self.availability_input.currentText(),
            "joined_date": volunteers[self.selected_index]["joined_date"]
        }

        self.manager._save_data(volunteers)
        self.reset_state()
        self.refresh_data()

    def delete_volunteer(self):
        if self.selected_index is None:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this volunteer?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        volunteers = self.manager.get_all_volunteers()
        if self.selected_index < len(volunteers):
            volunteers.pop(self.selected_index)
            self.manager._save_data(volunteers)

        self.reset_state()
        self.refresh_data()

    def on_row_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return

        volunteers = list(reversed(self.manager.get_all_volunteers()))
        real_index = len(volunteers) - 1 - row

        if real_index < 0 or real_index >= len(volunteers):
            return

        v = volunteers[row]
        self.selected_index = real_index

        self.name_input.setText(v.get("name", ""))
        self.contact_input.setText(v.get("contact", ""))
        self.role_input.setCurrentText(v.get("role", ""))
        self.availability_input.setCurrentText(v.get("availability", ""))

        self.add_btn.setEnabled(False)
        self.update_btn.setEnabled(True)
        self.delete_btn.setEnabled(True)

    def reset_state(self):
        self.table.blockSignals(True)
        self.table.clearSelection()
        self.table.blockSignals(False)

        self.name_input.clear()
        self.contact_input.clear()
        self.role_input.setCurrentIndex(0)
        self.availability_input.setCurrentIndex(0)

        self.selected_index = None
        self.add_btn.setEnabled(True)
        self.update_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)

    def refresh_data(self):
        volunteers = self.manager.get_all_volunteers()
        self.table.clearContents()
        self.table.setRowCount(len(volunteers))

        for i, v in enumerate(reversed(volunteers)):
            self.table.setItem(i, 0, QTableWidgetItem(v.get("name", "")))
            self.table.setItem(i, 1, QTableWidgetItem(v.get("contact", "")))
            self.table.setItem(i, 2, QTableWidgetItem(v.get("role", "")))
            self.table.setItem(i, 3, QTableWidgetItem(v.get("availability", "")))
            self.table.setItem(i, 4, QTableWidgetItem(v.get("joined_date", "")))
