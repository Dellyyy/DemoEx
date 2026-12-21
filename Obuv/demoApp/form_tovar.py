import os
import sqlite3

from PyQt6.QtWidgets import QWidget, QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap, QDoubleValidator, QIntValidator
from PyQt6.QtCore import Qt, pyqtSignal as Signal

from form_tovar_ui import Ui_Form

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "obuv.db")
MEDIA_DIR = os.path.join(BASE_DIR, "media")
PLACEHOLDER = os.path.join(MEDIA_DIR, "picture.png")
MAX_W, MAX_H = 300, 200


class TovarForm(QWidget, Ui_Form):
    """Страница добавления/редактирования товара."""

    saved = Signal()
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.goods_id = None
        self._photo_path = None
        self._new_photo_abs = None

        self.setupUi(self)
        self.setWindowTitle("Добавление/редактирование товара")

        # Валидаторы: цена и количество не могут быть отрицательными
        self.tovar_price_le.setValidator(QDoubleValidator(0.0, 1e9, 2, self))
        self.tovar_in_stock_le.setValidator(QIntValidator(0, 1_000_000, self))
        self.current_discount_le.setValidator(QIntValidator(0, 100, self))

        # Кнопка «Назад»
        self.pushButton.setText("Назад")
        self.pushButton.clicked.connect(self.back_requested.emit)

        self._load_combos()

        self.load_photo_btn.clicked.connect(self._choose_photo)
        self.save_btn.clicked.connect(self._save)
        self.remove_btn.clicked.connect(self._remove)

    # ------------------------------------------------------------------
    def reset_for_add(self):
        """Подготовить форму для добавления нового товара."""
        self.goods_id = None
        self._photo_path = None
        self._new_photo_abs = None

        self.setWindowTitle("Добавление товара")
        self.redactor_lbl.setText("Добавление товара")

        self.tovar_name_le.clear()
        self.tovar_description_le.clear()
        self.tovar_price_le.clear()
        self.tovar_in_stock_le.clear()
        self.current_discount_le.clear()

        # ID при добавлении не отображается
        self.id_tovar_le.setVisible(False)

        if self.category_cb.count() > 0:
            self.category_cb.setCurrentIndex(0)
        if self.supplier_cb.count() > 0:
            self.supplier_cb.setCurrentIndex(0)
        if self.proizv_cb.count() > 0:
            self.proizv_cb.setCurrentIndex(0)
        if self.unit_cb.count() > 0:
            self.unit_cb.setCurrentIndex(0)

        self.remove_btn.setVisible(False)
        self._show_photo(PLACEHOLDER)

    # ------------------------------------------------------------------
    def load_for_edit(self, goods_id: int):
        """Подготовить форму для редактирования существующего товара."""
        self.goods_id = goods_id
        self._new_photo_abs = None
        self.setWindowTitle("Редактирование товара")
        self.redactor_lbl.setText("Редактирование товара")
        self.remove_btn.setVisible(True)

        # ID при редактировании доступно только для чтения
        self.id_tovar_le.setVisible(True)
        self.id_tovar_le.setReadOnly(True)
        self.id_tovar_le.setText(str(goods_id))

        self._load_goods(goods_id)

    # ------------------------------------------------------------------
    def _load_combos(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            cur.execute("SELECT id_categories, name_categories FROM categories ORDER BY name_categories")
            for cid, cname in cur.fetchall():
                self.category_cb.addItem(cname, cid)

            cur.execute("SELECT id_suppliers, name_suppliers FROM suppliers ORDER BY name_suppliers")
            for sid, sname in cur.fetchall():
                self.supplier_cb.addItem(sname, sid)

            cur.execute("SELECT id_manufacturers, name_manufacturers FROM manufacturers ORDER BY name_manufacturers")
            for mid, mname in cur.fetchall():
                self.proizv_cb.addItem(mname, mid)

            cur.execute("SELECT id_units, name_units FROM units ORDER BY name_units")
            for uid, uname in cur.fetchall():
                self.unit_cb.addItem(uname, uid)

            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить справочники: {e}")

    # ------------------------------------------------------------------
    def _load_goods(self, gid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """SELECT article, good_name, good_description, unit_id, price,
                          supplier_id, manufacturer_id, good_category_id,
                          current_discount, in_stock, photo
                   FROM goods WHERE id_goods=?""",
                (gid,),
            )
            row = cur.fetchone()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось загрузить товар: {e}")
            return

        if not row:
            QMessageBox.warning(self, "Не найдено", "Товар не найден в базе данных.")
            return

        (article, name, desc, unit_id, price, supplier_id, manufacturer_id,
         category_id, discount, in_stock, photo) = row

        self.tovar_name_le.setText(name or "")
        self.tovar_description_le.setText(desc or "")
        self.tovar_price_le.setText(str(price))
        self.tovar_in_stock_le.setText(str(in_stock))
        self.current_discount_le.setText(str(discount or 0))

        self._select_by_data(self.category_cb, category_id)
        self._select_by_data(self.supplier_cb, supplier_id)
        self._select_by_data(self.proizv_cb, manufacturer_id)
        self._select_by_data(self.unit_cb, unit_id)

        self._photo_path = photo
        self._show_photo(self._resolve_photo(photo))

    # ------------------------------------------------------------------
    @staticmethod
    def _resolve_photo(photo):
        if photo:
            candidate = os.path.join(MEDIA_DIR, photo)
            if os.path.isfile(candidate):
                return candidate
        return PLACEHOLDER

    # ------------------------------------------------------------------
    def _select_by_data(self, combo, value):
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    # ------------------------------------------------------------------
    def _choose_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", MEDIA_DIR,
            "Изображения (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return

        pix = QPixmap(path)
        if pix.isNull():
            QMessageBox.warning(self, "Ошибка", "Не удалось открыть изображение.")
            return

        # Ограничение 300x200 (с сохранением пропорций)
        if pix.width() > MAX_W or pix.height() > MAX_H:
            pix = pix.scaled(MAX_W, MAX_H,
                             Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)

        base = os.path.basename(path)
        prefix = f"goods_{self.goods_id}" if self.goods_id else "goods_new"
        new_name = f"{prefix}_{base}"
        new_abs = os.path.join(MEDIA_DIR, new_name)

        os.makedirs(MEDIA_DIR, exist_ok=True)
        if not pix.save(new_abs):
            QMessageBox.warning(self, "Ошибка", "Не удалось сохранить изображение.")
            return

        self._new_photo_abs = new_abs
        self._photo_path = new_name
        self._show_photo(new_abs)

    # ------------------------------------------------------------------
    def _show_photo(self, abs_path):
        pix = QPixmap(abs_path)
        if pix.isNull():
            self.photo_lbl.setText("Нет фото")
            return
        self.photo_lbl.setPixmap(
            pix.scaled(self.photo_lbl.width(), self.photo_lbl.height(),
                       Qt.AspectRatioMode.KeepAspectRatio,
                       Qt.TransformationMode.SmoothTransformation)
        )

    # ------------------------------------------------------------------
    def _save(self):
        name = self.tovar_name_le.text().strip()
        desc = self.tovar_description_le.text().strip()
        price_text = self.tovar_price_le.text().strip().replace(",", ".")
        stock_text = self.tovar_in_stock_le.text().strip()
        discount_text = self.current_discount_le.text().strip()

        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите наименование товара.")
            return
        try:
            price = float(price_text)
            if price < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Цена должна быть неотрицательным числом.")
            return
        try:
            in_stock = int(stock_text)
            if in_stock < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Количество не может быть отрицательным.")
            return
        try:
            discount = int(discount_text) if discount_text else 0
            if discount < 0 or discount > 100:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка",
                                "Скидка должна быть целым числом от 0 до 100.")
            return

        category_id = self.category_cb.currentData()
        supplier_id = self.supplier_cb.currentData()
        manufacturer_id = self.proizv_cb.currentData()
        unit_id = self.unit_cb.currentData()

        article = self._generate_article() if self.goods_id is None else None

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            if self.goods_id is None:
                cur.execute(
                    """INSERT INTO goods
                       (article, good_name, unit_id, price, supplier_id,
                        manufacturer_id, good_category_id, current_discount,
                        in_stock, good_description, photo)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (article, name, unit_id, price, supplier_id,
                     manufacturer_id, category_id, discount, in_stock, desc,
                     self._photo_path),
                )
            else:
                if self._new_photo_abs is not None:
                    old_abs = self._old_photo_abs(self.goods_id)
                    if old_abs and os.path.exists(old_abs) \
                            and old_abs != self._new_photo_abs:
                        try:
                            os.remove(old_abs)
                        except OSError:
                            pass

                cur.execute(
                    """UPDATE goods SET
                         good_name=?, unit_id=?, price=?, supplier_id=?,
                         manufacturer_id=?, good_category_id=?,
                         current_discount=?, in_stock=?, good_description=?, photo=?
                       WHERE id_goods=?""",
                    (name, unit_id, price, supplier_id, manufacturer_id,
                     category_id, discount, in_stock, desc, self._photo_path,
                     self.goods_id),
                )

            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось сохранить товар: {e}")
            return

        self.saved.emit()

    # ------------------------------------------------------------------
    def _old_photo_abs(self, gid):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT photo FROM goods WHERE id_goods=?", (gid,))
            row = cur.fetchone()
            conn.close()
            if row and row[0]:
                return os.path.join(MEDIA_DIR, row[0])
        except sqlite3.Error:
            pass
        return None

    # ------------------------------------------------------------------
    def _generate_article(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(MAX(id_goods), 0) + 1 FROM goods")
            n = cur.fetchone()[0]
            conn.close()
            return f"A{n:05d}"
        except sqlite3.Error:
            return "A00001"

    # ------------------------------------------------------------------
    def _remove(self):
        if self.goods_id is None:
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT article FROM goods WHERE id_goods=?", (self.goods_id,))
            row = cur.fetchone()
            article = row[0] if row else None

            used = False
            if article:
                cur.execute("SELECT 1 FROM orders WHERE article LIKE ?",
                            (f"%{article}%",))
                used = cur.fetchone() is not None
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось проверить заказы: {e}")
            return

        if used:
            QMessageBox.warning(
                self, "Удаление запрещено",
                "Товар присутствует в заказах, удалить его нельзя."
            )
            return

        answer = QMessageBox.question(
            self, "Подтверждение",
            "Удалить товар? Действие необратимо.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        old_abs = self._old_photo_abs(self.goods_id)
        if old_abs and os.path.exists(old_abs):
            try:
                os.remove(old_abs)
            except OSError:
                pass

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("DELETE FROM goods WHERE id_goods=?", (self.goods_id,))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД",
                                 f"Не удалось удалить товар: {e}")
            return

        self.saved.emit()