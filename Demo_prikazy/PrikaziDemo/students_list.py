import os
import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QFont

from students_list_ui import Ui_StudentsListPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prikazy.db")

ROLE_ADMIN = 1
ROLE_CURATOR = 2


class StudentsPage(QWidget, Ui_StudentsListPage):
    """Страница «Студенты в приказе» (для куратора и администратора)."""

    edit_requested = Signal(object)
    back_requested = Signal()

    def __init__(self, main_window=None, role_id: int = 0,
                 user_id: int = 0, order_id: int = None, parent=None):
        super().__init__(parent)

        self.main_window = main_window
        self.role_id = role_id
        self.user_id = user_id
        self.order_id = order_id
        self._all_rows = []

        self.setupUi(self)
        self.setWindowTitle("Студенты в приказе")

        self.add_student_btn.setVisible(self.role_id == ROLE_ADMIN)
        self.add_student_btn.clicked.connect(lambda: self.edit_requested.emit(None))

        self.back_btn.clicked.connect(self.back_requested.emit)

        self.reload()

    # ------------------------------------------------------------------
    def reload(self):
        self._all_rows = self._load_rows()
        self._render(self._all_rows)

    # ------------------------------------------------------------------
    def _load_rows(self):
        query = """
            SELECT os.id_order_students, o.order_number, s.FIO,
                   os.reason, os.status,
                   g.name_groups, u.FIO
            FROM order_students os
            LEFT JOIN orders o   ON o.id_orders = os.order_id
            LEFT JOIN students s ON s.id_students = os.student_id
            LEFT JOIN groups g   ON g.id_groups = s.group_id
            LEFT JOIN users u    ON u.id_users = g.curator_id
        """
        params = []
        if self.order_id is not None:
            query += " WHERE os.order_id = ?"
            params.append(self.order_id)
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, params)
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
            if w is self.itemCard:
                continue
            layout.takeAt(i)
            if w is not None:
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
            layout.addWidget(card, 0, Qt.AlignmentFlag.AlignTop)

        layout.addStretch(1)

    # ------------------------------------------------------------------
    def _build_card(self) -> QFrame:
        card = QFrame(self.scrollAreaWidgetContents)
        card.setObjectName("itemCard")
        card.setFrameShape(QFrame.Shape.Box)
        card.setFrameShadow(QFrame.Shadow.Raised)
        card.setMinimumHeight(170)
        card.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Preferred,
        )

        h = QHBoxLayout(card)

        text_frame = QFrame(card)
        text_frame.setObjectName("itemTextFrame")
        text_frame.setFrameShape(QFrame.Shape.Box)
        text_frame.setFrameShadow(QFrame.Shadow.Plain)
        v = QVBoxLayout(text_frame)

        student = QLabel(text_frame)
        student.setObjectName("itemStudent")
        f = QFont()
        f.setBold(True)
        student.setFont(f)
        student.setWordWrap(True)
        v.addWidget(student)

        for name in ("itemGroup", "itemOrder", "itemReason", "itemStatus"):
            lbl = QLabel(text_frame)
            lbl.setObjectName(name)
            lbl.setWordWrap(True)
            v.addWidget(lbl)

        h.addWidget(text_frame)

        badge = QLabel(card)
        badge.setObjectName("itemStatusBadge")
        badge.setFrameShape(QFrame.Shape.Box)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setMinimumWidth(130)
        h.addWidget(badge)

        return card

    # ------------------------------------------------------------------
    def _fill_card(self, card: QFrame, row):
        os_id, order_number, fio, reason, status, group_name, curator_fio = row

        card.findChild(QLabel, "itemStudent").setText(f"{fio or ''}")
        card.findChild(QLabel, "itemGroup").setText(
            f"Группа: {group_name or '—'} "
            f"({curator_fio or 'куратор не назначен'})"
        )
        card.findChild(QLabel, "itemOrder").setText(
            f"Приказ: {order_number or ''}"
        )
        card.findChild(QLabel, "itemReason").setText(
            f"Основание: {reason or ''}"
        )
        card.findChild(QLabel, "itemStatus").setText(
            f"Статус: {status or ''}"
        )
        card.findChild(QLabel, "itemStatusBadge").setText(f"{status or ''}")

        if status == "Отменён":
            card.setStyleSheet("#itemCard { background-color: #FF6347; }")
        else:
            card.setStyleSheet("#itemCard { background-color: #FFD700; }")

        card.setProperty("order_student_id", os_id)
        card.mouseDoubleClickEvent = (
            lambda event, c=card: self._card_double_click(event, c)
        )

    # ------------------------------------------------------------------
    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        os_id = card.property("order_student_id")
        if os_id is not None:
            self.edit_requested.emit(os_id)