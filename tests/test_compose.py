"""Статическая проверка конфигурации Docker Compose."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_compose() -> dict:
    return yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))


def test_compose_has_two_services():
    config = load_compose()
    assert {"api", "db"} <= set(config["services"])


def test_db_uses_volume_and_init_script():
    db = load_compose()["services"]["db"]
    assert db["image"].startswith("postgres:")
    assert any("pgdata:" in mount for mount in db["volumes"])
    assert any("init.sql" in mount for mount in db["volumes"])
    assert "healthcheck" in db


def test_api_waits_for_healthy_db():
    api = load_compose()["services"]["api"]
    assert api["depends_on"]["db"]["condition"] == "service_healthy"
    assert api["ports"] == ["8000:8000"]
    assert "DATABASE_URL" in api["environment"]


def test_custom_network_is_declared():
    config = load_compose()
    assert "lms-net" in config["networks"]
    assert config["networks"]["lms-net"]["name"] == "lms-task6-net"
    for service in config["services"].values():
        assert "lms-net" in service["networks"]


def test_dockerfile_has_healthcheck():
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "HEALTHCHECK" in text
    assert "/health" in text


def test_env_example_has_no_real_secret():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "POSTGRES_PASSWORD=change_me" in text
    assert "DATABASE_URL=" in text
