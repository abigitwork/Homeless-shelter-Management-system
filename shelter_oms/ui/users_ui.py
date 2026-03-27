from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt

class UsersUI(QWidget):
    def __init__(self, auth_manager):
        super().__init__()
        self.auth = auth_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Header
        header = QLabel("User Management")
        header.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(header)

        # Add User Form
        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: white; border-radius: 10px; padding: 15px;")
        form_layout = QHBoxLayout(form_frame)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("New Username")
        form_layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("New Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_input)

        add_btn = QPushButton("Add Admin")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                padding: 8px 15px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        add_btn.clicked.connect(self.add_user)
        form_layout.addWidget(add_btn)
        
        layout.addWidget(form_frame)

        # Users Table
        self.table = QTableWidget()
        self.table.setColumnCount(1)
        self.table.setHorizontalHeaderLabels(["Username"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.refresh_data()

    def refresh_data(self):
        self.table.setRowCount(0)
        for user in self.auth.users:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(user['username']))

    def add_user(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Input Error", "Please provide both username and password.")
            return

        success, message = self.auth.add_user(username, password)
        if success:
            QMessageBox.information(self, "Success", message)
            self.username_input.clear()
            self.password_input.clear()
            self.refresh_data()
        else:
            QMessageBox.warning(self, "Error", message)
