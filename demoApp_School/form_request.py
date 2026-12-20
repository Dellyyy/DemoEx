import os
import sqlite3
from datetime import date, datetime

from PyQt6.QtWidgets import QWidget, QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, pyqtSignal as Signal

from form_request_ui import Ui_Form
from db import (
    DB_PATH, ROLE_ADMIN, ROLE_TEACHER,
    STATUS_NEW, STATUS_IN_WORK, STATUS_DONE, STATUS_WRITTEN_OFF,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
PLACEHOLDER = os.path.join(MEDIA_DIR, "picture.png")
MAX_W, MAX_H = 300, 200
DATE_FMT = "%d.%m.%Y"


def to_display(iso_value):
    if not iso_value:
        return ""
    s = str(iso_value)
    for fmt in ("%Y-%m-%d", DATE_FMT):
        try:
            return datetime.strptime(s, fmt).strftime(DATE_FMT)
        except ValueError:
            continue
    return s


def to_iso(display_text):
    return datetime.strptime(display_text, DATE_FMT).date().isoformat()


class RequestForm(QWidget, Ui_Form):
    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.request_id = None
        self._photo_path = None
        self._new_photo_abs = None
        self._role_id = 0
        self._current_user_id = None

        self.setupUi(self)
        self.setWindowTitle("Заявка на ремонт")

        self.back_btn.clicked.connect(self.back_requested.emit)
        self.load_photo_btn.clicked.connect(self._choose_photo)
        self.save_btn.clicked.connect(self._save)
        self.remove_btn.clicked.connect(self._remove)

        self._load_combos()

    def set_context(self, role_id: int, user_id: int):
        self._role_id = role_id
        self._current_user_id = user_id

    def reset_for_teacher(self):
        self.request_id = None
        self._photo_path = None
        self._new_photo_abs = None
        self.setWindowTitle("Создать заявку")
        self.title_lbl.setText("Создать заявку")

        self.description_le.clear()
        if self.location_cb.count() > 0:
            self.location_cb.setCurrentIndex(0)
        if self.type_cb.count() > 0:
            self.type_cb.setCurrentIndex(0)

        for w in (self.status_cb, self.completion_date_le,
                  self.author_lbl, self.request_number_le):
            w.setVisible(False)
        self.remove_btn.setVisible(False)
        self._show_photo(PLACEHOLDER)

    def reset_for_admin(self):
        self.request_id = None
        self._photo_path = None
        self._new_photo_abs = None
        self.setWindowTitle("Добавить заявку")
        self.title_lbl.setText("Добавить заявку")

        self.description_le.clear()
        self.completion_date_le.clear()
        self.request_number_le.clear()
        if self.location_cb.count() > 0:
            self.location_cb.setCurrentIndex(0)
        if self.type_cb.count() > 0:
            self.type_cb.setCurrentIndex(0)
        self._select_by_data(self.status_cb, STATUS_NEW)

        self.status_cb.setVisible(True)
        self.completion_date_le.setVisible(True)
        self.author_lbl.setVisible(False)
        self.request_number_le.setVisible(False)
        self.remove_btn.setVisible(False)
        self._show_photo(PLACEHOLDER)

    def load_for_edit(self, rid: int):
        self.request_id = rid
        self._new_photo_abs = None
        self.setWindowTitle("Редактирование заявки")
        self.title_lbl.setText("Редактирование заявки")

        self.status_cb.setVisible(True)
        self.completion_date_le.setVisible(True)
        self.author_lbl.setVisible(True)
        self.request_number_le.setVisible(True)
        self.remove_btn.setVisible(True)

        self._load_request(rid)

    def _load_combos(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT id_locations, name_locations FROM locations ORDER BY name_locations")
            for lid, lname in cur.fetchall():
                self.location_cb.addItem(lname, lid)
            cur.execute("SELECT id_equipment_types, name_equipment_types FROM equipment_types ORDER BY name_equipment_types")
            for tid, tname in cur.fetchall():
                self.type_cb.addItem(tname, tid)
            cur.execute("SELECT id_request_statuses, name_request_statuses FROM request_statuses ORDER BY id_request_statuses")
            for sid, sname in cur.fetchall():
                self.status_cb.addItem(sname, sid)
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))

    def _select_by_data(self, combo, value):
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    def _load_request(self, rid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT equipment_type_id, location_id, description, photo,
                          author_user_id, creation_date, completion_date,
                          status_id, request_number
                   FROM requests WHERE id_requests=?""",
                (rid,))
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        if not row:
            QMessageBox.warning(self, "Не найдено", "Заявка не найдена.")
            return

        (type_id, loc_id, desc, photo, author_id, created, completed,
         status_id, number) = row

        self.description_le.setText(desc or "")
        self.completion_date_le.setText(to_display(completed))
        self.request_number_le.setText(str(number))
        self._select_by_data(self.type_cb, type_id)
        self._select_by_data(self.location_cb, loc_id)
        self._select_by_data(self.status_cb, status_id)

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT full_name FROM users WHERE id_users=?", (author_id,))
            r = cur.fetchone()
            conn.close()
            author_fio = r[0] if r else ""
        except sqlite3.Error:
            author_fio = ""
        self.author_lbl.setText(f"Автор заявки: {author_fio}")

        self._photo_path = photo
        self._show_photo(self._resolve_photo(photo))

    @staticmethod
    def _resolve_photo(photo):
        if photo:
            candidate = os.path.join(MEDIA_DIR, photo)
            if os.path.isfile(candidate):
                return candidate
        return PLACEHOLDER

    def _show_photo(self, abs_path):
        pix = QPixmap(abs_path)
        if pix.isNull():
            self.photo_lbl.setText("Нет фото")
            return
        self.photo_lbl.setPixmap(
            pix.scaled(self.photo_lbl.width(), self.photo_lbl.height(),
                       Qt.AspectRatioMode.KeepAspectRatio,
                       Qt.TransformationMode.SmoothTransformation))

    def _choose_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", MEDIA_DIR,
            "Изображения (*.png *.jpg *.jpeg *.bmp)")
        if not path:
            return
        pix = QPixmap(path)
        if pix.isNull():
            QMessageBox.warning(self, "Ошибка", "Не удалось открыть изображение.")
            return
        if pix.width() > MAX_W or pix.height() > MAX_H:
            pix = pix.scaled(MAX_W, MAX_H,
                             Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
        base = os.path.basename(path)
        prefix = f"req_{self.request_id}" if self.request_id else "req_new"
        new_name = f"{prefix}_{base}"
        new_abs = os.path.join(MEDIA_DIR, new_name)
        os.makedirs(MEDIA_DIR, exist_ok=True)
        if not pix.save(new_abs):
            QMessageBox.warning(self, "Ошибка", "Не удалось сохранить изображение.")
            return
        self._new_photo_abs = new_abs
        self._photo_path = new_name
        self._show_photo(new_abs)

    def _save(self):
        desc = self.description_le.text().strip()
        if not desc:
            QMessageBox.warning(self, "Ошибка", "Введите описание проблемы.")
            return

        loc_id = self.location_cb.currentData()
        type_id = self.type_cb.currentData()
        if loc_id is None or type_id is None:
            QMessageBox.warning(self, "Ошибка",
                                "Выберите кабинет и тип оборудования.")
            return

        is_teacher = self._role_id == ROLE_TEACHER
        if is_teacher:
            status_id = STATUS_NEW
            completed_iso = None
        else:
            status_id = self.status_cb.currentData() if self.status_cb.isVisible() else STATUS_NEW
            ct = self.completion_date_le.text().strip()
            if ct:
                try:
                    completed_iso = to_iso(ct)
                except ValueError:
                    QMessageBox.warning(self, "Ошибка",
                                        "Дата закрытия должна быть в формате ДД.ММ.ГГГГ.")
                    return
            else:
                completed_iso = None

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            if self.request_id is None:
                cur.execute("SELECT COALESCE(MAX(request_number), 1000) + 1 FROM requests")
                number = cur.fetchone()[0]
                cur.execute(
                    """INSERT INTO requests
                       (equipment_type_id, location_id, description, photo,
                        author_user_id, creation_date, completion_date,
                        status_id, request_number, taken_by_user_id,
                        completed_by_user_id)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (type_id, loc_id, desc, self._photo_path,
                     self._current_user_id, date.today().isoformat(),
                     completed_iso, status_id, number, None, None))
            else:
                taken = None
                if status_id == STATUS_IN_WORK and self._current_user_id:
                    cur.execute("SELECT taken_by_user_id FROM requests WHERE id_requests=?",
                                (self.request_id,))
                    r = cur.fetchone()
                    taken = r[0] if r and r[0] else self._current_user_id
                if status_id == STATUS_IN_WORK:
                    cur.execute(
                        """UPDATE requests SET
                             equipment_type_id=?, location_id=?, description=?,
                             photo=?, completion_date=?, status_id=?,
                             taken_by_user_id=?
                           WHERE id_requests=?""",
                        (type_id, loc_id, desc, self._photo_path,
                         completed_iso, status_id, taken, self.request_id))
                else:
                    cur.execute(
                        """UPDATE requests SET
                             equipment_type_id=?, location_id=?, description=?,
                             photo=?, completion_date=?, status_id=?
                           WHERE id_requests=?""",
                        (type_id, loc_id, desc, self._photo_path,
                         completed_iso, status_id, self.request_id))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return

        self.saved.emit()

    def _remove(self):
        if self.request_id is None:
            return
        answer = QMessageBox.question(
            self, "Подтверждение", "Удалить заявку? Действие необратимо.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return
        old_abs = self._old_photo_abs()
        if old_abs and os.path.exists(old_abs):
            try:
                os.remove(old_abs)
            except OSError:
                pass
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("DELETE FROM requests WHERE id_requests=?",
                        (self.request_id,))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return
        self.saved.emit()

    def _old_photo_abs(self):
        if not self.request_id:
            return None
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT photo FROM requests WHERE id_requests=?",
                        (self.request_id,))
            row = cur.fetchone()
            conn.close()
            if row and row[0]:
                return os.path.join(MEDIA_DIR, row[0])
        except sqlite3.Error:
            pass
        return None