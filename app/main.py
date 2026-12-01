"""API мини-LMS: курсы и уроки."""

from contextlib import contextmanager
from typing import Any, Iterator

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import db, logic

app = FastAPI(title="Mini-LMS: курсы и уроки", version="1.0.0")


class CourseIn(BaseModel):
    title: str
    description: str = ""


class LessonIn(BaseModel):
    title: str
    content: str = ""


@contextmanager
def connection() -> Iterator[Any]:
    conn = db.connect()
    try:
        yield conn
    finally:
        conn.close()


def _require_course(cur: Any, course_id: int) -> None:
    cur.execute("SELECT id FROM courses WHERE id = %s", (course_id,))
    if cur.fetchone() is None:
        raise HTTPException(status_code=404, detail="курс не найден")


@app.get("/health")
def health() -> dict[str, Any]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            row = cur.fetchone()
    return {"status": "ok", "db": row["ok"] == 1}


@app.post("/courses", status_code=201)
def create_course(payload: CourseIn) -> dict[str, Any]:
    try:
        title = logic.validate_title(payload.title)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    description = logic.clean_text(payload.description)

    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO courses (title, description) VALUES (%s, %s) "
                "RETURNING id, title, description",
                (title, description),
            )
            row = cur.fetchone()
        conn.commit()
    return logic.course_view(row)


@app.get("/courses")
def list_courses() -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, description FROM courses ORDER BY id")
            rows = cur.fetchall()
    return [logic.course_view(row) for row in rows]


@app.post("/courses/{course_id}/lessons", status_code=201)
def add_lesson(course_id: int, payload: LessonIn) -> dict[str, Any]:
    try:
        title = logic.validate_title(payload.title)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    content = logic.clean_text(payload.content)

    with connection() as conn:
        with conn.cursor() as cur:
            _require_course(cur, course_id)
            cur.execute(
                "INSERT INTO lessons (course_id, title, content) "
                "VALUES (%s, %s, %s) RETURNING id, course_id, title, content",
                (course_id, title, content),
            )
            row = cur.fetchone()
        conn.commit()
    return logic.lesson_view(row)


@app.get("/courses/{course_id}/lessons")
def list_lessons(course_id: int) -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            _require_course(cur, course_id)
            cur.execute(
                "SELECT id, course_id, title, content FROM lessons "
                "WHERE course_id = %s ORDER BY id",
                (course_id,),
            )
            rows = cur.fetchall()
    return [logic.lesson_view(row) for row in rows]
