# Задача 6: Мини-LMS: курсы и уроки

[![Docker Compose check](https://github.com/valeriyabasatsckaya/docker-lms-task6/actions/workflows/docker-check.yml/badge.svg)](https://github.com/valeriyabasatsckaya/docker-lms-task6/actions/workflows/docker-check.yml)

**Студент:** Басацкая В.

**Постановка задачи (скопирована из списка):** API курсов + PostgreSQL. Compose: `api` и `db`. Создать курс, добавить урок, список уроков курса. Том для персистентности БД.

**Цель лабораторной:** упаковать учебное приложение в контейнер и организовать многосервисный запуск через Docker Compose: приложение + зависимость (БД), сеть, том, переменные окружения и ожидание готовности.

## Структура репозитория

| Файл | Содержание |
|---|---|
| `app/` | FastAPI-приложение: `main.py` (эндпоинты), `db.py` (подключение с ретраями), `logic.py` (чистая логика) |
| `Dockerfile` | Образ API на базе официального `python:3.12-slim`, с healthcheck |
| `compose.yaml` | Два сервиса: `api` и `db`, именованная сеть `lms-net`, том `pgdata` |
| `db/init.sql` | Схема и начальные данные (2 курса, 3 урока) при первом старте БД |
| `.env.example` | Пример переменных окружения, только учебные значения |
| `.github/workflows/docker-check.yml` | CI: pytest + реальный `docker compose up` и smoke-проверка |
| `tests/` | Тесты логики и статическая проверка Compose |
| `requirements*.txt` | Зависимости приложения и тестов |

## Архитектура

```mermaid
flowchart LR
    U[Пользователь] -- http://localhost:8000 --> A[api: FastAPI]
    A -- SQL через сеть lms-net --> D[(db: PostgreSQL 16)]
    D --> V[том pgdata]
    D -.-> I[db/init.sql при первом запуске]
```

| Сервис | Образ | Порт наружу | Зависимость |
|---|---|---|---|
| `api` | собирается из `Dockerfile` | `8000:8000` | ждёт `db` через `depends_on: condition: service_healthy` |
| `db` | `postgres:16-alpine` | не пробрасывается | данные в `pgdata`, схема из `db/init.sql` |

Порт БД **не** открыт на хост: приложение обращается к ней только по Docker-сети `lms-task6-net`.

## Запуск с нуля

```bash
# 1. переменные окружения (в репозитории лежит только пример)
cp .env.example .env        # Windows: copy .env.example .env

# 2. собрать и поднять стек
docker compose up --build -d

# 3. посмотреть состояние и логи
docker compose ps
docker compose logs -f api
```

Остановка с удалением тома (вернёт БД к начальному состоянию):

```bash
docker compose down -v
```

Без `-v` данные курсов сохраняются в томе `pgdata` между перезапусками.

## Проверка работоспособности

Healthcheck приложения и БД настроены в `Dockerfile` и `compose.yaml`; проверить вручную можно так:

```bash
# 1. здоровье API и связи с БД
curl http://localhost:8000/health
# {"status":"ok","db":true}

# 2. стартовые курсы из init.sql
curl http://localhost:8000/courses

# 3. создать курс
curl -X POST http://localhost:8000/courses \
  -H 'Content-Type: application/json' \
  -d '{"title":"Тестовый курс","description":"Проверка JSON"}'

# 4. добавить урок в курс 1
curl -X POST http://localhost:8000/courses/1/lessons \
  -H 'Content-Type: application/json' \
  -d '{"title":"Урок из README","content":"Материал урока"}'

# 5. список уроков курса 1
curl http://localhost:8000/courses/1/lessons
```

Ожидаемо: `/health` возвращает `db: true`, курсы и уроки отдаются списками, новый урок появляется в курсе 1. Документация API доступна по адресу `http://localhost:8000/docs`.

## Локальные тесты без Docker

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Тесты проверяют логику курсов/уроков и конфигурацию Compose (два сервиса, том, сеть, `depends_on`, healthcheck, `.env.example`).

## Проверка в CI

Пайплайн [«Docker Compose check»](.github/workflows/docker-check.yml) запускается на `push` и `pull_request`:

1. `unit` — `pytest` на чистой машине.
2. `compose-smoke` — копирует `.env.example` в `.env`, выполняет `docker compose up --build -d`, ждёт `/health`, затем через `curl` создаёт курс, добавляет урок и читает список уроков; в конце выводит логи и делает `docker compose down -v`.

Бейдж вверху README показывает статус; подробности — во вкладке [Actions](https://github.com/valeriyabasatsckaya/docker-lms-task6/actions). На рабочей машине Docker локально не был установлен, поэтому реальный прогон стека выполнен в GitHub Actions на раннере с Docker.

**Безопасность:** реальных секретов в репозитории нет — `.env` игнорируется Git, в `.env.example` стоит явный плейсхолдер `change_me`.

**Репозиторий:** https://github.com/valeriyabasatsckaya/docker-lms-task6
