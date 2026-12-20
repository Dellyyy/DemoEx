import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QFont

from users_ui import Ui_CatalogPage
from db import DB_PATH, ROLE_ADMIN, ROLE_DELETED


class UsersPage(QWidget, Ui_CatalogPage):
    edit_requested = Signal(object)

    def __init__(self, main_window=None, role_id: int = 0, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.role_id = role_id
        self._all_rows = []

        self.setupUi(self)
        self.setWindowTitle("Пользователи")
        self.lblPageTitle.setText("Пользователи")

        self.add_request_btn.setText("Добавить пользователя")
        self.add_request_btn.clicked.connect(
            lambda: self.edit_requested.emit(None))
        self.search_le.textChanged.connect(self._apply_filters)
        self.deleted_cb.stateChanged.connect(self._apply_filters)

        self.reload()

    def _load_users(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT u.id_users, u.full_name, u.login, u.pass, "
                "u.role_id, r.name_roles "
                "FROM users u LEFT JOIN roles r ON r.id_roles = u.role_id "
                "ORDER BY u.id_users"
            )
            rows = cur.fetchall()
            conn.close()
            return rows
        except sqlite3.Error:
            return []

    def reload(self):
        self._all_rows = self._load_users()
        self._apply_filters()

    def _apply_filters(self):
        show_deleted = self.deleted_cb.isChecked()
        rows = [
            r for r in self._all_rows
            if (r[4] == ROLE_DELETED) == show_deleted
        ]
        text = self.search_le.text().strip().lower()
        if text:
            rows = [
                r for r in rows
                if text in " ".join(str(x).lower() for x in r if x)
            ]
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
        card.setMinimumHeight(140)
        card.setMaximumHeight(140)
        card.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)
        h = QHBoxLayout(card)

        text_frame = QFrame(card)
        v = QVBoxLayout(text_frame)

        title = QLabel(text_frame)
        title.setObjectName("itemTitle")
        f = QFont()
        f.setBold(True)
        title.setFont(f)
        v.addWidget(title)

        for name in ("itemRole", "itemLogin", "itemPassword"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)
        return card

    def _fill_card(self, card: QFrame, row):
        uid, fio, login, password, role_id, role_name = row
        card.findChild(QLabel, "itemTitle").setText(f"ФИО: {fio}")
        card.findChild(QLabel, "itemRole").setText(f"Роль: {role_name or ''}")
        card.findChild(QLabel, "itemLogin").setText(f"Логин: {login}")
        card.findChild(QLabel, "itemPassword").setText(f"Пароль: {password}")

        if role_id == ROLE_DELETED:
            card.setStyleSheet("background-color:#EF9A9A;")
        else:
            card.setStyleSheet("")

        card.setProperty("user_id", uid)
        if self.role_id == ROLE_ADMIN:
            card.mouseDoubleClickEvent = (
                lambda event, c=card: self._card_double_click(event, c))

    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        uid = card.property("user_id")
        if uid is not None:
            self.edit_requested.emit(uid)