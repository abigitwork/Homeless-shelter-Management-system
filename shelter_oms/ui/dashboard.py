from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QListWidget
)
from PyQt6.QtCore import Qt


class StatCard(QFrame):
    def __init__(self, title, value, color):
        super().__init__()
        from PyQt6.QtWidgets import QSizePolicy

        self.setFixedHeight(140)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.setStyleSheet(
            f"""
            QFrame {{
                background-color: {color};
                border-radius: 10px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            "color: white; font-size: 14px; font-weight: bold;"
        )

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            "color: white; font-size: 28px; font-weight: bold;"
        )

        layout.addWidget(self.title_label)
        layout.addStretch()
        layout.addWidget(self.value_label)


class DashboardUI(QWidget):
    def __init__(self, core):
        super().__init__()
        self.core = core
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        header = QLabel("Dashboard")
        header.setStyleSheet(
            "font-size: 26px; font-weight: bold; color: #2c3e50;"
        )
        main_layout.addWidget(header)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        self.card_donations = StatCard(
            "Total Donations", "₹0", "#27ae60"
        )

        self.card_capacity = StatCard(
            "Total Capacity", "0/0", "#2980b9"
        )

        self.card_needs = StatCard(
            "Critical Needs", "0", "#e74c3c"
        )

        self.card_volunteers = StatCard(
            "Total Volunteers", "0", "#8e44ad"
        )

        cards_layout.addWidget(self.card_donations)
        cards_layout.addWidget(self.card_capacity)
        cards_layout.addWidget(self.card_needs)
        cards_layout.addWidget(self.card_volunteers)

        main_layout.addLayout(cards_layout)

        activity_label = QLabel("Recent Activities")
        activity_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; margin-top: 10px;"
        )
        main_layout.addWidget(activity_label)

        self.activity_list = QListWidget()
        main_layout.addWidget(self.activity_list)

        self.refresh_data()

    def refresh_data(self):
        self.update_total_donations()
        self.update_total_capacity()
        self.update_critical_needs()
        self.update_total_volunteers()
        self.update_recent_logs()

    def update_total_donations(self):
        total = self.core["donations"].get_total_amount()
        self.card_donations.value_label.setText(f"₹{int(total)}")

    def update_total_capacity(self):
        shelters = self.core["shelters"]._load_data()
        total_capacity = 0
        total_occupancy = 0

        for s in shelters.values():
            total_capacity += int(s.get("capacity", 0))
            total_occupancy += int(s.get("occupancy", 0))

        self.card_capacity.value_label.setText(
            f"{total_occupancy}/{total_capacity}"
        )

    def update_total_volunteers(self):
        volunteers = self.core["volunteers"].get_all_volunteers()
        self.card_volunteers.value_label.setText(str(len(volunteers)))

    def update_critical_needs(self):
        inventory = self.core["inventory"].get_all_items()
        total_capacity = self.core["shelters"].get_total_capacity()

        if total_capacity <= 0:
            self.card_needs.value_label.setText("0")
            return

        critical_count = 0

        for data in inventory.values():
            try:
                qty = float(data.get("quantity", 0))
                ppd = float(data.get("per_person_per_day", 0))
            except (ValueError, TypeError):
                continue

            if qty <= 0 or ppd <= 0:
                continue

            days_left = (qty / ppd) / total_capacity

            if days_left < 1:
                critical_count += 1

        self.card_needs.value_label.setText(str(critical_count))

    def update_recent_logs(self):
        self.activity_list.clear()
        logs = self.core["logs"].get_recent_logs(10)

        for log in logs:
            self.activity_list.addItem(log)
