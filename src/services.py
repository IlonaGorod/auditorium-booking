#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026
from typing import List

from database import get_connection
from utils import is_valid_date


def validate_booking(data: dict) -> List[str]:
    errors = []
    if not data.get("user_id"):
        errors.append("Не указан преподаватель (user_id).")
    if not data.get("auditorium_id"):
        errors.append("Не указана аудитория.")
    if not data.get("date"):
        errors.append("Не указана дата бронирования.")
    elif not is_valid_date(str(data["date"])):
        errors.append("Дата должна быть в формате ГГГГ-ММ-ДД.")
    if data.get("lesson") not in range(1, 8):
        errors.append("Номер пары должен быть от 1 до 7.")
    if not str(data.get("purpose", "")).strip():
        errors.append("Не указана цель бронирования.")
    return errors


def check_availability(auditorium_id: int, date: str, lesson: int) -> tuple:
    """Возвращает (свободна: bool, причина: str)."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT COUNT(*) FROM ЗаявкаНаРемонт "
            "WHERE аудитория_id = ? AND статус IN ('Новая', 'В работе')",
            (auditorium_id,),
        )
        if cur.fetchone()[0] > 0:
            return False, "Аудитория находится на ремонте."

        cur = conn.execute(
            "SELECT COUNT(*) FROM Бронь "
            "WHERE аудитория_id = ? AND дата = ? AND пара = ? "
            "AND статус = 'Подтверждена'",
            (auditorium_id, date, lesson),
        )
        if cur.fetchone()[0] > 0:
            return False, "Конфликт: аудитория занята на эту дату и пару."
    return True, "Аудитория свободна"


def create_booking(data: dict) -> int:
    errors = validate_booking(data)
    if errors:
        raise ValueError("; ".join(errors))

    free, reason = check_availability(
        data["auditorium_id"], data["date"], data["lesson"]
    )
    if not free:
        raise ValueError(reason)

    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO Бронь (пользователь_id, аудитория_id, дата, пара, цель, статус) "
            "VALUES (?, ?, ?, ?, ?, 'Подтверждена')",
            (data["user_id"], data["auditorium_id"], data["date"],
             data["lesson"], data["purpose"]),
        )
        conn.commit()
        return cur.lastrowid
