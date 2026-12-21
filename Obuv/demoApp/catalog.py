import os
import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QPixmap, QFont

from catalog_ui import Ui_CatalogPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "obuv.db")
MEDIA_DIR = os.path.join(BASE_DIR, "media")
PLACEHOLDER = os.path.join(MEDIA_DIR, "picture.png")

ROLE_ADMIN = 1
ROLE_MANAGER = 2


class CatalogPage(QWidget, Ui_CatalogPage):
    """Страница каталога. Дизайн — из catalog_ui.py (Ui_CatalogPage)."""

    edit_requested = Signal(object)  # id_goods или None (добавление)
    back_requested = Signal()

    def __init__(self, main_window=None, role_id: int = 0, parent=None):
        super().__init__(parent)

        self.main_window = main_window
        self.role_id = role_id
        self._suppliers = []
        self._all_rows = []

        self.setupUi(self)
        self.back_btn.clicked.connect(self.back_requested.emit) 
        self.setWindowTitle("Каталог товаров")

        # Кнопка «Добавить» — только администратор
        self.add_tovar_btn.setVisible(self.role_id == ROLE_ADMIN)
        self.add_tovar_btn.clicked.connect(self._on_add_clicked)

        # Фильтр/сортировка/поиск только для админа и менеджера
        can_filter = self.role_id in (ROLE_ADMIN, ROLE_MANAGER)

        self.search_le.setVisible(can_filter)
        self.sort_supplier_cb.setVisible(can_filter)
        self.sort_in_stock_cb.setVisible(can_filter)

        if can_filter:
            self.search_le.textChanged.connect(self._apply_filters)
            self.sort_supplier_cb.currentIndexChanged.connect(self._apply_filters)
            self.sort_in_stock_cb.currentIndexChanged.connect(self._apply_filters)
            self._init_filter_controls()
        else:
            self.search_le.blockSignals(True)
            self.sort_supplier_cb.blockSignals(True)
            self.sort_in_stock_cb.blockSignals(True)

        self.reload()

    # ------------------------------------------------------------------
    def _init_filter_controls(self):
        self.sort_supplier_cb.blockSignals(True)
        self.sort_supplier_cb.clear()
        self.sort_supplier_cb.addItem("Все поставщики", None)
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_suppliers, name_suppliers FROM suppliers ORDER BY name_suppliers"
            )
            self._suppliers = cur.fetchall()
            conn.close()
        except sqlite3.Error:
            self._suppliers = []
        for sid, sname in self._suppliers:
            self.sort_supplier_cb.addItem(sname, sid)
        self.sort_supplier_cb.blockSignals(False)

        self.sort_in_stock_cb.blockSignals(True)
        self.sort_in_stock_cb.clear()
        self.sort_in_stock_cb.addItem("Без сортировки", None)
        self.sort_in_stock_cb.addItem("По возрастанию", "asc")
        self.sort_in_stock_cb.addItem("По убыванию", "desc")
        self.sort_in_stock_cb.blockSignals(False)

    # ------------------------------------------------------------------
    def _load_goods(self):
        query = """
            SELECT g.id_goods, g.article, g.good_name, g.good_description,
                   g.price, g.current_discount, g.in_stock, g.photo,
                   c.name_categories, m.name_manufacturers,
                   s.name_suppliers, u.name_units
            FROM goods g
            LEFT JOIN categories c     ON c.id_categories = g.good_category_id
            LEFT JOIN manufacturers m  ON m.id_manufacturers = g.manufacturer_id
            LEFT JOIN suppliers s      ON s.id_suppliers = g.supplier_id
            LEFT JOIN units u          ON u.id_units = g.unit_id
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
    def reload(self):
        self._all_rows = self._load_goods()
        self._apply_filters()

    # ------------------------------------------------------------------
    def _apply_filters(self):
        rows = list(self._all_rows)

        if self.role_id in (ROLE_ADMIN, ROLE_MANAGER):
            text = self.search_le.text().strip().lower()
            supplier_id = self.sort_supplier_cb.currentData()
            sort_mode = self.sort_in_stock_cb.currentData()

            if supplier_id is not None:
                rows = [r for r in rows if self._supplier_id_of(r) == supplier_id]

            if text:
                def match(r):
                    haystack = " ".join(
                        str(x).lower()
                        for x in (r[1], r[2], r[3], r[8], r[9], r[10], r[11])
                        if x
                    )
                    return text in haystack
                rows = [r for r in rows if match(r)]

            if sort_mode == "asc":
                rows.sort(key=lambda r: r[6])
            elif sort_mode == "desc":
                rows.sort(key=lambda r: r[6], reverse=True)

        self._render(rows)

    # ------------------------------------------------------------------
    def _supplier_id_of(self, row):
        for sid, sname in self._suppliers:
            if sname == row[10]:
                return sid
        return None

    # ------------------------------------------------------------------
    def _clear_items(self):
        layout = self.scrollAreaWidgetContents.layout()
        if layout is None:
            return
        for i in reversed(range(layout.count())):
            item = layout.itemAt(i)
            w = item.widget() if item else None
            if w is not None and w is not self.itemCard:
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

        for row in rows:
            card = self._build_card()
            self._fill_card(card, row)
            layout.addWidget(card)

        if not rows:
            layout.addStretch(0)

    # ------------------------------------------------------------------
    def _build_card(self) -> QFrame:
        card = QFrame(self.scrollAreaWidgetContents)
        card.setObjectName("itemCard")
        card.setFrameShape(QFrame.Shape.Box)
        card.setFrameShadow(QFrame.Shadow.Raised)

        h = QHBoxLayout(card)

        photo = QLabel(card)
        photo.setObjectName("itemPhoto")
        photo.setMinimumSize(150, 150)
        photo.setMaximumSize(150, 150)
        photo.setFrameShape(QFrame.Shape.Box)
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo.setScaledContents(False)
        h.addWidget(photo)

        text_frame = QFrame(card)
        text_frame.setObjectName("itemTextFrame")
        text_frame.setFrameShape(QFrame.Shape.Box)
        text_frame.setFrameShadow(QFrame.Shadow.Plain)
        v = QVBoxLayout(text_frame)

        title = QLabel(text_frame)
        title.setObjectName("itemTitle")
        f = QFont()
        f.setBold(True)
        title.setFont(f)
        title.setWordWrap(True)
        v.addWidget(title)

        for name in ("itemDesc", "itemBrand", "itemSupplier",
                     "itemPrice", "itemUnit", "itemQuantity"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)

        disc = QLabel(card)
        disc.setObjectName("itemDiscount")
        disc.setFrameShape(QFrame.Shape.Box)
        disc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disc.setMinimumWidth(130)
        h.addWidget(disc)

        return card

    # ------------------------------------------------------------------
    def _fill_card(self, card: QFrame, row):
        (gid, article, name, desc, price, discount, in_stock,
         photo, category, manufacturer, supplier, unit) = row

        photo_lbl = card.findChild(QLabel, "itemPhoto")
        title_lbl = card.findChild(QLabel, "itemTitle")
        desc_lbl = card.findChild(QLabel, "itemDesc")
        brand_lbl = card.findChild(QLabel, "itemBrand")
        sup_lbl = card.findChild(QLabel, "itemSupplier")
        price_lbl = card.findChild(QLabel, "itemPrice")
        unit_lbl = card.findChild(QLabel, "itemUnit")
        qty_lbl = card.findChild(QLabel, "itemQuantity")
        disc_lbl = card.findChild(QLabel, "itemDiscount")

        img_path = self._resolve_photo(photo)
        pix = QPixmap(img_path)
        if pix.isNull():
            photo_lbl.setText("Нет фото")
        else:
            photo_lbl.setPixmap(
                pix.scaled(150, 150,
                           Qt.AspectRatioMode.KeepAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)
            )

        title_lbl.setText(f"{category or ''} | {name}")
        desc_lbl.setText(f"Описание товара: {desc}")
        brand_lbl.setText(f"Производитель: {manufacturer or ''}")
        sup_lbl.setText(f"Поставщик: {supplier or ''}")
        unit_lbl.setText(f"Единица измерения: {unit or ''}")
        qty_lbl.setText(f"Количество на складе: {in_stock}")

        price = float(price)
        discount = int(discount or 0)
        price_lbl.setTextFormat(Qt.TextFormat.RichText)
        if discount > 0:
            new_price = price - price * discount / 100.0
            price_lbl.setText(
                f"Цена: <span style='color:red; text-decoration:line-through;'>"
                f"{price:.2f}</span> "
                f"<span style='color:black;'>{new_price:.2f}</span>"
            )
        else:
            price_lbl.setText(f"Цена: {price:.2f}")

        disc_lbl.setText(f"Скидка: {discount}%")

        # Подсветка строк
        style = ""
        if in_stock == 0:
            style = "background-color: lightblue;"
        if discount > 15:
            style = "background-color: #2E8B57; color: white;"
        card.setStyleSheet(style)

        card.setProperty("goods_id", gid)
        card.mouseDoubleClickEvent = (
            lambda event, c=card: self._card_double_click(event, c)
        )

    # ------------------------------------------------------------------
    @staticmethod
    def _resolve_photo(photo):
        if photo:
            candidate = os.path.join(MEDIA_DIR, photo)
            if os.path.isfile(candidate):
                return candidate
        return PLACEHOLDER

    # ------------------------------------------------------------------
    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        gid = card.property("goods_id")
        if gid is not None:
            self.edit_requested.emit(gid)

    # ------------------------------------------------------------------
    def _on_add_clicked(self):
        self.edit_requested.emit(None)