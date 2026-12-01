-- Схема и начальные данные мини-LMS. Выполняется при первом старте БД.
CREATE TABLE IF NOT EXISTS courses (
    id          SERIAL PRIMARY KEY,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS lessons (
    id         SERIAL PRIMARY KEY,
    course_id  INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    title      TEXT NOT NULL,
    content    TEXT NOT NULL DEFAULT ''
);

INSERT INTO courses (title, description) VALUES
    ('Python для начинающих', 'Базовый курс'),
    ('Git и GitHub', 'Работа с версиями');

INSERT INTO lessons (course_id, title, content) VALUES
    (1, 'Переменные и типы', 'int, float, str, bool'),
    (1, 'Условия и циклы', 'if / for / while'),
    (2, 'Первый коммит', 'git init → git add → git commit');
