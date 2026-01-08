"""Login page"""

import hashlib
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from database.queries import QueryManager


# Styles
INPUT_STYLE = """
    QLineEdit {
        background-color: #252542;
        color: #ffffff;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 14px;
    }
    QLineEdit:focus {
        border-color: #e10600;
    }
    QLineEdit::placeholder {
        color: #666;
    }
"""

PRIMARY_BTN_STYLE = """
    QPushButton {
        background-color: #e10600;
        color: #ffffff;
        border: none;
        border-radius: 8px;
        padding: 14px 24px;
        font-size: 14px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #ff1a1a;
    }
    QPushButton:pressed {
        background-color: #b80500;
    }
"""

SECONDARY_BTN_STYLE = """
    QPushButton {
        background-color: transparent;
        color: #888;
        border: 1px solid #2a2a4a;
        border-radius: 8px;
        padding: 14px 24px;
        font-size: 14px;
    }
    QPushButton:hover {
        border-color: #e10600;
        color: #ffffff;
    }
"""

LINK_BTN_STYLE = """
    QPushButton {
        background-color: transparent;
        color: #e10600;
        border: none;
        padding: 8px;
        font-size: 13px;
    }
    QPushButton:hover {
        color: #ff1a1a;
        text-decoration: underline;
    }
"""


def hash_password(password: str) -> str:
    """Simple password hashing using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


class LoginView(QWidget):
    """Login page with authentication options."""

    login_successful = pyqtSignal(dict)  # Emits user data on successful login
    guest_access = pyqtSignal()  # Emits when guest access is selected

    def __init__(self):
        super().__init__()
        self.qm = QueryManager()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Center container
        center_container = QWidget()
        center_layout = QVBoxLayout(center_container)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Card frame
        card = QFrame()
        card.setFixedWidth(400)
        card.setStyleSheet("""
            QFrame {
                background-color: #1a1a2e;
                border-radius: 16px;
                border: 1px solid #2a2a4a;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(20)

        # Logo/Title
        logo = QLabel("F1 Stats")
        logo.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        logo.setStyleSheet("color: #e10600; border: none;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(logo)

        subtitle = QLabel("Formula 1 Statistics")
        subtitle.setStyleSheet("color: #888; font-size: 14px; border: none;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(20)

        # Stacked widget for login/signup forms
        self.form_stack = QStackedWidget()
        self.form_stack.setStyleSheet("background: transparent; border: none;")

        # Login form
        login_form = self._create_login_form()
        self.form_stack.addWidget(login_form)

        # Sign up form
        signup_form = self._create_signup_form()
        self.form_stack.addWidget(signup_form)

        card_layout.addWidget(self.form_stack)

        # Guest access button
        card_layout.addSpacing(10)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #2a2a4a; border: none;")
        separator.setFixedHeight(1)
        card_layout.addWidget(separator)

        card_layout.addSpacing(10)

        guest_btn = QPushButton("Continue as Guest")
        guest_btn.setStyleSheet(SECONDARY_BTN_STYLE)
        guest_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        guest_btn.clicked.connect(self._on_guest_clicked)
        card_layout.addWidget(guest_btn)

        center_layout.addWidget(card)
        layout.addWidget(center_container)

    def _create_login_form(self) -> QWidget:
        """Create the login form."""
        form = QWidget()
        form.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # Username/Email input
        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("Username or Email")
        self.login_username.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.login_username)

        # Password input
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Password")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.setStyleSheet(INPUT_STYLE)
        self.login_password.returnPressed.connect(self._on_login_clicked)
        layout.addWidget(self.login_password)

        # Error label
        self.login_error = QLabel()
        self.login_error.setStyleSheet("color: #e10600; font-size: 12px; border: none;")
        self.login_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.login_error.setVisible(False)
        layout.addWidget(self.login_error)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.setStyleSheet(PRIMARY_BTN_STYLE)
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        login_btn.clicked.connect(self._on_login_clicked)
        layout.addWidget(login_btn)

        # Switch to signup
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Don't have an account?")
        switch_label.setStyleSheet("color: #888; font-size: 13px; border: none;")
        switch_layout.addWidget(switch_label)

        switch_btn = QPushButton("Sign Up")
        switch_btn.setStyleSheet(LINK_BTN_STYLE)
        switch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self._switch_form(1))
        switch_layout.addWidget(switch_btn)

        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return form

    def _create_signup_form(self) -> QWidget:
        """Create the sign up form."""
        form = QWidget()
        form.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # Username input
        self.signup_username = QLineEdit()
        self.signup_username.setPlaceholderText("Username")
        self.signup_username.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_username)

        # Email input
        self.signup_email = QLineEdit()
        self.signup_email.setPlaceholderText("Email")
        self.signup_email.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_email)

        # Password input
        self.signup_password = QLineEdit()
        self.signup_password.setPlaceholderText("Password")
        self.signup_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.signup_password.setStyleSheet(INPUT_STYLE)
        layout.addWidget(self.signup_password)

        # Confirm password input
        self.signup_confirm = QLineEdit()
        self.signup_confirm.setPlaceholderText("Confirm Password")
        self.signup_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.signup_confirm.setStyleSheet(INPUT_STYLE)
        self.signup_confirm.returnPressed.connect(self._on_signup_clicked)
        layout.addWidget(self.signup_confirm)

        # Error label
        self.signup_error = QLabel()
        self.signup_error.setStyleSheet("color: #e10600; font-size: 12px; border: none;")
        self.signup_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.signup_error.setVisible(False)
        layout.addWidget(self.signup_error)

        # Sign up button
        signup_btn = QPushButton("Create Account")
        signup_btn.setStyleSheet(PRIMARY_BTN_STYLE)
        signup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        signup_btn.clicked.connect(self._on_signup_clicked)
        layout.addWidget(signup_btn)

        # Switch to login
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Already have an account?")
        switch_label.setStyleSheet("color: #888; font-size: 13px; border: none;")
        switch_layout.addWidget(switch_label)

        switch_btn = QPushButton("Login")
        switch_btn.setStyleSheet(LINK_BTN_STYLE)
        switch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        switch_btn.clicked.connect(lambda: self._switch_form(0))
        switch_layout.addWidget(switch_btn)

        switch_layout.addStretch()
        layout.addLayout(switch_layout)

        return form

    def _switch_form(self, index: int):
        """Switch between login and signup forms."""
        self.form_stack.setCurrentIndex(index)
        # Clear errors and fields
        self.login_error.setVisible(False)
        self.signup_error.setVisible(False)
        self.login_username.clear()
        self.login_password.clear()
        self.signup_username.clear()
        self.signup_email.clear()
        self.signup_password.clear()
        self.signup_confirm.clear()

    def _on_login_clicked(self):
        """Handle login button click."""
        username = self.login_username.text().strip()
        password = self.login_password.text()

        # Validate inputs
        if not username or not password:
            self._show_login_error("Please enter username and password")
            return

        # Check credentials
        user = self.qm.authenticate_user(username, hash_password(password))

        if user:
            self.login_successful.emit(user)
        else:
            self._show_login_error("Invalid username or password")

    def _on_signup_clicked(self):
        """Handle sign up button click."""
        username = self.signup_username.text().strip()
        email = self.signup_email.text().strip()
        password = self.signup_password.text()
        confirm = self.signup_confirm.text()

        # Validate inputs
        if not username or not email or not password:
            self._show_signup_error("Please fill in all fields")
            return

        if len(username) < 3:
            self._show_signup_error("Username must be at least 3 characters")
            return

        if '@' not in email or '.' not in email:
            self._show_signup_error("Please enter a valid email address")
            return

        if len(password) < 4:
            self._show_signup_error("Password must be at least 4 characters")
            return

        if password != confirm:
            self._show_signup_error("Passwords do not match")
            return

        # Check if username exists
        existing = self.qm.get_user_by_username(username)
        if existing:
            self._show_signup_error("Username already exists")
            return

        # Check if email exists
        existing_email = self.qm.get_user_by_email(email)
        if existing_email:
            self._show_signup_error("Email already registered")
            return

        # Create user
        try:
            user_id = self.qm.create_user(username, hash_password(password), email)
            if user_id:
                user = {
                    'user_id': user_id,
                    'username': username,
                    'email': email
                }
                self.login_successful.emit(user)
            else:
                self._show_signup_error("Failed to create account")
        except Exception as e:
            self._show_signup_error("Failed to create account")

    def _on_guest_clicked(self):
        """Handle guest access button click."""
        self.guest_access.emit()

    def _show_login_error(self, message: str):
        """Show error message on login form."""
        self.login_error.setText(message)
        self.login_error.setVisible(True)

    def _show_signup_error(self, message: str):
        """Show error message on signup form."""
        self.signup_error.setText(message)
        self.signup_error.setVisible(True)
