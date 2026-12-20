import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "school.db")

ROLE_ADMIN = 1
ROLE_TECH = 2
ROLE_TEACHER = 3
ROLE_DELETED = 4

STATUS_NEW = 1
STATUS_IN_WORK = 2
STATUS_DONE = 3
STATUS_WRITTEN_OFF = 4


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def authenticate_user(login, password):
    if not login or not password:
        return None
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT id_users, role_id, full_name FROM users "
            "WHERE login=? AND pass=? AND role_id<>?",
            (login, password, ROLE_DELETED),
        )
        user = cur.fetchone()
        conn.close()
        return user
    except sqlite3.Error as e:
        print(f"Ошибка БД: {e}")
        return None


def format_date(iso_value):
    """ISO 'YYYY-MM-DD' -> 'DD.MM.YYYY'. Пустое/None -> ''."""
    if not iso_value:
        return ""
    s = str(iso_value)
    parts = s.split("-")
    if len(parts) == 3:
        return f"{parts[2]}.{parts[1]}.{parts[0]}"
    return s