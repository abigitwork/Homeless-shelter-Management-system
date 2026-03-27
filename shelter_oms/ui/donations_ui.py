from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QFormLayout)

class DonationsUI(QWidget):
    def __init__(self, donations_manager):
        super().__init__()
        self.manager = donations_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Donations Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(header)

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        
        self.donor_input = QLineEdit()
        self.type_input = QComboBox()
        self.type_input.addItems(["Money", "Item"])
        
        self.type_input.currentTextChanged.connect(self.toggle_item_fields)

        self.value_input = QLineEdit()
        

        self.quantity_input = QLineEdit()
        self.ppd_input = QLineEdit()
        self.ppd_input.setPlaceholderText("Per person per day (e.g. 0.25)")
        self.ppd_input.hide()


        self.category_input = QComboBox()
        self.category_input.addItems([
            "Food",
            "Clothing",
            "Medicine",
            "Hygiene",
            "Bedding",
            "Utensils",
            "Other"
        ])

        

        self.unit_input = QComboBox()
        self.unit_input.addItems(["kg", "g", "litre", "pcs"])



        form_layout.addRow("Donor Name:", self.donor_input)
        form_layout.addRow("Donation Type:", self.type_input)
        form_layout.addRow("Category:", self.category_input)
        self.category_input.hide()

        self.value_label = QLabel("Amount:")
        form_layout.addRow(self.value_label, self.value_input)
        
        form_layout.addRow("Quantity:", self.quantity_input)
        form_layout.addRow("Unit:", self.unit_input)
        form_layout.addRow("Per Person / Day:", self.ppd_input)


        self.quantity_input.hide()
        self.unit_input.hide()


        submit_btn = QPushButton("Add Donation")
        submit_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 10px; font-weight: bold;")
        submit_btn.clicked.connect(self.add_donation)
        form_layout.addRow(submit_btn)

        layout.addWidget(form_widget)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Date", "Donor", "Type", "Item", "Amount", "Quantity", "Unit", "Category"
        ])


        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def toggle_item_fields(self, donation_type):
        if donation_type == "Item":
            self.value_label.setText("Item:")
            self.quantity_input.show()
            self.unit_input.show()
            self.category_input.show()
            self.ppd_input.show()
        else:
            self.value_label.setText("Amount:")
            self.quantity_input.hide()
            self.unit_input.hide()
            self.category_input.hide()
            self.ppd_input.hide()




    def add_donation(self):
        donor = self.donor_input.text()
        dtype = self.type_input.currentText().strip().lower()

        if dtype == "item":
            item = self.value_input.text()
            quantity = self.quantity_input.text()
            unit = self.unit_input.currentText()
            category = self.category_input.currentText()
            ppd_text = self.ppd_input.text().strip()
            try:
                per_person_per_day = float(ppd_text) if ppd_text else None
            except ValueError:
                return


            if not donor or not item or not quantity:
                return

            self.manager.add_donation(
            donor_name=donor,
            donation_type="Item",
            item=item,
            quantity=quantity,
            unit=unit,
            category=category,
            per_person_per_day=per_person_per_day
        )


        elif dtype == "money":
            amount = self.value_input.text()

            print("DEBUG MONEY:", dtype, amount)

            if not donor or not amount:
                return

            self.manager.add_donation(
                donor_name=donor,
                donation_type="Money",
                amount=amount
            )

        self.donor_input.clear()
        self.value_input.clear()
        self.quantity_input.clear()
        self.unit_input.setCurrentIndex(0)

        self.refresh_data()




    def refresh_data(self):
        donations = self.manager.get_all_donations()
        self.table.setRowCount(len(donations))
        for i, d in enumerate(reversed(donations)):
            self.table.setItem(i, 0, QTableWidgetItem(d.get("timestamp", "")))
            self.table.setItem(i, 1, QTableWidgetItem(d.get("donor_name", "")))
            self.table.setItem(i, 2, QTableWidgetItem(d.get("type", "")))
            self.table.setItem(i, 3, QTableWidgetItem(d.get("item", "")))
            self.table.setItem(i, 4, QTableWidgetItem(d.get("amount", "")))
            self.table.setItem(i, 5, QTableWidgetItem(d.get("quantity", "")))
            self.table.setItem(i, 6, QTableWidgetItem(d.get("unit", "")))
            self.table.setItem(i, 7, QTableWidgetItem(d.get("category", "")))

           
