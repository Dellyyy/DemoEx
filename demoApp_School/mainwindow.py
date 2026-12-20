import os

from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt

from mainwindow_ui import Ui_MainWindow
from auth import AuthPage
from requests import RequestsPage
from completed import CompletedPage
from form_request import RequestForm
from users import UsersPage
from form_user import UserForm
from restore_user import RestoreUserForm
from db import DB_PATH, ROLE_ADMIN, ROLE_TECH, ROLE_TEACHER, ROLE_DELETED

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Гимназия №5 «Интеллект»")

        icon_path = os.path.join(BASE_DIR, "Icon.png")
        if os.path.isfile(icon_path):
            self.setWindowIcon(QIcon(icon_path))
            self.logo_lbl.setPixmap(QPixmap(icon_path))
            self.logo_lbl.setScaledContents(True)

        self.title_lbl.setText("Гимназия №5 «Интеллект»")
        self.fio_lbl.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.fio_lbl.setMinimumWidth(200)

        self.role_id = 0
        self.user_id = None
        self.user_fio = ""
        self.page_requests = None
        self.page_completed = None
        self.page_users = None

        self.page_auth = AuthPage(self)
        self.stackedWidget.addWidget(self.page_auth)
        self.stackedWidget.setCurrentWidget(self.page_auth)

        self.page_request = RequestForm(self)
        self.page_request.saved.connect(self._on_request_saved)
        self.page_request.back_requested.connect(self._on_request_back)
        self.stackedWidget.addWidget(self.page_request)

        self.page_user = UserForm(self)
        self.page_user.saved.connect(self._on_user_saved)
        self.page_user.back_requested.connect(self._on_user_back)
        self.stackedWidget.addWidget(self.page_user)

        self.page_restore_user = RestoreUserForm(self)
        self.page_restore_user.restored.connect(self._on_user_saved)
        self.page_restore_user.back_requested.connect(self._on_user_back)
        self.stackedWidget.addWidget(self.page_restore_user)

        self.page_auth.auth_success.connect(self.on_auth_success)
        self.logout_btn.clicked.connect(self.on_logout)
        self.requests_btn.clicked.connect(self.open_requests)
        self.completed_btn.clicked.connect(self.open_completed)
        self.users_btn.clicked.connect(self.open_users)

        self.update_header_visibility(logged_in=False, role_id=0, fio="")

    def on_auth_success(self, user_id: int, role_id: int, fio: str):
        self.user_id = user_id
        self.role_id = role_id
        self.user_fio = fio
        self.update_header_visibility(logged_in=True, role_id=role_id, fio=fio)
        if role_id == ROLE_TEACHER:
            self.open_create_request()
        else:
            self.open_requests()

    def on_logout(self):
        self.user_id = None
        self.role_id = 0
        self.user_fio = ""
        self.update_header_visibility(logged_in=False, role_id=0, fio="")
        self.page_auth.reset_form()
        self.stackedWidget.setCurrentWidget(self.page_auth)

    def open_requests(self):
        if self.role_id not in (ROLE_ADMIN, ROLE_TECH):
            return
        if self.page_requests is not None:
            self.stackedWidget.removeWidget(self.page_requests)
            self.page_requests.deleteLater()
        self.page_requests = RequestsPage(self, role_id=self.role_id)
        self.page_requests.edit_requested.connect(self.open_edit_request)
        self.stackedWidget.addWidget(self.page_requests)
        self.stackedWidget.setCurrentWidget(self.page_requests)

    def open_completed(self):
        if self.role_id not in (ROLE_ADMIN, ROLE_TECH):
            return
        if self.page_completed is not None:
            self.stackedWidget.removeWidget(self.page_completed)
            self.page_completed.deleteLater()
        self.page_completed = CompletedPage(self, role_id=self.role_id)
        self.page_completed.edit_requested.connect(self.open_edit_request)
        self.stackedWidget.addWidget(self.page_completed)
        self.stackedWidget.setCurrentWidget(self.page_completed)

    def open_users(self):
        if self.role_id != ROLE_ADMIN:
            return
        if self.page_users is not None:
            self.stackedWidget.removeWidget(self.page_users)
            self.page_users.deleteLater()
        self.page_users = UsersPage(self, role_id=self.role_id)
        self.page_users.edit_requested.connect(self.open_edit_user)
        self.stackedWidget.addWidget(self.page_users)
        self.stackedWidget.setCurrentWidget(self.page_users)

    def open_create_request(self):
        if self.role_id == ROLE_TEACHER:
            self.page_request.set_context(ROLE_TEACHER, self.user_id)
            self.page_request.reset_for_teacher()
            self.stackedWidget.setCurrentWidget(self.page_request)
        elif self.role_id == ROLE_ADMIN:
            self.page_request.set_context(ROLE_ADMIN, self.user_id)
            self.page_request.reset_for_admin()
            self.stackedWidget.setCurrentWidget(self.page_request)

    def open_edit_request(self, rid):
        if self.role_id != ROLE_ADMIN:
            return
        self.page_request.set_context(ROLE_ADMIN, self.user_id)
        if rid is None:
            self.page_request.reset_for_admin()
        else:
            self.page_request.load_for_edit(rid)
        self.stackedWidget.setCurrentWidget(self.page_request)

    def _on_request_saved(self):
        if self.role_id == ROLE_TEACHER:
            self.open_create_request()
        else:
            self.open_requests()

    def _on_request_back(self):
        if self.role_id == ROLE_TEACHER:
            self.on_logout()
        else:
            self.open_requests()

    # ------------------------------------------------------------------
    def open_edit_user(self, uid):
        if self.role_id != ROLE_ADMIN:
            return
        if uid is None:
            self.page_user.reset_for_add()
            self.stackedWidget.setCurrentWidget(self.page_user)
            return

        # Проверяем, удалён ли пользователь
        is_deleted = False
        try:
            import sqlite3
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT role_id FROM users WHERE id_users=?", (uid,))
            row = cur.fetchone()
            conn.close()
            is_deleted = bool(row and row[0] == ROLE_DELETED)
        except Exception:
            is_deleted = False

        if is_deleted:
            self.page_restore_user.load_for_restore(uid)
            self.stackedWidget.setCurrentWidget(self.page_restore_user)
        else:
            self.page_user.load_for_edit(uid)
            self.stackedWidget.setCurrentWidget(self.page_user)

    def _on_user_saved(self):
        if self.page_users is not None:
            self.page_users.reload()
            self.stackedWidget.setCurrentWidget(self.page_users)

    def _on_user_back(self):
        self.open_users()

    def update_header_visibility(self, logged_in: bool, role_id: int, fio: str):
        self.fio_lbl.setText(fio)
        self.fio_lbl.setVisible(logged_in and bool(fio))
        self.logout_btn.setVisible(logged_in)
        is_admin = logged_in and role_id == ROLE_ADMIN
        is_tech = logged_in and role_id == ROLE_TECH
        self.requests_btn.setVisible(is_admin or is_tech)
        self.completed_btn.setVisible(is_admin or is_tech)
        self.users_btn.setVisible(is_admin)