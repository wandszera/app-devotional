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


def _registrar(email: str) -> dict:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 201
    return response.json()


def _entrar(email: str) -> dict:
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 200
    return response.json()


def _renovar(refresh_token: str):
    return client.post("/auth/refresh", json={"refresh_token": refresh_token})


def _sair(refresh_token: str):
    return client.post("/auth/logout", json={"refresh_token": refresh_token})


def test_logout_de_ana_nao_revoga_a_sessao_de_bruno() -> None:
    ana = _registrar("ana.sessao@example.com")
    bruno = _registrar("bruno.sessao@example.com")

    saida = _sair(ana["refresh_token"])
    assert saida.status_code == 204

    renovacao = _renovar(bruno["refresh_token"])
    assert renovacao.status_code == 200
    assert renovacao.json()["refresh_token"] != bruno["refresh_token"]


def test_reapresentar_refresh_de_ana_derruba_so_as_sessoes_de_ana() -> None:
    ana_registro = _registrar("ana.reuso@example.com")
    ana_login = _entrar("ana.reuso@example.com")
    bruno = _registrar("bruno.reuso@example.com")

    # Ana rotaciona a sessão do cadastro; o token antigo fica revogado.
    rotacionado = _renovar(ana_registro["refresh_token"])
    assert rotacionado.status_code == 200

    # Reapresentar o token já usado é tratado como vazamento: 401 e
    # revogação de todas as sessões de Ana, inclusive a do login.
    reuso = _renovar(ana_registro["refresh_token"])
    assert reuso.status_code == 401
    assert _renovar(rotacionado.json()["refresh_token"]).status_code == 401
    assert _renovar(ana_login["refresh_token"]).status_code == 401

    # A sessão viva de Bruno continua trocando por um novo par.
    renovacao_bruno = _renovar(bruno["refresh_token"])
    assert renovacao_bruno.status_code == 200
    assert renovacao_bruno.json()["refresh_token"] != bruno["refresh_token"]


def test_logout_com_token_inexistente_nao_altera_a_sessao_de_bruno() -> None:
    _registrar("ana.inexistente@example.com")
    bruno = _registrar("bruno.inexistente@example.com")

    saida = _sair("x" * 40)
    assert saida.status_code == 204

    renovacao = _renovar(bruno["refresh_token"])
    assert renovacao.status_code == 200
