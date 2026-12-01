"""Подключение к PostgreSQL с ожиданием готовности контейнера БД."""

import os
import time

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://lms_user:change_me@db:5432/lms"
)


def connect(retries: int = 30, delay: float = 1.0) -> psycopg.Connection:
    """Повторяем попытки, пока БД не ответит (compose ждёт healthcheck anyway)."""
    last_error: Exception | None = None
    for _ in range(retries):
        try:
            return psycopg.connect(DATABASE_URL, row_factory=dict_row)
        except psycopg.OperationalError as exc:
            last_error = exc
            time.sleep(delay)
    raise RuntimeError(f"База данных недоступна: {last_error}")
