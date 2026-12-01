"""Чистая логика мини-LMS, не зависящая от базы данных."""

from typing import Any, Mapping


def clean_text(value: str) -> str:
    """Сжать пробелы и обрезать края."""
    return " ".join(value.split())


def validate_title(value: str, field: str = "title") -> str:
    """Название не может быть пустым после очистки."""
    cleaned = clean_text(value)
    if not cleaned:
        raise ValueError(f"{field} must not be empty")
    return cleaned


def course_view(row: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row.get("description") or "",
    }


def lesson_view(row: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "course_id": row["course_id"],
        "title": row["title"],
        "content": row.get("content") or "",
    }


def course_exists(rows: list[Mapping[str, Any]], course_id: int) -> bool:
    return any(row["id"] == course_id for row in rows)
