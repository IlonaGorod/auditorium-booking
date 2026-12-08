#Назначение: бизнес-логика системы учёта и бронирования учебных аудиторий
#Автор: Городенская И.С., Ермолина М.А.
#Дата: 08.12.2026
from database import init_db
from ui import start_app

if __name__ == "__main__":
    init_db()
    start_app()
