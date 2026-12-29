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


def test_concluir_data_futura_responde_422_com_o_motivo() -> None:
    ana = _registrar("ana.data.futura@example.com")
    amanha = _hoje() + timedelta(days=1)

    response = client.post(
        "/devotional/complete",
        params={"completed_date": amanha.isoformat()},
        headers=ana,
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "completed_date cannot be in the future"


def test_data_futura_recusada_nao_grava_progresso_nem_muda_sequencia() -> None:
    ana = _registrar("ana.data.futura.nada@example.com")
    hoje = _hoje()
    ontem = hoje - timedelta(days=1)
    amanha = hoje + timedelta(days=1)

    # Ontem e hoje seguidos, para a sequência ter um valor antes da tentativa.
    _concluir(ana, ontem)
    _concluir(ana)
    dias_antes = _dias_concluidos(ana)
    sequencia_antes = _sequencia(ana)

    response = client.post(
        "/devotional/complete",
        params={"completed_date": amanha.isoformat()},
        headers=ana,
    )

    assert response.status_code == 422
    assert _dias_concluidos(ana) == dias_antes
    assert amanha.isoformat() not in _dias_concluidos(ana)
    assert _sequencia(ana) == sequencia_antes


def test_conclusao_de_hoje_continua_200_depois_da_recusa() -> None:
    # A fila offline reenvia a conclusão de hoje depois de um 422 de data futura.
    ana = _registrar("ana.data.futura.depois@example.com")
    hoje = _hoje()
    amanha = hoje + timedelta(days=1)

    recusada = client.post(
        "/devotional/complete",
        params={"completed_date": amanha.isoformat()},
        headers=ana,
    )
    assert recusada.status_code == 422

    concluida = _concluir(ana)

    assert concluida["streak"]["current_streak"] == 1
    assert _dias_concluidos(ana).count(hoje.isoformat()) == 1
    assert amanha.isoformat() not in _dias_concluidos(ana)
