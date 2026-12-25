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
    # O GET /devotional/today usa o fuso da conta, que nasce como UTC.
    return datetime.now(UTC).date()


def _registrar(email: str) -> tuple[dict[str, str], int]:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 201
    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    return headers, me.json()["user"]["id"]


def _concluir_hoje(headers: dict[str, str]) -> None:
    response = client.post("/devotional/complete", headers=headers)
    assert response.status_code == 200


def _favoritar(headers: dict[str, str], devotional_id: int) -> bool:
    response = client.post(f"/devotional/{devotional_id}/favorite", headers=headers)
    assert response.status_code == 200
    return response.json()["is_favorited"]


def _hoje_do_usuario(headers: dict[str, str]) -> dict:
    response = client.get("/devotional/today", headers=headers)
    assert response.status_code == 200
    return response.json()


def test_conclusao_de_ana_nao_marca_hoje_para_bruno() -> None:
    ana, _ = _registrar("ana.hoje@example.com")
    bruno, _ = _registrar("bruno.hoje@example.com")

    hoje_ana_antes = _hoje_do_usuario(ana)
    assert hoje_ana_antes["completed"] is False

    _concluir_hoje(ana)

    hoje_ana = _hoje_do_usuario(ana)
    assert hoje_ana["completed"] is True
    assert hoje_ana["guidance"]["current_streak"] == 1

    hoje_bruno = _hoje_do_usuario(bruno)
    assert hoje_bruno["devotional"]["id"] == hoje_ana["devotional"]["id"]
    assert hoje_bruno["completed"] is False
    assert hoje_bruno["guidance"]["current_streak"] == 0


def test_conclusao_de_bruno_nao_muda_o_hoje_de_ana() -> None:
    ana, _ = _registrar("ana.hoje.muda@example.com")
    bruno, _ = _registrar("bruno.hoje.muda@example.com")
    hoje = _hoje()

    # Ana tem sequência de dois dias, então o estado de hoje dela tem valores não nulos.
    _concluir_hoje_no_dia(ana, hoje - timedelta(days=1))
    _concluir_hoje(ana)
    hoje_ana_antes = _hoje_do_usuario(ana)
    assert hoje_ana_antes["completed"] is True
    assert hoje_ana_antes["guidance"]["current_streak"] == 2

    _concluir_hoje(bruno)

    assert _hoje_do_usuario(ana) == hoje_ana_antes
    hoje_bruno = _hoje_do_usuario(bruno)
    assert hoje_bruno["completed"] is True
    assert hoje_bruno["guidance"]["current_streak"] == 1


def test_favorito_de_ana_nao_aparece_para_bruno() -> None:
    ana, _ = _registrar("ana.hoje.favorito@example.com")
    bruno, _ = _registrar("bruno.hoje.favorito@example.com")

    devocional_id = _hoje_do_usuario(ana)["devotional"]["id"]
    assert _favoritar(ana, devocional_id) is True

    hoje_ana = _hoje_do_usuario(ana)
    assert hoje_ana["is_favorited"] is True

    hoje_bruno = _hoje_do_usuario(bruno)
    assert hoje_bruno["devotional"]["id"] == devocional_id
    assert hoje_bruno["is_favorited"] is False


def _concluir_hoje_no_dia(headers: dict[str, str], dia: date) -> None:
    # Dia passado usa recalculate_streak, como na rota de conclusão com completed_date.
    response = client.post(
        "/devotional/complete",
        params={"completed_date": dia.isoformat()},
        headers=headers,
    )
    assert response.status_code == 200
