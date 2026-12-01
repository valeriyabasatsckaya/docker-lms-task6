import pytest

from app.logic import clean_text, course_exists, course_view, lesson_view, validate_title


def test_clean_text_collapses_whitespace():
    assert clean_text("  курс   Python  ") == "курс Python"


def test_validate_title_returns_cleaned_value():
    assert validate_title("  Урок 1  ") == "Урок 1"


@pytest.mark.parametrize("bad_title", ["", "   ", "\n\t "])
def test_validate_title_rejects_empty(bad_title):
    with pytest.raises(ValueError, match="must not be empty"):
        validate_title(bad_title)


def test_validate_title_uses_field_name_in_error():
    with pytest.raises(ValueError, match="description must not be empty"):
        validate_title("", field="description")


def test_course_view_fills_empty_description():
    assert course_view({"id": 7, "title": "Курс", "description": None}) == {
        "id": 7,
        "title": "Курс",
        "description": "",
    }


def test_lesson_view_fills_empty_content():
    assert lesson_view(
        {"id": 3, "course_id": 1, "title": "Урок", "content": None}
    ) == {"id": 3, "course_id": 1, "title": "Урок", "content": ""}


def test_course_exists_checks_id():
    rows = [{"id": 1}, {"id": 2}]
    assert course_exists(rows, 2) is True
    assert course_exists(rows, 99) is False
