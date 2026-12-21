import os
import sqlite3

from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal as Signal

from form_student_ui import Ui_StudentForm

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prikazy.db")


class StudentForm(QWidget, Ui_StudentForm):
    """Страница добавления/редактирования записи «студент в приказе»."""

    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.order_student_id = None
        self.order_id = None
        self.order_number = ""

        self.setupUi(self)
        self.setWindowTitle("Студент в приказе")

        self.back_pb.setText("Назад")
        self.back_pb.clicked.connect(self.back_requested.emit)

        self._load_combos()

        self.save_pb.clicked.connect(self._save)
        self.delete_pb.clicked.connect(self._remove)

    # ------------------------------------------------------------------
    def _load_combos(self):
        """Загружает студентов и статусы. Приказы больше не в списке."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            cur.execute("SELECT id_students, FIO FROM students ORDER BY FIO")
            for sid, fio in cur.fetchall():
                self.student_cb.addItem(fio, sid)

            self.status_cb.addItem("Активен", "Активен")
            self.status_cb.addItem("Отменён", "Отменён")

            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить справочники: {e}")

    # ------------------------------------------------------------------
    def set_order(self, order_id: int, order_number: str):
        """Устанавливает приказ, к которому привязывается запись."""
        self.order_id = order_id
        self.order_number = order_number or ""
        self.order_lbl.setText(
            f"Приказ: {self.order_number}" if self.order_number else "Приказ: —"
        )

    # ------------------------------------------------------------------
    def reset_for_add(self):
        self.order_student_id = None
        self.setWindowTitle("Добавление студента в приказ")
        self.redactor_lbl.setText("Добавление студента в приказ")

        self.reason_le.clear()
        self.comment_le.clear()

        if self.student_cb.count() > 0:
            self.student_cb.setCurrentIndex(0)
        if self.status_cb.count() > 0:
            self.status_cb.setCurrentIndex(0)

        self.delete_pb.setVisible(False)

    # ------------------------------------------------------------------
    def load_for_edit(self, os_id: int):
        self.order_student_id = os_id
        self.setWindowTitle("Редактирование записи о студенте")
        self.redactor_lbl.setText("Редактирование записи")
        self.delete_pb.setVisible(True)
        self._load_record(os_id)

    # ------------------------------------------------------------------
    def _load_record(self, os_id):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT os.order_id, o.order_number, os.student_id,
                          os.reason, os.status, os.comment
                   FROM order_students os
                   LEFT JOIN orders o ON o.id_orders = os.order_id
                   WHERE os.id_order_students=?""",
                (os_id,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить запись: {e}")
            return

        if not row:
            QMessageBox.warning(self, "Не найдено", "Запись не найдена в базе данных.")
            return

        order_id, order_number, student_id, reason, status, comment = row

        self.order_id = order_id
        self.order_number = order_number or ""
        self.order_lbl.setText(
            f"Приказ: {self.order_number}" if self.order_number else "Приказ: —"
        )

        self.reason_le.setText(reason or "")
        self.comment_le.setText(comment or "")

        self._select_by_data(self.student_cb, student_id)
        self._select_by_data(self.status_cb, status)

    # ------------------------------------------------------------------
    @staticmethod
    def _select_by_data(combo, value):
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    # ------------------------------------------------------------------
    def _save(self):
        reason = self.reason_le.text().strip()
        comment = self.comment_le.text().strip()

        if not reason:
            QMessageBox.warning(self, "Ошибка", "Введите основание.")
            return

        student_id = self.student_cb.currentData()
        status = self.status_cb.currentData()

        if self.order_id is None:
            QMessageBox.warning(
                self, "Ошибка",
                "Не выбран приказ. Откройте форму через кнопку «Студенты» "
                "на нужном приказе."
            )
            return
        if student_id is None or status is None:
            QMessageBox.warning(
                self, "Ошибка",
                "Выберите студента и статус."
            )
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            if self.order_student_id is None:
                cur.execute(
                    """INSERT INTO order_students
                       (order_id, student_id, reason, status, comment)
                       VALUES (?,?,?,?,?)""",
                    (self.order_id, student_id, reason, status, comment),
                )
            else:
                cur.execute(
                    """UPDATE order_students SET
                         order_id=?, student_id=?, reason=?, status=?, comment=?
                       WHERE id_order_students=?""",
                    (self.order_id, student_id, reason, status, comment,
                     self.order_student_id),
                )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось сохранить запись: {e}")
            return

        self.saved.emit()

    # ------------------------------------------------------------------
    def _remove(self):
        if self.order_student_id is None:
            return

        answer = QMessageBox.question(
            self, "Подтверждение",
            "Удалить запись? Действие необратимо.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "DELETE FROM order_students WHERE id_order_students=?",
                (self.order_student_id,),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось удалить запись: {e}")
            return

        self.saved.emit()