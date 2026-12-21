import os
import sqlite3
from datetime import datetime

from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import Qt, pyqtSignal as Signal
from PyQt6.QtGui import QIntValidator

from form_zakazov_ui import Ui_Form

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "obuv.db")

DATE_FORMAT = "%d.%m.%Y"


class ZakazForm(QWidget, Ui_Form):
    """Страница добавления/редактирования заказа."""

    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.order_id = None

        self.setupUi(self)
        self.setWindowTitle("Добавление/редактирование заказа")

        # Кнопка «Назад»
        self.back_pb.setText("Назад")
        self.back_pb.clicked.connect(self.back_requested.emit)

        # Код получения — целое неотрицательное
        self.pickup_code_le.setValidator(QIntValidator(0, 1_000_000_000, self))

        # Маски дат
        self._set_date_hint(self.date_order_le, "Дата заказа")
        self._set_date_hint(self.date_pickup_le, "Дата выдачи")

        self._load_combos()

        self.save_pb.clicked.connect(self._save)
        self.delete_pb.clicked.connect(self._remove)

    # ------------------------------------------------------------------
    def _set_date_hint(self, le, hint):
        le.setPlaceholderText(f"{hint} (ДД.ММ.ГГГГ)")

    # ------------------------------------------------------------------
    def reset_for_add(self):
        self.order_id = None
        self.setWindowTitle("Добавление заказа")
        self.redactor_lbl.setText("Добавление заказа")

        self.article_le.clear()
        self.date_order_le.clear()
        self.date_pickup_le.clear()
        self.pickup_code_le.clear()
        self.date_order_le.setReadOnly(False)
        self.date_pickup_le.setReadOnly(False)

        if self.status_cb.count() > 0:
            self.status_cb.setCurrentIndex(0)
        if self.pickup_points_cb.count() > 0:
            self.pickup_points_cb.setCurrentIndex(0)
        if self.FIO_user_cb.count() > 0:
            self.FIO_user_cb.setCurrentIndex(0)

        self.delete_pb.setVisible(False)

    # ------------------------------------------------------------------
    def load_for_edit(self, order_id: int):
        self.order_id = order_id
        self.setWindowTitle("Редактирование заказа")
        self.redactor_lbl.setText("Редактирование заказа")
        self.delete_pb.setVisible(True)
        self._load_order(order_id)

    # ------------------------------------------------------------------
    def _load_combos(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            cur.execute("SELECT id_order_statuses, name_order_statuses FROM order_statuses ORDER BY id_order_statuses")
            for sid, sname in cur.fetchall():
                self.status_cb.addItem(sname, sid)

            cur.execute("SELECT id_pickup_points, pickup_point_address FROM pickup_points ORDER BY pickup_point_address")
            for pid, pname in cur.fetchall():
                self.pickup_points_cb.addItem(pname, pid)

            cur.execute("SELECT id_users, FIO FROM users ORDER BY FIO")
            for uid, fio in cur.fetchall():
                self.FIO_user_cb.addItem(fio, uid)

            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить справочники: {e}")

    # ------------------------------------------------------------------
    def _load_order(self, oid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT article, order_creation_date, delivery_date,
                          pickup_point_address_id, auth_user_FIO_id,
                          getting_code, status_order_id
                   FROM orders WHERE id_orders=?""",
                (oid,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить заказ: {e}")
            return

        if not row:
            QMessageBox.warning(self, "Не найдено", "Заказ не найден в базе данных.")
            return

        (article, created, delivery, pickup_id, user_id, code, status_id) = row

        self.article_le.setText(article or "")
        self.date_order_le.setText(self._to_display(created))
        self.date_pickup_le.setText(self._to_display(delivery))
        self.pickup_code_le.setText(str(code) if code is not None else "")

        self._select_by_data(self.status_cb, status_id)
        self._select_by_data(self.pickup_points_cb, pickup_id)
        self._select_by_data(self.FIO_user_cb, user_id)

    # ------------------------------------------------------------------
    @staticmethod
    def _to_display(value):
        if not value:
            return ""
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d", DATE_FORMAT):
                try:
                    d = datetime.strptime(value, fmt).date()
                    return d.strftime(DATE_FORMAT)
                except ValueError:
                    continue
            return value
        return value.strftime(DATE_FORMAT)

    @staticmethod
    def _to_iso(text):
        d = datetime.strptime(text, DATE_FORMAT).date()
        return d.isoformat()

    # ------------------------------------------------------------------
    def _select_by_data(self, combo, value):
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    # ------------------------------------------------------------------
    def _save(self):
        article = self.article_le.text().strip()
        date_order = self.date_order_le.text().strip()
        date_pickup = self.date_pickup_le.text().strip()
        code_text = self.pickup_code_le.text().strip()

        if not article:
            QMessageBox.warning(self, "Ошибка", "Введите артикул товара.")
            return
        try:
            created_iso = self._to_iso(date_order)
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Дата заказа должна быть в формате ДД.ММ.ГГГГ.")
            return
        try:
            delivery_iso = self._to_iso(date_pickup)
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Дата выдачи должна быть в формате ДД.ММ.ГГГГ.")
            return
        try:
            code = int(code_text)
            if code < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Код получения должен быть неотрицательным целым числом.")
            return

        status_id = self.status_cb.currentData()
        pickup_id = self.pickup_points_cb.currentData()
        user_id = self.FIO_user_cb.currentData()

        if status_id is None or pickup_id is None or user_id is None:
            QMessageBox.warning(self, "Ошибка",
                                "Выберите статус, пункт выдачи и ФИО пользователя.")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            if self.order_id is None:
                cur.execute(
                    """INSERT INTO orders
                       (article, order_creation_date, delivery_date,
                        pickup_point_address_id, auth_user_FIO_id,
                        getting_code, status_order_id)
                       VALUES (?,?,?,?,?,?,?)""",
                    (article, created_iso, delivery_iso, pickup_id, user_id,
                     code, status_id),
                )
            else:
                cur.execute(
                    """UPDATE orders SET
                         article=?, order_creation_date=?, delivery_date=?,
                         pickup_point_address_id=?, auth_user_FIO_id=?,
                         getting_code=?, status_order_id=?
                       WHERE id_orders=?""",
                    (article, created_iso, delivery_iso, pickup_id, user_id,
                     code, status_id, self.order_id),
                )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось сохранить заказ: {e}")
            return

        self.saved.emit()

    # ------------------------------------------------------------------
    def _remove(self):
        if self.order_id is None:
            return

        answer = QMessageBox.question(
            self, "Подтверждение",
            "Удалить заказ? Действие необратимо.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("DELETE FROM orders WHERE id_orders=?", (self.order_id,))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось удалить заказ: {e}")
            return

        self.saved.emit()