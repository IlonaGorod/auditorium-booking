#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class User:
    id: int
    fio: str
    role: str
    login: str


@dataclass
class Booking:
    user_id: int
    auditorium_id: int
    date: date
    lesson: int
    purpose: str
    status: str = "Подтверждена"
    created_at: Optional[datetime] = None
    id: Optional[int] = None

    def __str__(self) -> str:
        return (f"Бронь #{self.id}: ауд. {self.auditorium_id}, "
                f"{self.date}, пара {self.lesson}, {self.purpose} "
                f"[{self.status}]")
