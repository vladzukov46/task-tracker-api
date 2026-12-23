"""Создает локальный .env со случайными секретами. Не изменяет существующий файл."""
from pathlib import Path
from secrets import token_urlsafe


def main():
    directory = Path(__file__).resolve().parent
    destination = directory / ".env"
    if destination.exists():
        print(".env уже существует. Настройки не изменены.")
        return

    password = token_urlsafe(24)
    secret = token_urlsafe(48)
    content = (directory / ".env.example").read_text(encoding="utf-8")
    content = content.replace("POSTGRES_PASSWORD=CHANGE_ME", f"POSTGRES_PASSWORD={password}")
    content = content.replace("task_user:CHANGE_ME", f"task_user:{password}")
    content = content.replace("JWT_SECRET=CHANGE_ME", f"JWT_SECRET={secret}")
    try:
        with destination.open("x", encoding="utf-8") as file:
            file.write(content)
    except FileExistsError:
        print(".env уже существует. Настройки не изменены.")
        return
    print(".env создан. Не добавляйте его в Git.")


if __name__ == "__main__":
    main()
