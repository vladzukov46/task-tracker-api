"""Инициализация таблиц PostgreSQL. Имеющиеся данные не удаляются."""
from .database import Base, engine
from . import models  # Регистрирует ORM-модели в Base.metadata.


def main():
    Base.metadata.create_all(bind=engine)
    print("Таблицы PostgreSQL готовы.")


if __name__ == "__main__":
    main()
