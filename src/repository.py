#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026
from database import get_connection


# ---------- пользователи ----------
def find_user(login: str, password: str):
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, фио, роль, логин FROM Пользователь "
            "WHERE логин = ? AND пароль = ? AND активен = 1",
            (login, password),
        ).fetchone()


def login_exists(login: str) -> bool:
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM Пользователь WHERE логин = ?", (login,)
        ).fetchone()[0] > 0


def create_user(fio: str, role: str, login: str, password: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO Пользователь (фио, роль, логин, пароль) VALUES (?, ?, ?, ?)",
            (fio, role, login, password),
        )
        conn.commit()
        return cur.lastrowid


def get_all_users():
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, фио, логин, роль FROM Пользователь ORDER BY id"
        ).fetchall()


# ---------- брони ----------
def get_all_bookings():
    """Журнал: rowid, ФИО, аудитория, дата, пара, цель, статус."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT б.rowid, п.фио, "
            "       а.корпус || '-' || а.номер AS ауд, "
            "       б.дата, б.пара, б.цель, б.статус "
            "FROM Бронь б "
            "JOIN Пользователь п ON б.пользователь_id = п.id "
            "JOIN Аудитория а ON б.аудитория_id = а.id "
            "ORDER BY б.дата, б.пара"
        ).fetchall()


def get_booking(bid: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT rowid, пользователь_id, аудитория_id, дата, пара, цель, статус "
            "FROM Бронь WHERE rowid = ?", (bid,)
        ).fetchone()


def update_booking(bid: int, field: str, value) -> int:
    if field not in ("цель", "статус"):
        raise ValueError("Недопустимое поле")
    with get_connection() as conn:
        cur = conn.execute(f"UPDATE Бронь SET {field} = ? WHERE rowid = ?", (value, bid))
        conn.commit()
        return cur.rowcount


def delete_booking(bid: int) -> int:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM Бронь WHERE rowid = ?", (bid,))
        conn.commit()
        return cur.rowcount


# ---------- аудитории ----------
def get_all_auditoriums():
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, номер, корпус, этаж, тип, статус, вместимость "
            "FROM Аудитория ORDER BY корпус, номер"
        ).fetchall()


# ---------- ремонты ----------
def get_all_repairs():
    with get_connection() as conn:
        return conn.execute(
            "SELECT з.id, з.аудитория_id, а.корпус || '-' || а.номер, "
            "з.неисправность, з.дата_создания, з.статус, з.исполнитель "
            "FROM ЗаявкаНаРемонт з JOIN Аудитория а ON з.аудитория_id = а.id "
            "ORDER BY з.id DESC"
        ).fetchall()
