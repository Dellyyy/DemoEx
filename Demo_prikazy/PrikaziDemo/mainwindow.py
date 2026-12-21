import os
import sqlite3

from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt

from mainwindow_ui import Ui_MainWindow
from auth import AuthPage
from orders_list import OrdersPage
from form_prikaz import PrikazForm
from students_list import StudentsPage
from form_student import StudentForm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prikazy.db")

ROLE_ADMIN = 1
ROLE_CURATOR = 2
ROLE_GUEST = 3


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()

        self.setupUi(self)

        self.setWindowTitle("Управление приказами")
        self.title_lbl.setText("Управление приказами")

        icon_path = os.path.join(BASE_DIR, "Icon.png")
        if os.path.isfile(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.fio_lbl.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        self.fio_lbl.setMinimumWidth(200)

        logo_path = os.path.join(BASE_DIR, "Icon.png")
        if os.path.isfile(logo_path):
            self.logo_lbl.setPixmap(QPixmap(logo_path))
            self.logo_lbl.setScaledContents(True)

        self.role_id = 0
        self.user_id = 0
        self.user_fio = ""
        self._current_order_id = None
        self._current_order_number = ""
        self._prikaz_open = False
        self._student_open = False

        # Авторизация
        self.page_auth = AuthPage(self)
        self.stackedWidget.addWidget(self.page_auth)
        self.stackedWidget.setCurrentWidget(self.page_auth)

        # Форма приказа
        self.page_prikaz = PrikazForm(self)
        self.page_prikaz.saved.connect(self._on_prikaz_saved)
        self.page_prikaz.back_requested.connect(self._on_prikaz_back)
        self.stackedWidget.addWidget(self.page_prikaz)

        # Форма «студент в приказе»
        self.page_student = StudentForm(self)
        self.page_student.saved.connect(self._on_student_saved)
        self.page_student.back_requested.connect(self._on_student_back)
        self.stackedWidget.addWidget(self.page_student)

        self.page_orders = None
        self.page_students = None

        self.page_auth.auth_success.connect(self.on_auth_success)
        self.page_auth.guest_requested.connect(self.on_guest)
        self.logout_btn.clicked.connect(self.on_logout)
        self.orders_btn.clicked.connect(self.open_orders_list)

        self.update_header_visibility(logged_in=False, role_id=0, fio="")

    # ------------------------------------------------------------------
    def on_auth_success(self, user_id: int, role_id: int, fio: str):
        self.user_id = user_id
        self.role_id = role_id
        self.user_fio = fio
        self.update_header_visibility(True, role_id, fio)
        self.open_orders_list()

    def on_guest(self):
        self.user_id = 0
        self.role_id = ROLE_GUEST
        self.user_fio = ""
        self.update_header_visibility(False, ROLE_GUEST, "")
        self.open_orders_list()

    def on_logout(self):
        self.user_id = 0
        self.role_id = 0
        self.user_fio = ""
        self.update_header_visibility(False, 0, "")
        self.page_auth.reset_form()
        self.stackedWidget.setCurrentWidget(self.page_auth)

    # ------------------------------------------------------------------
    def open_orders_list(self):
        if self.page_orders is not None:
            self.stackedWidget.removeWidget(self.page_orders)
            self.page_orders.deleteLater()

        self.page_orders = OrdersPage(
            self,
            role_id=self.role_id,
            user_id=self.user_id,
            user_fio=self.user_fio,
        )
        self.page_orders.edit_requested.connect(self.open_prikaz_form)
        self.page_orders.students_requested.connect(self.open_students_page)
        self.page_orders.back_requested.connect(self.on_logout)

        self.stackedWidget.addWidget(self.page_orders)
        self.stackedWidget.setCurrentWidget(self.page_orders)

    # ------------------------------------------------------------------
    def open_students_page(self, order_id: int):
        if self.role_id not in (ROLE_ADMIN, ROLE_CURATOR):
            return

        self._current_order_id = order_id
        self._current_order_number = self._order_number(order_id)

        if self.page_students is not None:
            self.stackedWidget.removeWidget(self.page_students)
            self.page_students.deleteLater()

        self.page_students = StudentsPage(
            self,
            role_id=self.role_id,
            user_id=self.user_id,
            order_id=order_id,
        )
        self.page_students.edit_requested.connect(self.open_student_form)
        self.page_students.back_requested.connect(self._back_to_orders)

        self.stackedWidget.addWidget(self.page_students)
        self.stackedWidget.setCurrentWidget(self.page_students)

    def _back_to_orders(self):
        self.open_orders_list()

    # ------------------------------------------------------------------
    def _order_number(self, order_id: int) -> str:
        """Возвращает номер приказа по его id."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT order_number FROM orders WHERE id_orders=?",
                (order_id,),
            )
            row = cur.fetchone()
            conn.close()
            return row[0] if row else ""
        except sqlite3.Error:
            return ""

    # ------------------------------------------------------------------
    def open_prikaz_form(self, order_id):
        if self.role_id != ROLE_ADMIN:
            return
        if self._prikaz_open:
            self.stackedWidget.setCurrentWidget(self.page_prikaz)
            return
        self._prikaz_open = True

        if order_id is None:
            self.page_prikaz.reset_for_add()
        else:
            self.page_prikaz.load_for_edit(order_id)

        self.stackedWidget.setCurrentWidget(self.page_prikaz)

    def _on_prikaz_saved(self):
        self._prikaz_open = False
        self.open_orders_list()

    def _on_prikaz_back(self):
        self._prikaz_open = False
        self.open_orders_list()

    # ------------------------------------------------------------------
    def open_student_form(self, os_id):
        if self.role_id != ROLE_ADMIN:
            return
        if self._student_open:
            self.stackedWidget.setCurrentWidget(self.page_student)
            return
        self._student_open = True

        if os_id is None:
            # Добавление: приказ берём из текущей страницы студентов
            self.page_student.set_order(
                self._current_order_id, self._current_order_number
            )
            self.page_student.reset_for_add()
        else:
            # Редактирование: приказ подгрузится из записи в _load_record
            self.page_student.load_for_edit(os_id)

        self.stackedWidget.setCurrentWidget(self.page_student)

    def _on_student_saved(self):
        self._student_open = False
        self.open_students_page(self._current_order_id)

    def _on_student_back(self):
        self._student_open = False
        self.open_students_page(self._current_order_id)

    # ------------------------------------------------------------------
    def update_header_visibility(self, logged_in: bool, role_id: int, fio: str):
        self.fio_lbl.setText(fio)
        self.fio_lbl.setVisible(logged_in and bool(fio))

        self.logout_btn.setVisible(logged_in)
        self.orders_btn.setVisible(logged_in or not logged_in)