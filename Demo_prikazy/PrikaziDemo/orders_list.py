import os
import sqlite3
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QPushButton,
    QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QFont

from orders_list_ui import Ui_OrdersListPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prikazy.db")

ROLE_ADMIN = 1
ROLE_CURATOR = 2
ROLE_GUEST = 3

STATUS_DRAFT = 1
STATUS_SIGNED = 2
STATUS_CANCELLED = 3
STATUS_ARCHIVE = 4


class OrdersPage(QWidget, Ui_OrdersListPage):
    """Страница списка приказов."""

    edit_requested = Signal(object)
    students_requested = Signal(int)
    back_requested = Signal()

    def __init__(self, main_window=None, role_id: int = 0,
                 user_id: int = 0, user_fio: str = "", parent=None):
        super().__init__(parent)

        self.main_window = main_window
        self.role_id = role_id
        self.user_id = user_id
        self.user_fio = user_fio
        self._all_rows = []
        self._order_types = []

        self.setupUi(self)
        self.setWindowTitle("Приказы")

        self.back_btn.clicked.connect(self.back_requested.emit)

        self.add_order_btn.setVisible(self.role_id == ROLE_ADMIN)
        self.add_order_btn.clicked.connect(self._on_add_clicked)

        can_filter = self.role_id in (ROLE_ADMIN, ROLE_CURATOR)

        self.search_le.setVisible(can_filter)
        self.type_filter_cb.setVisible(can_filter)
        self.date_sort_cb.setVisible(can_filter)

        if can_filter:
            self.search_le.textChanged.connect(self._apply_filters)
            self.type_filter_cb.currentIndexChanged.connect(self._apply_filters)
            self.date_sort_cb.currentIndexChanged.connect(self._apply_filters)
            self._init_filter_controls()
        else:
            self.search_le.blockSignals(True)
            self.type_filter_cb.blockSignals(True)
            self.date_sort_cb.blockSignals(True)

        self.reload()

    # ------------------------------------------------------------------
    def _init_filter_controls(self):
        self.type_filter_cb.blockSignals(True)
        self.type_filter_cb.clear()
        self.type_filter_cb.addItem("Все типы", None)
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_order_types, name_order_types FROM order_types "
                "ORDER BY id_order_types"
            )
            self._order_types = cur.fetchall()
            conn.close()
        except sqlite3.Error:
            self._order_types = []
        for tid, tname in self._order_types:
            self.type_filter_cb.addItem(tname, tid)
        self.type_filter_cb.blockSignals(False)

        self.date_sort_cb.blockSignals(True)
        self.date_sort_cb.clear()
        self.date_sort_cb.addItem("Без сортировки", None)
        self.date_sort_cb.addItem("По дате (возрастание)", "asc")
        self.date_sort_cb.addItem("По дате (убывание)", "desc")
        self.date_sort_cb.blockSignals(False)

    # ------------------------------------------------------------------
    def _load_orders(self):
        query = """
            SELECT o.id_orders, o.order_number, o.order_date,
                   o.order_type_id, ot.name_order_types,
                   st.name_order_statuses, o.status_order_id,
                   u.FIO, o.order_text,
                   (SELECT COUNT(*) FROM order_students os
                    WHERE os.order_id = o.id_orders) AS students_count
            FROM orders o
            LEFT JOIN order_types ot   ON ot.id_order_types = o.order_type_id
            LEFT JOIN order_statuses st ON st.id_order_statuses = o.status_order_id
            LEFT JOIN users u           ON u.id_users = o.responsible_user_id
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

    def reload(self):
        self._all_rows = self._load_orders()
        self._apply_filters()

    # ------------------------------------------------------------------
    def _apply_filters(self):
        rows = list(self._all_rows)

        if self.role_id == ROLE_CURATOR:
            rows = [r for r in rows if self._curator_has_student(r[0])]

        if self.role_id in (ROLE_ADMIN, ROLE_CURATOR):
            text = self.search_le.text().strip().lower()
            type_id = self.type_filter_cb.currentData()
            sort_mode = self.date_sort_cb.currentData()

            if type_id is not None:
                rows = [r for r in rows if r[3] == type_id]

            if text:
                def match(r):
                    haystack = " ".join(
                        str(x).lower()
                        for x in (r[1], r[2], r[4], r[5], r[7], r[8])
                        if x
                    )
                    return text in haystack
                rows = [r for r in rows if match(r)]

            if sort_mode == "asc":
                rows.sort(key=lambda r: str(r[2]))
            elif sort_mode == "desc":
                rows.sort(key=lambda r: str(r[2]), reverse=True)

        self._render(rows)

    # ------------------------------------------------------------------
    def _curator_has_student(self, order_id: int) -> bool:
        group_id = self._curator_group_id()
        if group_id is None:
            return False
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT 1 FROM order_students os
                   JOIN students s ON s.id_students = os.student_id
                   WHERE os.order_id = ? AND s.group_id = ? LIMIT 1""",
                (order_id, group_id),
            )
            ok = cur.fetchone() is not None
            conn.close()
            return ok
        except sqlite3.Error:
            return False

    # ------------------------------------------------------------------
    def _curator_group_id(self):
        if not self.user_id:
            return None
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_groups FROM groups WHERE curator_id = ? LIMIT 1",
                (self.user_id,),
            )
            row = cur.fetchone()
            conn.close()
            return row[0] if row else None
        except sqlite3.Error:
            return None

    # ------------------------------------------------------------------
    def _order_groups_text(self, order_id: int) -> str:
        """Строка 'Группа (ФИО куратора)'. Для куратора — только его группа."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            if self.role_id == ROLE_CURATOR and self.user_id:
                cur.execute(
                    """SELECT DISTINCT g.name_groups, u.FIO
                       FROM order_students os
                       JOIN students s ON s.id_students = os.student_id
                       JOIN groups g   ON g.id_groups = s.group_id
                       LEFT JOIN users u ON u.id_users = g.curator_id
                       WHERE os.order_id = ? AND g.curator_id = ?
                       ORDER BY g.name_groups""",
                    (order_id, self.user_id),
                )
            else:
                cur.execute(
                    """SELECT DISTINCT g.name_groups, u.FIO
                       FROM order_students os
                       JOIN students s ON s.id_students = os.student_id
                       JOIN groups g   ON g.id_groups = s.group_id
                       LEFT JOIN users u ON u.id_users = g.curator_id
                       WHERE os.order_id = ?
                       ORDER BY g.name_groups""",
                    (order_id,),
                )

            rows = cur.fetchall()
            conn.close()
        except sqlite3.Error:
            return ""

        parts = []
        for gname, curator in rows:
            if curator:
                parts.append(f"{gname} ({curator})")
            else:
                parts.append(f"{gname} (куратор не назначен)")
        return ", ".join(parts)

    # ------------------------------------------------------------------
    @staticmethod
    def _fmt_date(value):
        if not value:
            return ""
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
                try:
                    return datetime.strptime(value, fmt).strftime("%d.%m.%Y")
                except ValueError:
                    continue
            return value
        try:
            return value.strftime("%d.%m.%Y")
        except AttributeError:
            return str(value)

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
        # Высота минимальная — карточка может расти при длинном тексте
        card.setMinimumHeight(210)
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

        title = QLabel(text_frame)
        title.setObjectName("itemTitle")
        f = QFont()
        f.setBold(True)
        title.setFont(f)
        title.setWordWrap(True)
        v.addWidget(title)

        for name in ("itemDate", "itemResponsible", "itemStatus",
                     "itemText", "itemStudentsCount", "itemGroups"):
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

        students_btn = QPushButton("Студенты", card)
        students_btn.setObjectName("students_btn")
        students_btn.setMinimumSize(120, 36)
        students_btn.setStyleSheet(
            "QPushButton { background-color: #00FA9A; color: black; "
            "border: 1px solid #2E8B57; border-radius: 8px; padding: 8px; "
            "font-weight: bold; }"
        )
        students_btn.setVisible(self.role_id in (ROLE_ADMIN, ROLE_CURATOR))
        h.addWidget(students_btn)

        return card

    # ------------------------------------------------------------------
    def _fill_card(self, card: QFrame, row):
        (oid, number, date, type_id, type_name, status_name, status_id,
         responsible, text, students_count) = row

        card.findChild(QLabel, "itemTitle").setText(f"{number} | {type_name or ''}")
        card.findChild(QLabel, "itemDate").setText(
            f"Дата приказа: {self._fmt_date(date)}"
        )
        card.findChild(QLabel, "itemResponsible").setText(
            f"Ответственный: {responsible or ''}"
        )
        card.findChild(QLabel, "itemStatus").setText(
            f"Статус: {status_name or ''}"
        )
        card.findChild(QLabel, "itemText").setText(f"Текст приказа: {text}")
        card.findChild(QLabel, "itemStudentsCount").setText(
            f"Студентов в приказе: {students_count}"
        )
        card.findChild(QLabel, "itemGroups").setText(
            f"Группы: {self._order_groups_text(oid) or '—'}"
        )
        card.findChild(QLabel, "itemStatusBadge").setText(
            f"{status_name or ''}"
        )

        style = ""
        if status_id == STATUS_CANCELLED:
            style = "#itemCard { background-color: #FF6347; }"
        elif status_id == STATUS_DRAFT:
            style = "#itemCard { background-color: #FFD700; }"
        elif status_id == STATUS_SIGNED:
            style = "#itemCard { background-color: #2E8B57; color: white; }"
        elif status_id == STATUS_ARCHIVE:
            style = "#itemCard { background-color: #808080; color: white; }"

        if students_count > 20:
            style = "#itemCard { background-color: lightblue; }"

        card.setStyleSheet(style)
        card.setProperty("order_id", oid)

        card.mouseDoubleClickEvent = (
            lambda event, c=card: self._card_double_click(event, c)
        )

        btn = card.findChild(QPushButton, "students_btn")
        btn.clicked.connect(
            lambda checked=False, oid_=oid: self.students_requested.emit(oid_)
        )

    def _card_double_click(self, event, card):
        if self.role_id != ROLE_ADMIN:
            return
        oid = card.property("order_id")
        if oid is not None:
            self.edit_requested.emit(oid)

    def _on_add_clicked(self):
        self.edit_requested.emit(None)