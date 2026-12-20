import sqlite3

from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal as Signal

from restore_user_ui import Ui_Form
from db import DB_PATH, ROLE_DELETED


class RestoreUserForm(QWidget, Ui_Form):
    restored = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_id = None
        self.setupUi(self)
        self.setWindowTitle("Восстановить пользователя")

        self.back_btn.clicked.connect(self.back_requested.emit)
        self.restore_btn.clicked.connect(self._restore)

        self._load_roles()

    def _load_roles(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_roles, name_roles FROM roles WHERE id_roles<>? "
                "ORDER BY id_roles",
                (ROLE_DELETED,),
            )
            for rid, rname in cur.fetchall():
                self.role_cb.addItem(rname, rid)
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))

    # ------------------------------------------------------------------
    def load_for_restore(self, uid: int):
        self.user_id = uid
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT full_name, login, pass FROM users WHERE id_users=?",
                (uid,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        if not row:
            QMessageBox.warning(self, "Не найдено", "Пользователь не найден.")
            return

        fio, login, password = row
        self.fio_lbl.setText(f"ФИО: {fio}")
        self.login_lbl.setText(f"Логин: {login}")
        self.password_lbl.setText(f"Пароль: {password}")
        self.role_cb.setCurrentIndex(0)

    # ------------------------------------------------------------------
    def _restore(self):
        if self.user_id is None:
            return
        role_id = self.role_cb.currentData()
        if role_id is None:
            QMessageBox.warning(self, "Ошибка", "Выберите роль.")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE users SET role_id=? WHERE id_users=?",
                (role_id, self.user_id),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return

        QMessageBox.information(self, "Готово", "Пользователь успешно восстановлен.")
        self.restored.emit()