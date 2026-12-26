import re
from datetime import UTC, date, datetime

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import Base, DATABASE_URL, engine
from app.main import app


client = TestClient(app)

LITURGIA_CNBB = "https://liturgiadiaria.edicoescnbb.com.br/"
# Uma referência bíblica tem livro seguido de capítulo e versículo (ex.: "Jo 1,1" ou "Jo 1:1").
REFERENCIA_BIBLICA = re.compile(r"\b\d+[,:]\d+\b")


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


def _hoje_do_usuario(headers: dict[str, str]) -> dict:
    response = client.get("/devotional/today", headers=headers)
    assert response.status_code == 200
    return response.json()


def test_dia_sem_catalogo_responde_placeholder_sem_referencia_biblica() -> None:
    ana, _ = _registrar("ana.placeholder@example.com")

    payload = _hoje_do_usuario(ana)
    devocional = payload["devotional"]

    assert devocional["date"] == _hoje().isoformat()
    assert devocional["gospel_reference"] == ""
    assert not REFERENCIA_BIBLICA.search(devocional["content"]), (
        "o placeholder não pode inventar uma passagem bíblica"
    )
    assert not REFERENCIA_BIBLICA.search(devocional["title"])


def test_placeholder_aponta_para_a_liturgia_diaria_da_cnbb() -> None:
    ana, _ = _registrar("ana.fonte@example.com")

    devocional = _hoje_do_usuario(ana)["devotional"]

    assert devocional["source_url"] == LITURGIA_CNBB
    assert "liturgiadiaria.edicoescnbb.com.br" in devocional["source_url"]


def test_ana_e_bruno_recebem_o_mesmo_placeholder_e_ana_conclui_sem_erro() -> None:
    ana, _ = _registrar("ana.mesmo.placeholder@example.com")
    bruno, _ = _registrar("bruno.mesmo.placeholder@example.com")

    do_ana = _hoje_do_usuario(ana)
    do_bruno = _hoje_do_usuario(bruno)

    assert do_ana["devotional"]["id"] == do_bruno["devotional"]["id"]
    assert do_ana["completed"] is False

    completar = client.post("/devotional/complete", headers=ana)
    assert completar.status_code == 200

    depois = _hoje_do_usuario(ana)
    assert depois["completed"] is True
    assert depois["devotional"]["id"] == do_ana["devotional"]["id"]
    assert _hoje_do_usuario(bruno)["completed"] is False
