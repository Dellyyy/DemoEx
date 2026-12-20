import os
import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QPixmap, QFont

from completed_ui import Ui_CatalogPage
from db import DB_PATH, ROLE_ADMIN, ROLE_TECH, STATUS_DONE, STATUS_WRITTEN_OFF, format_date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
PLACEHOLDER = os.path.join(MEDIA_DIR, "picture.png")


class CompletedPage(QWidget, Ui_CatalogPage):
    edit_requested = Signal(object)
    back_requested = Signal()

    def __init__(self, main_window=None, role_id: int = 0, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.role_id = role_id
        self._all_rows = []

        self.setupUi(self)
        self.setWindowTitle("Завершённые заявки")
        self.lblPageTitle.setText("Завершённые заявки")

        can_manage = self.role_id in (ROLE_ADMIN, ROLE_TECH)
        self.search_le.setVisible(can_manage)
        self.sort_date_cb.setVisible(can_manage)
        if can_manage:
            self.search_le.textChanged.connect(self._apply_filters)
            self.sort_date_cb.currentIndexChanged.connect(self._apply_filters)
            self._init_sort()
        else:
            self.search_le.blockSignals(True)
            self.sort_date_cb.blockSignals(True)

        self.reload()

    def _init_sort(self):
        self.sort_date_cb.blockSignals(True)
        self.sort_date_cb.clear()
        self.sort_date_cb.addItem("Без сортировки", None)
        self.sort_date_cb.addItem("Сначала новые", "desc")
        self.sort_date_cb.addItem("Сначала старые", "asc")
        self.sort_date_cb.blockSignals(False)

    def _load_requests(self):
        query = """
            SELECT r.id_requests, r.request_number, r.description, r.photo,
                   r.creation_date, r.completion_date, r.status_id,
                   et.name_equipment_types,
                   l.name_locations,
                   au.full_name, tu.full_name, cu.full_name
            FROM requests r
            LEFT JOIN equipment_types et ON et.id_equipment_types = r.equipment_type_id
            LEFT JOIN locations l        ON l.id_locations = r.location_id
            LEFT JOIN users au           ON au.id_users = r.author_user_id
            LEFT JOIN users tu           ON tu.id_users = r.taken_by_user_id
            LEFT JOIN users cu           ON cu.id_users = r.completed_by_user_id
            WHERE r.status_id IN (?, ?)
            ORDER BY r.id_requests
        """
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, (STATUS_DONE, STATUS_WRITTEN_OFF))
            rows = cur.fetchall()
            conn.close()
            return rows
        except sqlite3.Error:
            return []

    def reload(self):
        self._all_rows = self._load_requests()
        self._apply_filters()

    def _apply_filters(self):
        rows = list(self._all_rows)
        if self.role_id in (ROLE_ADMIN, ROLE_TECH):
            text = self.search_le.text().strip().lower()
            if text:
                rows = [
                    r for r in rows
                    if text in " ".join(
                        str(x).lower() for x in (r[7], r[8], r[2]) if x
                    )
                ]
            mode = self.sort_date_cb.currentData()
            if mode == "asc":
                rows.sort(key=lambda r: r[5] or "")
            elif mode == "desc":
                rows.sort(key=lambda r: r[5] or "", reverse=True)
        self._render(rows)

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

    def _build_card(self) -> QFrame:
        card = QFrame(self.scrollAreaWidgetContents)
        card.setObjectName("itemCard")
        card.setFrameShape(QFrame.Shape.Box)
        card.setFrameShadow(QFrame.Shadow.Raised)
        card.setMinimumHeight(200)
        card.setMaximumHeight(200)
        card.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)
        h = QHBoxLayout(card)

        photo = QLabel(card)
        photo.setObjectName("itemPhoto")
        photo.setMinimumSize(150, 150)
        photo.setMaximumSize(150, 150)
        photo.setFrameShape(QFrame.Shape.Box)
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h.addWidget(photo)

        text_frame = QFrame(card)
        v = QVBoxLayout(text_frame)
        title = QLabel(text_frame)
        title.setObjectName("itemTitle")
        f = QFont()
        f.setBold(True)
        title.setFont(f)
        title.setWordWrap(True)
        v.addWidget(title)

        for name in ("itemProblem", "itemLocation", "itemDate",
                     "itemCompletionDate", "itemStatus", "itemAuthor",
                     "itemTakenBy", "itemCompletedBy"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)
        return card

    def _fill_card(self, card: QFrame, row):
        (rid, number, desc, photo, created, completed, status_id,
         type_name, loc_name, author_fio, taken_fio, completed_fio) = row

        photo_lbl = card.findChild(QLabel, "itemPhoto")
        pix = QPixmap(self._resolve_photo(photo))
        if pix.isNull():
            photo_lbl.setText("Нет фото")
        else:
            photo_lbl.setPixmap(
                pix.scaled(150, 150,
                           Qt.AspectRatioMode.KeepAspectRatio,
                           Qt.TransformationMode.SmoothTransformation))

        card.findChild(QLabel, "itemTitle").setText(
            f"{type_name or ''} | {loc_name or ''}")
        card.findChild(QLabel, "itemProblem").setText(f"Описание проблемы: {desc}")
        card.findChild(QLabel, "itemLocation").setText(f"Кабинет: {loc_name or ''}")
        card.findChild(QLabel, "itemDate").setText(
            f"Дата создания: {format_date(created)}")
        card.findChild(QLabel, "itemCompletionDate").setText(
            f"Дата закрытия: {format_date(completed)}")

        status_text = "Готово" if status_id == STATUS_DONE else "Списано"
        card.findChild(QLabel, "itemStatus").setText(f"Статус: {status_text}")
        card.findChild(QLabel, "itemAuthor").setText(
            f"Автор заявки: {author_fio or ''}")
        card.findChild(QLabel, "itemTakenBy").setText(
            f"В работу принял: {taken_fio or '—'}")
        card.findChild(QLabel, "itemCompletedBy").setText(
            f"Заявку завершил: {completed_fio or '—'}")

        if status_id == STATUS_DONE:
            card.setStyleSheet("background-color:#C8E6C9;")
        else:
            card.setStyleSheet("background-color:#EF9A9A;")

        card.setProperty("request_id", rid)
        if self.role_id == ROLE_ADMIN:
            card.mouseDoubleClickEvent = (
                lambda event, c=card: self._card_double_click(event, c))

    @staticmethod
    def _resolve_photo(photo):
        if photo:
            candidate = os.path.join(MEDIA_DIR, photo)
            if os.path.isfile(candidate):
                return candidate
        return PLACEHOLDER

    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        rid = card.property("request_id")
        if rid is not None:
            self.edit_requested.emit(rid)