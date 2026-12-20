import os
import sqlite3
from datetime import date

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QPushButton,
    QMessageBox, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QPixmap, QFont

from requests_ui import Ui_CatalogPage
from db import (
    DB_PATH, ROLE_ADMIN, ROLE_TECH,
    STATUS_NEW, STATUS_IN_WORK, STATUS_DONE, STATUS_WRITTEN_OFF,
    format_date,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
PLACEHOLDER = os.path.join(MEDIA_DIR, "picture.png")

BTN_GREEN = (
    "QPushButton{background-color:#66BB6A; color:white; border:none;"
    "border-radius:8px; padding:8px;}"
    "QPushButton:hover{background-color:#57A05B;}"
    "QPushButton:disabled{background-color:#B0BEC5; color:#ECEFF1;}"
)
BTN_RED = (
    "QPushButton{background-color:#EF5350; color:white; border:none;"
    "border-radius:8px; padding:8px;}"
    "QPushButton:hover{background-color:#E53935;}"
    "QPushButton:disabled{background-color:#B0BEC5; color:#ECEFF1;}"
)
BTN_ACCENT = (
    "QPushButton{background-color:#9575CD; color:white; border:none;"
    "border-radius:8px; padding:8px;}"
    "QPushButton:hover{background-color:#7E57C2;}"
    "QPushButton:disabled{background-color:#B0BEC5; color:#ECEFF1;}"
)


class RequestsPage(QWidget, Ui_CatalogPage):
    edit_requested = Signal(object)
    back_requested = Signal()

    def __init__(self, main_window=None, role_id: int = 0, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.role_id = role_id
        self._all_rows = []
        self._types = []

        self.setupUi(self)
        self.setWindowTitle("Актуальные заявки")
        self.lblPageTitle.setText("Актуальные заявки")

        can_manage = self.role_id in (ROLE_ADMIN, ROLE_TECH)

        self.search_le.setVisible(can_manage)
        self.sort_type_cb.setVisible(can_manage)
        self.sort_date_cb.setVisible(can_manage)
        self.not_in_work_cb.setVisible(can_manage)

        if can_manage:
            self._init_filter_controls()
            self.search_le.textChanged.connect(self._apply_filters)
            self.sort_type_cb.currentIndexChanged.connect(self._apply_filters)
            self.sort_date_cb.currentIndexChanged.connect(self._apply_filters)
            self.not_in_work_cb.stateChanged.connect(self._apply_filters)
        else:
            for w in (self.search_le, self.sort_type_cb,
                      self.sort_date_cb, self.not_in_work_cb):
                w.blockSignals(True)

        self.add_request_btn.setVisible(self.role_id == ROLE_ADMIN)
        self.add_request_btn.clicked.connect(
            lambda: self.edit_requested.emit(None))

        self.reload()

    # ------------------------------------------------------------------
    def _init_filter_controls(self):
        self.sort_type_cb.blockSignals(True)
        self.sort_type_cb.clear()
        self.sort_type_cb.addItem("Все типы", None)
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_equipment_types, name_equipment_types "
                "FROM equipment_types ORDER BY name_equipment_types")
            self._types = cur.fetchall()
            conn.close()
        except sqlite3.Error:
            self._types = []
        for tid, tname in self._types:
            self.sort_type_cb.addItem(tname, tid)
        self.sort_type_cb.blockSignals(False)

        self.sort_date_cb.blockSignals(True)
        self.sort_date_cb.clear()
        self.sort_date_cb.addItem("Без сортировки", None)
        self.sort_date_cb.addItem("Сначала новые", "desc")
        self.sort_date_cb.addItem("Сначала старые", "asc")
        self.sort_date_cb.blockSignals(False)

    # ------------------------------------------------------------------
    def _load_requests(self):
        query = """
            SELECT r.id_requests, r.request_number, r.description, r.photo,
                   r.creation_date, r.status_id,
                   et.name_equipment_types,
                   l.name_locations,
                   au.full_name, tu.full_name, cu.full_name,
                   r.taken_by_user_id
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
            cur.execute(query, (STATUS_NEW, STATUS_IN_WORK))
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
            if self.not_in_work_cb.isChecked():
                rows = [r for r in rows if r[5] == STATUS_NEW]
            tid = self.sort_type_cb.currentData()
            if tid is not None:
                rows = [r for r in rows if self._type_id_of(r) == tid]
            text = self.search_le.text().strip().lower()
            if text:
                rows = [
                    r for r in rows
                    if text in " ".join(
                        str(x).lower() for x in (r[6], r[7], r[2]) if x
                    )
                ]
            mode = self.sort_date_cb.currentData()
            if mode == "asc":
                rows.sort(key=lambda r: r[4] or "")
            elif mode == "desc":
                rows.sort(key=lambda r: r[4] or "", reverse=True)
        self._render(rows)

    def _type_id_of(self, row):
        for tid, tname in self._types:
            if tname == row[6]:
                return tid
        return None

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
            layout.addWidget(card, 0)
        layout.addStretch(0) if False else None

    # ------------------------------------------------------------------
    def _build_card(self) -> QFrame:
        card = QFrame(self.scrollAreaWidgetContents)
        card.setObjectName("itemCard")
        card.setFrameShape(QFrame.Shape.Box)
        card.setFrameShadow(QFrame.Shadow.Raised)
        card.setMinimumHeight(190)
        card.setMaximumHeight(190)
        card.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)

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

        for name in ("itemProblem", "itemLocation", "itemDate",
                     "itemStatus", "itemAuthor", "itemTakenBy"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)

        btn_box = QFrame(card)
        btn_box.setObjectName("itemButtonsFrame")
        bv = QVBoxLayout(btn_box)
        bv.setContentsMargins(0, 0, 0, 0)
        h.addWidget(btn_box)
        return card

    # ------------------------------------------------------------------
    def _fill_card(self, card: QFrame, row):
        (rid, number, desc, photo, created, status_id,
         type_name, loc_name, author_fio, taken_fio, completed_fio,
         taken_by_id) = row

        photo_lbl = card.findChild(QLabel, "itemPhoto")
        title_lbl = card.findChild(QLabel, "itemTitle")
        prob_lbl = card.findChild(QLabel, "itemProblem")
        loc_lbl = card.findChild(QLabel, "itemLocation")
        date_lbl = card.findChild(QLabel, "itemDate")
        status_lbl = card.findChild(QLabel, "itemStatus")
        author_lbl = card.findChild(QLabel, "itemAuthor")
        taken_lbl = card.findChild(QLabel, "itemTakenBy")

        pix = QPixmap(self._resolve_photo(photo))
        if pix.isNull():
            photo_lbl.setText("Нет фото")
        else:
            photo_lbl.setPixmap(
                pix.scaled(150, 150,
                           Qt.AspectRatioMode.KeepAspectRatio,
                           Qt.TransformationMode.SmoothTransformation))

        title_lbl.setText(f"{type_name or ''} | {loc_name or ''}")
        prob_lbl.setText(f"Описание проблемы: {desc}")
        loc_lbl.setText(f"Кабинет: {loc_name or ''}")
        date_lbl.setText(f"Дата создания: {format_date(created)}")
        status_text = "Не в работе" if status_id == STATUS_NEW else "В работе"
        status_lbl.setText(f"Статус: {status_text}")
        author_lbl.setText(f"Автор заявки: {author_fio or ''}")

        if taken_fio:
            taken_lbl.setText(f"В работу принял: {taken_fio}")
            taken_lbl.setVisible(True)
        else:
            taken_lbl.setVisible(False)

        if status_id == STATUS_IN_WORK:
            card.setStyleSheet("background-color:#FFD700;")
        else:
            card.setStyleSheet("")

        card.setProperty("request_id", rid)

        btn_box = card.findChild(QFrame, "itemButtonsFrame")
        if btn_box is None:
            return
        bv = btn_box.layout()
        # очищаем (на случай повторного заполнения)
        for i in reversed(range(bv.count())):
            it = bv.itemAt(i)
            w = it.widget() if it else None
            if w is not None:
                bv.removeWidget(w)
                w.deleteLater()

        if self.role_id == ROLE_ADMIN:
            self._build_admin_buttons(bv, rid, status_id)
        elif self.role_id == ROLE_TECH:
            self._build_tech_buttons(bv, rid, status_id, taken_by_id)

        if self.role_id == ROLE_ADMIN:
            card.mouseDoubleClickEvent = (
                lambda event, c=card: self._card_double_click(event, c))

    # ------------------------------------------------------------------
    def _build_tech_buttons(self, layout, rid, status_id, taken_by_id):
        uid = self._current_user_id()
        if status_id == STATUS_NEW:
            b = QPushButton("В работу")
            b.setStyleSheet(BTN_GREEN)
            b.clicked.connect(lambda _, r=rid: self._take_in_work(r))
            layout.addWidget(b)
            return
        # status == IN_WORK
        if taken_by_id != uid:
            # чужая заявка — кнопок нет
            return
        b_cancel = QPushButton("Отменить работу")
        b_cancel.setStyleSheet(BTN_ACCENT)
        b_cancel.clicked.connect(lambda _, r=rid: self._cancel_work(r))
        layout.addWidget(b_cancel)

        b_done = QPushButton("Завершить")
        b_done.setStyleSheet(BTN_GREEN)
        b_done.clicked.connect(lambda _, r=rid: self._mark_done(r))
        layout.addWidget(b_done)

        b_wo = QPushButton("Списать")
        b_wo.setStyleSheet(BTN_RED)
        b_wo.clicked.connect(lambda _, r=rid: self._mark_writeoff(r))
        layout.addWidget(b_wo)

    def _build_admin_buttons(self, layout, rid, status_id):
        if status_id == STATUS_NEW:
            b = QPushButton("В работу")
            b.setStyleSheet(BTN_GREEN)
            b.clicked.connect(lambda _, r=rid: self._take_in_work(r))
            layout.addWidget(b)
            return
        b_cancel = QPushButton("Отменить работу")
        b_cancel.setStyleSheet(BTN_ACCENT)
        b_cancel.clicked.connect(lambda _, r=rid: self._cancel_work(r))
        layout.addWidget(b_cancel)

        b_done = QPushButton("Завершить")
        b_done.setStyleSheet(BTN_GREEN)
        b_done.clicked.connect(lambda _, r=rid: self._mark_done(r))
        layout.addWidget(b_done)

        b_wo = QPushButton("Списать")
        b_wo.setStyleSheet(BTN_RED)
        b_wo.clicked.connect(lambda _, r=rid: self._mark_writeoff(r))
        layout.addWidget(b_wo)

    # ------------------------------------------------------------------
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

    def _has_in_work(self, user_id):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT 1 FROM requests WHERE taken_by_user_id=? AND status_id=?",
                (user_id, STATUS_IN_WORK))
            row = cur.fetchone()
            conn.close()
            return row is not None
        except sqlite3.Error:
            return False

    def _current_user_id(self):
        return getattr(self.main_window, "user_id", None)

    # ------------------------------------------------------------------
    def _take_in_work(self, rid):
        uid = self._current_user_id()
        if uid is None:
            return
        if self._has_in_work(uid):
            QMessageBox.warning(
                self, "Ограничение",
                "Вы можете взять в работу только 1 заявку. "
                "Завершите предыдущую, прежде чем брать новую.")
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE requests SET status_id=?, taken_by_user_id=? "
                "WHERE id_requests=?",
                (STATUS_IN_WORK, uid, rid))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.reload()

    def _cancel_work(self, rid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE requests SET status_id=?, taken_by_user_id=NULL "
                "WHERE id_requests=?",
                (STATUS_NEW, rid))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.reload()

    def _mark_done(self, rid):
        uid = self._current_user_id()
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE requests SET status_id=?, completion_date=?, "
                "completed_by_user_id=? WHERE id_requests=?",
                (STATUS_DONE, date.today().isoformat(), uid, rid))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.reload()

    def _mark_writeoff(self, rid):
        uid = self._current_user_id()
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE requests SET status_id=?, completion_date=?, "
                "completed_by_user_id=? WHERE id_requests=?",
                (STATUS_WRITTEN_OFF, date.today().isoformat(), uid, rid))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.reload()