import os
import sqlite3
from datetime import date, datetime

from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal as Signal

from form_prikaz_ui import Ui_PrikazForm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prikazy.db")

STATUS_SIGNED = 2


class PrikazForm(QWidget, Ui_PrikazForm):
    """Страница добавления/редактирования приказа."""

    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.order_id = None

        self.setupUi(self)
        self.setWindowTitle("Добавление/редактирование приказа")

        self.back_btn.setText("Назад")
        self.back_btn.clicked.connect(self.back_requested.emit)

        self._load_combos()

        self.save_btn.clicked.connect(self._save)
        self.remove_btn.clicked.connect(self._remove)

    # ------------------------------------------------------------------
    def _load_combos(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            cur.execute(
                "SELECT id_order_types, name_order_types FROM order_types "
                "ORDER BY id_order_types"
            )
            for tid, tname in cur.fetchall():
                self.order_type_cb.addItem(tname, tid)

            cur.execute(
                "SELECT id_order_statuses, name_order_statuses FROM order_statuses "
                "ORDER BY id_order_statuses"
            )
            for sid, sname in cur.fetchall():
                self.status_cb.addItem(sname, sid)

            cur.execute("SELECT id_users, FIO FROM users ORDER BY FIO")
            for uid, fio in cur.fetchall():
                self.responsible_cb.addItem(fio, uid)

            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить справочники: {e}")

    # ------------------------------------------------------------------
    def reset_for_add(self):
        self.order_id = None
        self.setWindowTitle("Добавление приказа")
        self.redactor_lbl.setText("Добавление приказа")

        self.order_number_le.clear()
        self.order_date_le.clear()
        self.order_text_le.clear()

        self.id_order_le.setVisible(False)
        self.remove_btn.setVisible(False)

        if self.order_type_cb.count() > 0:
            self.order_type_cb.setCurrentIndex(0)
        if self.status_cb.count() > 0:
            self.status_cb.setCurrentIndex(0)
        if self.responsible_cb.count() > 0:
            self.responsible_cb.setCurrentIndex(0)

    # ------------------------------------------------------------------
    def load_for_edit(self, order_id: int):
        self.order_id = order_id
        self.setWindowTitle("Редактирование приказа")
        self.redactor_lbl.setText("Редактирование приказа")
        self.remove_btn.setVisible(True)

        self.id_order_le.setVisible(True)
        self.id_order_le.setReadOnly(True)
        self.id_order_le.setText(str(order_id))

        self._load_order(order_id)

    # ------------------------------------------------------------------
    def _load_order(self, oid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT order_number, order_date, order_type_id,
                          status_order_id, responsible_user_id, order_text
                   FROM orders WHERE id_orders=?""",
                (oid,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить приказ: {e}")
            return

        if not row:
            QMessageBox.warning(self, "Не найдено", "Приказ не найден в базе данных.")
            return

        number, odate, type_id, status_id, resp_id, text = row

        self.order_number_le.setText(number or "")
        self.order_date_le.setText(self._to_display(odate))
        self.order_text_le.setText(text or "")

        self._select_by_data(self.order_type_cb, type_id)
        self._select_by_data(self.status_cb, status_id)
        self._select_by_data(self.responsible_cb, resp_id)

    # ------------------------------------------------------------------
    @staticmethod
    def _to_display(value):
        """Значение из БД -> 'ДД.ММ.ГГГГ'."""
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

    @staticmethod
    def _to_iso(text):
        """'ДД.ММ.ГГГГ' -> date."""
        return datetime.strptime(text, "%d.%m.%Y").date()

    @staticmethod
    def _select_by_data(combo, value):
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    # ------------------------------------------------------------------
    def _save(self):
        number = self.order_number_le.text().strip()
        date_text = self.order_date_le.text().strip()
        text = self.order_text_le.text().strip()

        if not number:
            QMessageBox.warning(self, "Ошибка", "Введите номер приказа.")
            return
        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите текст приказа.")
            return

        try:
            d = self._to_iso(date_text)
        except ValueError:
            QMessageBox.warning(
                self, "Ошибка",
                "Дата приказа должна быть в формате ДД.ММ.ГГГГ "
                "(например, 01.04.2025)."
            )
            return

        if d > date.today():
            QMessageBox.warning(
                self, "Ошибка",
                "Дата приказа не может быть в будущем."
            )
            return

        type_id = self.order_type_cb.currentData()
        status_id = self.status_cb.currentData()
        resp_id = self.responsible_cb.currentData()

        if type_id is None or status_id is None or resp_id is None:
            QMessageBox.warning(
                self, "Ошибка",
                "Выберите тип приказа, статус и ответственного."
            )
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            if self.order_id is None:
                cur.execute(
                    "SELECT 1 FROM orders WHERE order_number=?", (number,)
                )
            else:
                cur.execute(
                    "SELECT 1 FROM orders WHERE order_number=? AND id_orders<>?",
                    (number, self.order_id),
                )
            if cur.fetchone():
                conn.close()
                QMessageBox.warning(
                    self, "Ошибка",
                    "Приказ с таким номером уже существует. Укажите другой номер."
                )
                return

            if self.order_id is None:
                cur.execute(
                    """INSERT INTO orders
                       (order_number, order_date, order_type_id,
                        status_order_id, responsible_user_id, order_text)
                       VALUES (?,?,?,?,?,?)""",
                    (number, d.isoformat(), type_id, status_id, resp_id, text),
                )
            else:
                cur.execute(
                    """UPDATE orders SET
                         order_number=?, order_date=?, order_type_id=?,
                         status_order_id=?, responsible_user_id=?, order_text=?
                       WHERE id_orders=?""",
                    (number, d.isoformat(), type_id, status_id, resp_id,
                     text, self.order_id),
                )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось сохранить приказ: {e}")
            return

        self.saved.emit()

    # ------------------------------------------------------------------
    def _remove(self):
        if self.order_id is None:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT status_order_id FROM orders WHERE id_orders=?",
                (self.order_id,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось проверить статус: {e}")
            return

        if row and row[0] == STATUS_SIGNED:
            QMessageBox.warning(
                self, "Удаление запрещено",
                "Приказ со статусом «Подписан» удалить нельзя."
            )
            return

        answer = QMessageBox.question(
            self, "Подтверждение",
            "Удалить приказ? Действие необратимо.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "DELETE FROM order_students WHERE order_id=?", (self.order_id,)
            )
            cur.execute("DELETE FROM orders WHERE id_orders=?", (self.order_id,))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось удалить приказ: {e}")
            return

        self.saved.emit()