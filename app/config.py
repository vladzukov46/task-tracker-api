"""Настройки приложения из переменных окружения."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

if not DATABASE_URL.startswith("postgresql+psycopg://"):
    raise RuntimeError("Укажите DATABASE_URL для PostgreSQL в .env.")
if len(JWT_SECRET.encode("utf-8")) < 32 or JWT_SECRET == "CHANGE_ME":
    raise RuntimeError("Задайте случайный JWT_SECRET (не менее 32 байт).")
if not 1 <= JWT_EXPIRE_MINUTES <= 1440:
    raise RuntimeError("JWT_EXPIRE_MINUTES должен быть от 1 до 1440.")
