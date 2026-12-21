import os
import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QFont

from order_ui import Ui_CatalogPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "obuv.db")

ROLE_ADMIN = 1


class OrderPage(QWidget, Ui_CatalogPage):
    """Страница списка заказов (только для менеджера и администратора)."""

    edit_requested = Signal(object)  # id_orders или None

    def __init__(self, main_window=None, role_id: int = 0, parent=None):
        super().__init__(parent)

        self.main_window = main_window
        self.role_id = role_id
        self._all_rows = []

        self.setupUi(self)
        self.setWindowTitle("Заказы")

        # Кнопка «Добавить заказ» — только администратор
        self.add_order_btn.setVisible(self.role_id == ROLE_ADMIN)
        self.add_order_btn.clicked.connect(lambda: self.edit_requested.emit(None))

        # Кнопка «Назад» — вернуться в каталог
        self.pushButton.setText("Назад")
        self.pushButton.clicked.connect(self._on_back)

        self.reload()

    # ------------------------------------------------------------------
    def _on_back(self):
        if self.main_window is not None:
            self.main_window.open_catalog()

    # ------------------------------------------------------------------
    def reload(self):
        self._all_rows = self._load_orders()
        self._render(self._all_rows)

    # ------------------------------------------------------------------
    def _load_orders(self):
        query = """
            SELECT o.id_orders, o.article, o.order_creation_date, o.delivery_date,
                   p.pickup_point_address,
                   st.name_order_statuses
            FROM orders o
            LEFT JOIN pickup_points p ON p.id_pickup_points = o.pickup_point_address_id
            LEFT JOIN order_statuses st ON st.id_order_statuses = o.status_order_id
        """
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query)
            rows = cur.fetchall()
            conn.close()
            return rows
        except sqlite3.Error:
            return []

    # ------------------------------------------------------------------
    def _clear_items(self):
        layout = self.scrollAreaWidgetContents.layout()
        if layout is None:
            return
        for i in reversed(range(layout.count())):
            item = layout.itemAt(i)
            w = item.widget() if item else None
            if w is not None and w not in (self.itemCard,
                                           self.add_order_btn,
                                           self.pushButton):
                layout.removeWidget(w)
                w.setParent(None)
                w.deleteLater()

    # ------------------------------------------------------------------
    def _render(self, rows):
        self._clear_items()
        layout = self.scrollAreaWidgetContents.layout()
        if layout is None:
            return

        self.itemCard.setVisible(False)

        # Карточки вставляем перед кнопками
        index = layout.indexOf(self.add_order_btn)
        for row in rows:
            card = self._build_card()
            self._fill_card(card, row)
            layout.insertWidget(index, card)
            index += 1

    # ------------------------------------------------------------------
    def _build_card(self) -> QFrame:
        card = QFrame(self.scrollAreaWidgetContents)
        card.setObjectName("itemCard")
        card.setFrameShape(QFrame.Shape.Box)
        card.setFrameShadow(QFrame.Shadow.Raised)

        h = QHBoxLayout(card)

        text_frame = QFrame(card)
        text_frame.setObjectName("itemTextFrame")
        text_frame.setFrameShape(QFrame.Shape.Box)
        text_frame.setFrameShadow(QFrame.Shadow.Plain)
        v = QVBoxLayout(text_frame)

        article = QLabel(text_frame)
        article.setObjectName("article_order")
        f = QFont()
        f.setBold(True)
        article.setFont(f)
        article.setWordWrap(True)
        v.addWidget(article)

        for name in ("Order_status", "pickup_point_address", "date_order"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)

        delivery = QLabel(card)
        delivery.setObjectName("itemDeliveryDate")
        delivery.setFrameShape(QFrame.Shape.Box)
        delivery.setAlignment(Qt.AlignmentFlag.AlignCenter)
        delivery.setMinimumWidth(130)
        h.addWidget(delivery)

        return card

    # ------------------------------------------------------------------
    def _fill_card(self, card: QFrame, row):
        (oid, article, created, delivery, addr, status) = row

        card.findChild(QLabel, "article_order").setText(f"Артикул заказа: {article}")
        card.findChild(QLabel, "Order_status").setText(f"Статус заказа: {status or ''}")
        card.findChild(QLabel, "pickup_point_address").setText(
            f"Адрес пункта выдачи: {addr or ''}"
        )
        card.findChild(QLabel, "date_order").setText(
            f"Дата заказа: {created or ''}"
        )
        card.findChild(QLabel, "itemDeliveryDate").setText(
            f"Дата выдачи:\n{delivery or ''}"
        )

        card.setProperty("order_id", oid)
        card.mouseDoubleClickEvent = (
            lambda event, c=card: self._card_double_click(event, c)
        )

    # ------------------------------------------------------------------
    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        oid = card.property("order_id")
        if oid is not None:
            self.edit_requested.emit(oid)