import os
import sqlite3

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import pyqtSignal as Signal

from auth_ui import Ui_auth_page

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "obuv.db")


class AuthPage(QWidget, Ui_auth_page):
    """Страница авторизации, встраиваемая в главное окно."""

    auth_success = Signal(int, int, str)  # (user_id, role_id, fio)
    guest_requested = Signal()

    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)

        self.main_window = main_window

        self.setupUi(self)
        self.setWindowTitle("Авторизация")

        self.login_le.setPlaceholderText("Логин")
        self.password_le.setPlaceholderText("Пароль")
        self.password_le.setEchoMode(self.password_le.EchoMode.Password)

        self.reset_form()

        self.try_to_auth_btn.clicked.connect(self.try_auth)
        self.login_le.returnPressed.connect(self.try_auth)
        self.password_le.returnPressed.connect(self.try_auth)
        self.guest_btn.clicked.connect(self.guest_requested.emit)

    # ------------------------------------------------------------------
    def reset_form(self):
        self.login_le.clear()
        self.password_le.clear()
        self._show_error("")

    # ------------------------------------------------------------------
    def try_auth(self):
        login = self.login_le.text().strip()
        password = self.password_le.text().strip()

        if not login or not password:
            self._show_error("Введите логин и пароль.")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_users, role_id, FIO FROM users WHERE login=? AND pass=?",
                (login, password),
            )
            user = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            self._show_error(f"Ошибка БД: {e}")
            return

        if user:
            user_id, role_id, fio = user
            self._show_success("Пользователь найден в базе данных")
            self.auth_success.emit(user_id, role_id, fio)
        else:
            self._show_error("Неверный логин или пароль. Повторите попытку.")

    # ------------------------------------------------------------------
    def _show_error(self, text: str):
        self.error_lbl.setStyleSheet("color: red;")
        self.error_lbl.setText(text)

    def _show_success(self, text: str):
        self.error_lbl.setStyleSheet("color: green;")
        self.error_lbl.setText(text)