from dataclasses import dataclass

from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from config import APP_TITLE, COLOR_ACCENT, COLOR_SECOND, COLOR_WHITE
from db import get_connection
from utils.messages import show_error, show_warning


@dataclass
class UserInfo:
    user_id: int | None
    full_name: str
    role_name: str


class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.user_data = None

        self.setWindowTitle("Вход")
        self.setMinimumWidth(420)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_WHITE};
                color: #000000;
            }}

            QLabel {{
                color: #000000;
            }}

            QLineEdit {{
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #999999;
                padding: 5px;
            }}

            QPushButton {{
                color: #000000;
                padding: 6px;
                border: 1px solid #777777;
            }}
        """)

        root_layout = QVBoxLayout(self)

        title_label = QLabel(APP_TITLE)
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #000000;")
        root_layout.addWidget(title_label)

        form_layout = QFormLayout()

        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Введите логин")

        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Введите пароль")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)

        form_layout.addRow("Логин:", self.login_edit)
        form_layout.addRow("Пароль:", self.password_edit)

        root_layout.addLayout(form_layout)

        buttons_layout = QHBoxLayout()

        self.login_button = QPushButton("Войти")
        self.guest_button = QPushButton("Войти как гость")

        self.login_button.setStyleSheet(
            f"background-color: {COLOR_ACCENT}; color: #000000; padding: 6px;"
        )
        self.guest_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000; padding: 6px;"
        )

        self.login_button.clicked.connect(self.login_click)
        self.guest_button.clicked.connect(self.guest_click)

        buttons_layout.addWidget(self.login_button)
        buttons_layout.addWidget(self.guest_button)

        root_layout.addLayout(buttons_layout)

    def login_click(self):
        login = self.login_edit.text().strip()
        password = self.password_edit.text().strip()

        if not login or not password:
            show_warning(self, "Введите логин и пароль.")
            return

        try:
            user = self.auth_user(login, password)
        except Exception as ex:
            show_error(self, f"Ошибка подключения к базе данных:\n{ex}")
            return

        if user is None:
            show_error(self, "Неверный логин или пароль.")
            return

        self.user_data = user
        self.accept()

    def guest_click(self):
        self.user_data = UserInfo(
            user_id=None,
            full_name="Гость",
            role_name="Гость",
        )
        self.accept()

    def auth_user(self, login: str, password: str):
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    u.user_id,
                    u.full_name,
                    r.role_name
                FROM users u
                JOIN roles r ON r.role_id = u.role_id
                WHERE u.login = %s
                  AND u.password_plain = %s
                """,
                (login, password),
            )

            row = cur.fetchone()

            if row is None:
                return None

            return UserInfo(
                user_id=row["user_id"],
                full_name=row["full_name"],
                role_name=row["role_name"],
            )

        finally:
            conn.close()