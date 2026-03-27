from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt

from ui.dashboard import DashboardUI
from ui.donations_ui import DonationsUI
from ui.inventory_ui import InventoryUI
from ui.distribution_ui import DistributionUI
from ui.shelters_ui import SheltersUI
from ui.volunteers_ui import VolunteersUI
from ui.needs_ui import NeedsUI
from ui.users_ui import UsersUI


class MainWindow(QMainWindow):
    def __init__(self, core_managers):
        super().__init__()
        self.core = core_managers

        self.setWindowTitle("SHELTER OMS - Shelter Operations & Management System")
        self.resize(1000, 700)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(200)
        self.sidebar.setStyleSheet("background-color:#2c3e50;color:white;")

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        title_label = QLabel("SHELTER OMS")
        title_label.setStyleSheet(
            "font-size:18px;font-weight:bold;margin-bottom:20px;"
        )
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(title_label)

        self.nav_buttons = {}

        nav_items = [
            ("Dashboard", 0),
            ("Donations", 1),
            ("Inventory", 2),
            ("Distribution", 3),
            ("Shelters", 4),
            ("Volunteers", 5),
            ("Needs", 6),
            ("Users", 7),
        ]

        for name, index in nav_items:
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    text-align:left;
                    padding:10px;
                    border:none;
                    border-radius:5px;
                    font-size:14px;
                }
                QPushButton:hover {
                    background-color:#34495e;
                }
                QPushButton:checked {
                    background-color:#3498db;
                }
            """)
            btn.clicked.connect(
                lambda checked, idx=index: self.switch_page(idx)
            )
            sidebar_layout.addWidget(btn)
            self.nav_buttons[index] = btn

        sidebar_layout.addStretch()

        sign_out_btn = QPushButton("Sign Out")
        sign_out_btn.setStyleSheet("""
            QPushButton {
                background-color:#e74c3c;
                padding:10px;
                border-radius:5px;
                font-weight:bold;
            }
            QPushButton:hover {
                background-color:#c0392b;
            }
        """)
        sign_out_btn.clicked.connect(self.close)
        sidebar_layout.addWidget(sign_out_btn)

        layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("""
            QWidget {
                background-color:#ecf0f1;
                color:#2c3e50;
            }

            QLabel {
                color:#2c3e50;
                font-size:13px;
            }

            QLineEdit, QComboBox {
                background-color:#ffffff;
                color:#2c3e50;
                border:1px solid #bdc3c7;
                border-radius:5px;
                padding:6px;
            }

            QTableWidget {
                background-color:#ffffff;
                color:#2c3e50;
                gridline-color:#dcdcdc;
            }

            QTableWidget::item {
                padding:6px;
            }

            QTableWidget::item:selected {
                background-color:#3498db;
                color:white;
            }

            QHeaderView::section {
                background-color:#f4f6f7;
                font-weight:bold;
                border:none;
                padding:6px;
            }

            QPushButton {
                font-weight:600;
            }
        """)

        self.pages = [
            DashboardUI(self.core),
            DonationsUI(self.core["donations"]),
            InventoryUI(self.core["inventory"], self.core["shelters"]),
            DistributionUI(self.core["distribution"], self.core["inventory"]),
            SheltersUI(self.core["shelters"]),
            VolunteersUI(self.core["volunteers"]),
            NeedsUI(self.core["inventory"], self.core["shelters"]),
            UsersUI(self.core["auth"]),
        ]

        for page in self.pages:
            self.stack.addWidget(page)

        layout.addWidget(self.stack)

        self.switch_page(0)

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)

        for idx, btn in self.nav_buttons.items():
            btn.setChecked(idx == index)

        page = self.pages[index]
        if hasattr(page, "refresh_data"):
            page.refresh_data()
