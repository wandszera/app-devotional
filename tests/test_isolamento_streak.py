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
    # A rota de conclusão usa o fuso da conta, que nasce como UTC.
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


def _concluir(headers: dict[str, str], dia: date) -> None:
    # Dia de hoje usa update_streak; dia passado usa recalculate_streak.
    response = client.post(
        "/devotional/complete",
        params={"completed_date": dia.isoformat()},
        headers=headers,
    )
    assert response.status_code == 200


def _sequencia(headers: dict[str, str]) -> dict:
    response = client.get("/streak", headers=headers)
    assert response.status_code == 200
    return response.json()


def test_sequencia_de_ana_nao_aparece_para_bruno() -> None:
    ana, ana_id = _registrar("ana.streak@example.com")
    bruno, bruno_id = _registrar("bruno.streak@example.com")
    hoje = _hoje()

    _concluir(ana, hoje - timedelta(days=2))
    _concluir(ana, hoje - timedelta(days=1))
    _concluir(ana, hoje)

    sequencia_ana = _sequencia(ana)
    sequencia_bruno = _sequencia(bruno)

    assert sequencia_ana["user_id"] == ana_id
    assert sequencia_ana["current_streak"] == 3
    assert sequencia_ana["longest_streak"] == 3
    assert sequencia_ana["last_activity_date"] == hoje.isoformat()

    assert sequencia_bruno["user_id"] == bruno_id
    assert sequencia_bruno["current_streak"] == 0
    assert sequencia_bruno["longest_streak"] == 0
    assert sequencia_bruno["last_activity_date"] is None
    assert sequencia_bruno["latest_milestone"] is None


def test_dia_concluido_por_bruno_nao_muda_a_sequencia_de_ana() -> None:
    ana, _ = _registrar("ana.streak.muda@example.com")
    bruno, bruno_id = _registrar("bruno.streak.muda@example.com")
    hoje = _hoje()

    _concluir(ana, hoje - timedelta(days=1))
    _concluir(ana, hoje)
    sequencia_ana_antes = _sequencia(ana)

    _concluir(bruno, hoje)

    assert _sequencia(ana) == sequencia_ana_antes
    sequencia_bruno = _sequencia(bruno)
    assert sequencia_bruno["user_id"] == bruno_id
    assert sequencia_bruno["longest_streak"] == 1


def test_recalculo_de_ana_ignora_os_dias_de_bruno() -> None:
    # Bruno tem dois dias seguidos antes dos dias de Ana. Se o recálculo de
    # Ana contasse os dias de Bruno, a sequência dela sairia com 5 dias, e não 3.
    ana, ana_id = _registrar("ana.streak.recalculo@example.com")
    bruno, _ = _registrar("bruno.streak.recalculo@example.com")
    hoje = _hoje()

    _concluir(bruno, hoje - timedelta(days=4))
    _concluir(bruno, hoje - timedelta(days=3))
    _concluir(ana, hoje - timedelta(days=1))
    _concluir(ana, hoje)

    _concluir(ana, hoje - timedelta(days=2))

    sequencia_ana = _sequencia(ana)
    assert sequencia_ana["user_id"] == ana_id
    assert sequencia_ana["longest_streak"] == 3
    assert sequencia_ana["last_activity_date"] == hoje.isoformat()


def test_ana_e_bruno_no_mesmo_dia_tem_cada_um_sequencia_de_um() -> None:
    ana, ana_id = _registrar("ana.streak.mesmo@example.com")
    bruno, bruno_id = _registrar("bruno.streak.mesmo@example.com")
    hoje = _hoje()

    _concluir(ana, hoje)
    _concluir(bruno, hoje)

    sequencia_ana = _sequencia(ana)
    sequencia_bruno = _sequencia(bruno)

    assert sequencia_ana["user_id"] == ana_id
    assert sequencia_bruno["user_id"] == bruno_id
    for sequencia in (sequencia_ana, sequencia_bruno):
        assert sequencia["current_streak"] == 1
        assert sequencia["longest_streak"] == 1
        assert sequencia["last_activity_date"] == hoje.isoformat()
