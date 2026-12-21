import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "obuv.db")


def authenticate_user(login, password):
    if not login or not password:
        return None
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT FIO, role_id FROM users WHERE login = ? AND pass = ?",
                    (login, password))
        user = cur.fetchone()
        conn.close()
        return user
    except sqlite3.Error as e:
        print(f"Ошибка БД: {e}")
        return None