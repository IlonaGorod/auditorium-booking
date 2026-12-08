#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "auditorium.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


CREATE_SQL = """
CREATE TABLE IF NOT EXISTS Пользователь (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    фио VARCHAR(100) NOT NULL,
    роль VARCHAR(50) NOT NULL,
    логин VARCHAR(50) NOT NULL UNIQUE,
    пароль VARCHAR(100) NOT NULL,
    активен BOOLEAN DEFAULT TRUE,
    фото VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS Аудитория (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    номер VARCHAR(20) NOT NULL,
    корпус VARCHAR(20) NOT NULL,
    этаж INT NOT NULL,
    тип VARCHAR(50) NOT NULL,
    статус VARCHAR(50) DEFAULT 'Свободна',
    вместимость INT NOT NULL
);

CREATE TABLE IF NOT EXISTS Бронь (
    пользователь_id INT NOT NULL,
    аудитория_id INT NOT NULL,
    дата DATE NOT NULL,
    пара INT NOT NULL,
    цель VARCHAR(100) NOT NULL,
    статус VARCHAR(50) DEFAULT 'Подтверждена',
    время_создания TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (пользователь_id, аудитория_id, дата, пара)
);

CREATE TABLE IF NOT EXISTS ЗаявкаНаРемонт (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    аудитория_id INT NOT NULL,
    неисправность VARCHAR(255) NOT NULL,
    дата_создания DATE DEFAULT CURRENT_DATE,
    статус VARCHAR(50) DEFAULT 'Новая',
    исполнитель VARCHAR(100)
);
"""


def init_db() -> None:
    """Создаёт таблицы и заполняет справочники, если они пусты."""
    with get_connection() as conn:
        conn.executescript(CREATE_SQL)

        # --- пользователи ---
        cur = conn.execute("SELECT COUNT(*) FROM Пользователь")
        if cur.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO Пользователь (фио, роль, логин, пароль) VALUES (?, ?, ?, ?)",
                [
                    ("Иванов Иван Иванович", "Преподаватель", "ivanov", "pass1"),
                    ("Петрова Анна Сергеевна", "Диспетчер", "petrova", "pass2"),
                    ("Сидоров Петр Алексеевич", "Завхоз", "sidorov", "pass3"),
                    ("Кузнецов Дмитрий Николаевич", "Администратор", "admin", "admin"),
                    ("Михайлов Сергей Павлович", "Заместитель директора", "mihailov", "pass6"),
                ],
            )

        # --- аудитории ---
        cur = conn.execute("SELECT COUNT(*) FROM Аудитория")
        if cur.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO Аудитория (номер, корпус, этаж, тип, вместимость) VALUES (?, ?, ?, ?, ?)",
                [
                    ("101", "А", 1, "Лекционная", 100),
                    ("102", "А", 1, "Семинарская", 30),
                    ("201", "А", 2, "Лаборатория", 25),
                    ("202", "А", 2, "Компьютерный класс", 20),
                    ("301", "Б", 3, "Лекционная", 150),
                    ("302", "Б", 3, "Семинарская", 35),
                    ("401", "Б", 4, "Лаборатория", 15),
                    ("402", "Б", 4, "Компьютерный класс", 20),
                    ("501", "В", 5, "Актовый зал", 300),
                    ("502", "В", 5, "Семинарская", 25),
                ],
            )

        # --- заявки на ремонт ---
        cur = conn.execute("SELECT COUNT(*) FROM ЗаявкаНаРемонт")
        if cur.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO ЗаявкаНаРемонт (аудитория_id, неисправность, статус, исполнитель) "
                "VALUES (?, ?, ?, ?)",
                [
                    (3, "Сломан проектор", "В работе", "ООО ТехСервис"),
                    (7, "Не работает кондиционер", "Новая", "ИП Смирнов"),
                    (8, "Проблемы с электрикой", "В работе", "ООО ЭлектроМонтаж"),
                    (5, "Порван экран", "В работе", "ООО ЭкранСервис"),
                    (6, "Протечка крыши", "Новая", None),
                ],
            )

        # --- брони (чтобы журнал был заполнен) ---
        cur = conn.execute("SELECT COUNT(*) FROM Бронь")
        if cur.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO Бронь (пользователь_id, аудитория_id, дата, пара, цель) "
                "VALUES (?, ?, ?, ?, ?)",
                [
                    (1, 1, "2026-12-10", 1, "Занятие"),
                    (1, 2, "2026-12-10", 2, "Занятие"),
                    (2, 3, "2026-12-10", 1, "Семинар"),
                    (3, 4, "2026-12-11", 3, "Лабораторная"),
                    (1, 5, "2026-12-11", 2, "Компьютерный класс"),
                    (4, 6, "2026-12-12", 4, "Лекция"),
                    (1, 7, "2026-12-12", 5, "Консультация"),
                    (2, 8, "2026-12-13", 1, "Лабораторная"),
                    (3, 9, "2026-12-13", 2, "Занятие"),
                    (1, 10, "2026-12-14", 3, "Семинар"),
                ],
            )

        conn.commit()
