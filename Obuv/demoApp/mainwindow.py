import os

from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtGui import QPixmap, QIcon

from mainwindow_ui import Ui_MainWindow
from auth import AuthPage
from catalog import CatalogPage
from form_tovar import TovarForm
from form_zakazov import ZakazForm
from order import OrderPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Роли из БД (roles)
ROLE_ADMIN = 1
ROLE_MANAGER = 2
ROLE_CLIENT = 3


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()

        self.setupUi(self)


        # Заголовок окна соответствует назначению
        self.setWindowTitle("ООО «Обувь»")

        # Иконка окна (если реализуемо в рамках платформы)
        icon_path = os.path.join(BASE_DIR, "Icon.png")
        if os.path.isfile(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Кириллица в названии компании
        self.title_lbl.setText("ООО «Обувь»")

        # Выравнивание ФИО в правом верхнем углу
        from PyQt6.QtCore import Qt
        self.fio_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.fio_lbl.setMinimumWidth(200)

        # Логотип
        logo_path = os.path.join(BASE_DIR, "Icon.png")
        if os.path.isfile(logo_path):
            self.logo_lbl.setPixmap(QPixmap(logo_path))
            self.logo_lbl.setScaledContents(True)

        self.role_id = 0
        self.user_fio = ""
        self.page_catalog = None
        self.page_orders = None
        self._tovar_open = False

        # Страница авторизации
        self.page_auth = AuthPage(self)
        self.stackedWidget.addWidget(self.page_auth)
        self.stackedWidget.setCurrentWidget(self.page_auth)

        # Страница редактора товара (создаётся один раз — невозможно открыть более одного окна)
        self.page_tovar = TovarForm(self)
        self.page_tovar.saved.connect(self._on_tovar_saved)
        self.page_tovar.back_requested.connect(self._on_tovar_back)
        self.stackedWidget.addWidget(self.page_tovar)

        # Страница редактора заказа
        self.page_zakaz = ZakazForm(self)
        self.page_zakaz.saved.connect(self._on_zakaz_saved)
        self.page_zakaz.back_requested.connect(self._on_zakaz_back)
        self.stackedWidget.addWidget(self.page_zakaz)

        # Сигналы
        self.page_auth.auth_success.connect(self.on_auth_success)
        self.page_auth.guest_requested.connect(self.on_guest)
        self.logout_btn.clicked.connect(self.on_logout)
        self.catalog_btn.clicked.connect(self.open_catalog)
        self.orders_btn.clicked.connect(self.open_orders)

        self.update_header_visibility(logged_in=False, role_id=0, fio="")

    # ------------------------------------------------------------------
    def on_auth_success(self, user_id: int, role_id: int, fio: str):
        self.role_id = role_id
        self.user_fio = fio
        self.update_header_visibility(logged_in=True, role_id=role_id, fio=fio)
        self.open_catalog()

    def on_guest(self):
        self.role_id = 0
        self.user_fio = ""
        self.update_header_visibility(logged_in=False, role_id=0, fio="")
        self.open_catalog()

    def on_logout(self):
        self.role_id = 0
        self.user_fio = ""
        self.update_header_visibility(logged_in=False, role_id=0, fio="")
        self.page_auth.reset_form()
        self.stackedWidget.setCurrentWidget(self.page_auth)

    # ------------------------------------------------------------------
    def open_catalog(self):
        if self.page_catalog is not None:
            self.stackedWidget.removeWidget(self.page_catalog)
            self.page_catalog.deleteLater()

        self.page_catalog = CatalogPage(self, role_id=self.role_id)
        self.page_catalog.edit_requested.connect(self.open_tovar_form)
        self.page_catalog.back_requested.connect(self.on_logout)
        self.stackedWidget.addWidget(self.page_catalog)
        self.stackedWidget.setCurrentWidget(self.page_catalog)

    def open_orders(self):
        if self.role_id not in (ROLE_ADMIN, ROLE_MANAGER):
            return

        if self.page_orders is not None:
            self.stackedWidget.removeWidget(self.page_orders)
            self.page_orders.deleteLater()

        self.page_orders = OrderPage(self, role_id=self.role_id)
        self.page_orders.edit_requested.connect(self.open_zakaz_form)
        self.stackedWidget.addWidget(self.page_orders)
        self.stackedWidget.setCurrentWidget(self.page_orders)

    # ------------------------------------------------------------------
    def open_tovar_form(self, goods_id):
        if self.role_id != ROLE_ADMIN:
            return
        # Невозможность открыть более одного окна редактирования
        if self._tovar_open:
            self.stackedWidget.setCurrentWidget(self.page_tovar)
            return
        self._tovar_open = True

        if goods_id is None:
            self.page_tovar.reset_for_add()
        else:
            self.page_tovar.load_for_edit(goods_id)

        self.stackedWidget.setCurrentWidget(self.page_tovar)

    def _on_tovar_saved(self):
        self._tovar_open = False
        if self.page_catalog is not None:
            self.page_catalog.reload()
            self.stackedWidget.setCurrentWidget(self.page_catalog)

    def _on_tovar_back(self):
        self._tovar_open = False
        if self.page_catalog is not None:
            self.page_catalog.reload()
            self.stackedWidget.setCurrentWidget(self.page_catalog)

    # ------------------------------------------------------------------
    def open_zakaz_form(self, order_id):
        if self.role_id != ROLE_ADMIN:
            return

        if order_id is None:
            self.page_zakaz.reset_for_add()
        else:
            self.page_zakaz.load_for_edit(order_id)

        self.stackedWidget.setCurrentWidget(self.page_zakaz)

    def _on_zakaz_saved(self):
        if self.page_orders is not None:
            self.page_orders.reload()
            self.stackedWidget.setCurrentWidget(self.page_orders)

    def _on_zakaz_back(self):
        if self.page_orders is not None:
            self.page_orders.reload()
            self.stackedWidget.setCurrentWidget(self.page_orders)

    # ------------------------------------------------------------------
    def update_header_visibility(self, logged_in: bool, role_id: int, fio: str):
        self.fio_lbl.setText(fio)
        self.fio_lbl.setVisible(logged_in and bool(fio))

        self.logout_btn.setVisible(logged_in)
        self.catalog_btn.setVisible(logged_in or not logged_in)
        self.orders_btn.setVisible(logged_in and role_id in (ROLE_ADMIN, ROLE_MANAGER))