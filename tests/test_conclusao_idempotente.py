from datetime import UTC, date, datetime, timedelta

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import Base, DATABASE_URL, engine
from app.main import app


client = TestClient(app)


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


def _hoje() -> date:
    # O dia de hoje segue o fuso da conta, que nasce como UTC (como em test_isolamento_hoje.py).
    return datetime.now(UTC).date()


def _registrar(email: str) -> dict[str, str]:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _concluir(headers: dict[str, str], dia: date | None = None) -> dict:
    params = {"completed_date": dia.isoformat()} if dia is not None else None
    response = client.post("/devotional/complete", params=params, headers=headers)
    assert response.status_code == 200
    return response.json()


def _sequencia(headers: dict[str, str]) -> dict:
    response = client.get("/streak", headers=headers)
    assert response.status_code == 200
    return response.json()


def _dias_concluidos(headers: dict[str, str]) -> list[str]:
    response = client.get("/progress", headers=headers)
    assert response.status_code == 200
    return [item["date"] for item in response.json()["completed_days"]]


def test_concluir_hoje_duas_vezes_responde_200_e_guarda_um_so_registro() -> None:
    ana = _registrar("ana.idempotente@example.com")

    _concluir(ana)
    _concluir(ana)

    assert _dias_concluidos(ana).count(_hoje().isoformat()) == 1


def test_segunda_conclusao_de_hoje_mantem_devocional_e_sequencia() -> None:
    ana = _registrar("ana.idempotente.sequencia@example.com")
    hoje = _hoje()
    ontem = hoje - timedelta(days=1)

    # Ontem e hoje seguidos, para a sequência já passar de 1 antes da repetição.
    _concluir(ana, ontem)
    primeira = _concluir(ana)
    assert primeira["streak"]["current_streak"] == 2

    segunda = _concluir(ana)

    assert segunda["devotional_id"] == primeira["devotional_id"]
    assert segunda["streak"]["current_streak"] == primeira["streak"]["current_streak"] == 2
    assert segunda["streak"]["longest_streak"] == primeira["streak"]["longest_streak"]
    assert segunda["feedback"]["current_streak"] == 2
    assert _sequencia(ana)["current_streak"] == 2


def test_concluir_dia_passado_duas_vezes_nao_muda_a_sequencia_de_hoje() -> None:
    ana = _registrar("ana.idempotente.passado@example.com")
    hoje = _hoje()
    ontem = hoje - timedelta(days=1)

    _concluir(ana)
    sequencia_com_hoje = _sequencia(ana)

    primeira = _concluir(ana, ontem)
    sequencia_depois_da_primeira = _sequencia(ana)

    segunda = _concluir(ana, ontem)
    sequencia_depois_da_segunda = _sequencia(ana)

    assert segunda["devotional_id"] == primeira["devotional_id"]
    assert _dias_concluidos(ana).count(ontem.isoformat()) == 1
    assert sequencia_depois_da_segunda["current_streak"] == (
        sequencia_depois_da_primeira["current_streak"]
    )
    assert sequencia_depois_da_segunda["longest_streak"] == (
        sequencia_depois_da_primeira["longest_streak"]
    )
    assert sequencia_depois_da_segunda["last_activity_date"] == (
        sequencia_com_hoje["last_activity_date"]
    )
