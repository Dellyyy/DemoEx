import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prikazy.db")


def authenticate_user(login, password):
    """Проверка логина/пароля. Возвращает (FIO, role_id) или None."""
    if not login or not password:
        return None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "SELECT FIO, role_id FROM users WHERE login = ? AND pass = ?",
            (login, password),
        )
        user = cur.fetchone()
        conn.close()
        return user
    except sqlite3.Error as e:
        print(f"Ошибка БД: {e}")
        return None


def get_curator_group_id(user_fio: str):
    """Возвращает id_groups, за которой закреплён куратор (по ФИО)."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            """SELECT g.id_groups FROM groups g
               JOIN users u ON u.id_users = g.curator_id
               WHERE u.FIO = ?""",
            (user_fio,),
        )
        row = cur.fetchone()
        conn.close()
        return row[0] if row else None
    except sqlite3.Error:
        return None