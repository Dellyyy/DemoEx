import sqlite3

from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.QtCore import pyqtSignal as Signal

from form_user_ui import Ui_Form
from db import DB_PATH, ROLE_DELETED, STATUS_NEW, STATUS_IN_WORK


class UserForm(QWidget, Ui_Form):
    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_id = None
        self.setupUi(self)
        self.setWindowTitle("Пользователь")

        self.back_btn.clicked.connect(self.back_requested.emit)
        self.save_btn.clicked.connect(self._save)
        self.remove_btn.clicked.connect(self._remove)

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

    def reset_for_add(self):
        self.user_id = None
        self.setWindowTitle("Добавить пользователя")
        self.title_lbl.setText("Добавить пользователя")
        self.fio_le.clear()
        self.login_le.clear()
        self.password_le.clear()
        self.role_cb.setCurrentIndex(0)
        self.remove_btn.setVisible(False)

    def load_for_edit(self, uid: int):
        self.user_id = uid
        self.setWindowTitle("Редактировать пользователя")
        self.title_lbl.setText("Редактировать пользователя")
        self.remove_btn.setVisible(True)

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT full_name, login, pass, role_id FROM users WHERE id_users=?",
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
        fio, login, password, role_id = row
        self.fio_le.setText(fio)
        self.login_le.setText(login)
        self.password_le.setText(password)
        idx = self.role_cb.findData(role_id)
        if idx >= 0:
            self.role_cb.setCurrentIndex(idx)

    def _save(self):
        fio = self.fio_le.text().strip()
        login = self.login_le.text().strip()
        password = self.password_le.text().strip()
        role_id = self.role_cb.currentData()
        if not fio or not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните ФИО, логин и пароль.")
            return
        if role_id is None:
            QMessageBox.warning(self, "Ошибка", "Выберите роль.")
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            if self.user_id is None:
                cur.execute(
                    "INSERT INTO users (full_name, login, pass, role_id) "
                    "VALUES (?,?,?,?)",
                    (fio, login, password, role_id),
                )
            else:
                cur.execute(
                    "UPDATE users SET full_name=?, login=?, pass=?, role_id=? "
                    "WHERE id_users=?",
                    (fio, login, password, role_id, self.user_id),
                )
            conn.commit()
            conn.close()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Логин уже занят.")
            return
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.saved.emit()

    def _remove(self):
        if self.user_id is None:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT id_requests FROM requests "
                "WHERE taken_by_user_id=? AND status_id=?",
                (self.user_id, STATUS_IN_WORK),
            )
            in_work = cur.fetchall()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return

        if in_work:
            answer = QMessageBox.question(
                self, "Подтверждение",
                "Вы собираетесь удалить пользователя, который имеет заявку "
                "в работе. Вы хотите отвязать от него заявку?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute(
                    "UPDATE requests SET taken_by_user_id=NULL, status_id=? "
                    "WHERE taken_by_user_id=? AND status_id=?",
                    (STATUS_NEW, self.user_id, STATUS_IN_WORK),
                )
                conn.commit()
                conn.close()
            except sqlite3.Error as e:
                QMessageBox.critical(self, "Ошибка БД", str(e))
                return

        answer = QMessageBox.question(
            self, "Подтверждение", "Удалить пользователя?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "UPDATE users SET role_id=? WHERE id_users=?",
                (ROLE_DELETED, self.user_id),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return

        self.saved.emit()