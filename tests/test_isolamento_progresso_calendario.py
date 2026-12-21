from datetime import date

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import Base, DATABASE_URL, engine
from app.main import app


client = TestClient(app)

# Catálogo semeado em app/db/init_db.py: 1 a 3 de setembro de 2026, todos com
# referência ao Evangelho, portanto aparecem em /devotional/calendar.
PRIMEIRO_DIA = date(2026, 9, 1)
ULTIMO_DIA = date(2026, 9, 3)

CAMPOS_DO_CALENDARIO = {
    "id",
    "title",
    "content",
    "date",
    "liturgical_title",
    "gospel_reference",
    "source_url",
}


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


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
    response = client.post(
        "/devotional/complete",
        params={"completed_date": dia.isoformat()},
        headers=headers,
    )
    assert response.status_code == 200


def _progresso(headers: dict[str, str]) -> dict:
    response = client.get("/progress", headers=headers)
    assert response.status_code == 200
    return response.json()


def _calendario(headers: dict[str, str]) -> list[dict]:
    response = client.get(
        "/devotional/calendar",
        params={
            "start_date": PRIMEIRO_DIA.isoformat(),
            "end_date": ULTIMO_DIA.isoformat(),
        },
        headers=headers,
    )
    assert response.status_code == 200
    return response.json()["devotionals"]


def test_progresso_traz_so_os_dias_do_proprio_usuario() -> None:
    ana, ana_id = _registrar("ana.isolamento@example.com")
    bruno, bruno_id = _registrar("bruno.isolamento@example.com")

    # Os dois concluem o mesmo dia (2 de setembro) para ver que cada um
    # recebe só a própria linha, e não a do outro.
    _concluir(ana, date(2026, 9, 1))
    _concluir(ana, date(2026, 9, 2))
    _concluir(bruno, date(2026, 9, 2))
    _concluir(bruno, date(2026, 9, 3))

    progresso_ana = _progresso(ana)
    progresso_bruno = _progresso(bruno)

    assert progresso_ana["user_id"] == ana_id
    assert progresso_bruno["user_id"] == bruno_id
    assert sorted(item["date"] for item in progresso_ana["completed_days"]) == [
        "2026-09-01",
        "2026-09-02",
    ]
    assert sorted(item["date"] for item in progresso_bruno["completed_days"]) == [
        "2026-09-02",
        "2026-09-03",
    ]
    assert all(item["user_id"] == ana_id for item in progresso_ana["completed_days"])
    assert all(item["user_id"] == bruno_id for item in progresso_bruno["completed_days"])


def test_calendario_e_o_mesmo_para_todos_e_nao_muda_com_a_conclusao_de_outro() -> None:
    ana, _ = _registrar("ana.calendario@example.com")
    bruno, _ = _registrar("bruno.calendario@example.com")

    calendario_ana_antes = _calendario(ana)
    calendario_bruno_antes = _calendario(bruno)

    assert [item["date"] for item in calendario_ana_antes] == [
        "2026-09-01",
        "2026-09-02",
        "2026-09-03",
    ]
    assert calendario_ana_antes == calendario_bruno_antes

    _concluir(bruno, date(2026, 9, 1))
    _concluir(bruno, date(2026, 9, 2))

    assert _calendario(ana) == calendario_ana_antes
    assert _calendario(bruno) == calendario_bruno_antes


def test_calendario_nao_traz_dados_de_progresso_de_nenhum_usuario() -> None:
    ana, _ = _registrar("ana.campos@example.com")
    bruno, _ = _registrar("bruno.campos@example.com")

    _concluir(bruno, date(2026, 9, 1))

    for headers in (ana, bruno):
        for item in _calendario(headers):
            assert set(item.keys()) == CAMPOS_DO_CALENDARIO
