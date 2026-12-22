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


def _configurar_notificacao(headers: dict[str, str], **campos: object) -> dict:
    corpo = {
        "enabled": True,
        "reminder_time": "08:00",
        "timezone": "UTC",
        "push_token": "",
    }
    corpo.update(campos)
    response = client.put("/notifications/settings", json=corpo, headers=headers)
    assert response.status_code == 200
    return response.json()


def _notificacao(headers: dict[str, str]) -> dict:
    response = client.get("/notifications/settings", headers=headers)
    assert response.status_code == 200
    return response.json()


def _perfil(headers: dict[str, str]) -> dict:
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    return response.json()["user"]


def test_configuracao_de_notificacao_de_ana_nao_muda_a_de_bruno() -> None:
    ana, ana_id = _registrar("ana.notif@example.com")
    bruno, bruno_id = _registrar("bruno.notif@example.com")

    antes_bruno = _notificacao(bruno)

    _configurar_notificacao(
        ana,
        enabled=False,
        reminder_time="07:30",
        timezone="America/Sao_Paulo",
        push_token="token-ana",
    )

    config_ana = _notificacao(ana)
    assert config_ana["user_id"] == ana_id
    assert config_ana["enabled"] is False
    assert config_ana["reminder_time"] == "07:30"
    assert config_ana["timezone"] == "America/Sao_Paulo"
    assert config_ana["push_token"] == "token-ana"

    assert _notificacao(bruno) == antes_bruno
    assert _notificacao(bruno)["user_id"] == bruno_id


def test_configuracao_de_notificacao_de_bruno_nao_muda_a_de_ana() -> None:
    ana, ana_id = _registrar("ana.notif.inversa@example.com")
    bruno, bruno_id = _registrar("bruno.notif.inversa@example.com")

    _configurar_notificacao(
        ana,
        reminder_time="06:45",
        timezone="Europe/Lisbon",
        push_token="token-ana-inversa",
    )
    antes_ana = _notificacao(ana)

    _configurar_notificacao(
        bruno,
        enabled=False,
        reminder_time="21:15",
        timezone="America/Recife",
        push_token="token-bruno",
    )

    assert _notificacao(ana) == antes_ana
    config_bruno = _notificacao(bruno)
    assert config_bruno["user_id"] == bruno_id
    assert config_bruno["reminder_time"] == "21:15"
    assert config_bruno["push_token"] == "token-bruno"


def test_perfil_de_ana_nao_muda_o_de_bruno() -> None:
    ana, ana_id = _registrar("ana.perfil@example.com")
    bruno, _ = _registrar("bruno.perfil@example.com")

    antes_bruno = _perfil(bruno)
    antes_ana = _perfil(ana)

    response = client.put(
        "/auth/me",
        json={"name": "Ana Souza", "bio": "Leitora da manhã"},
        headers=ana,
    )
    assert response.status_code == 200
    atualizado = response.json()["user"]
    assert atualizado["id"] == ana_id
    assert atualizado["name"] == "Ana Souza"
    assert atualizado["bio"] == "Leitora da manhã"

    depois_ana = _perfil(ana)
    assert depois_ana["name"] == "Ana Souza"
    assert depois_ana["bio"] == "Leitora da manhã"
    assert depois_ana["email"] == antes_ana["email"]
    assert depois_ana["id"] == antes_ana["id"]

    assert _perfil(bruno) == antes_bruno


def test_perfil_de_bruno_nao_muda_o_de_ana() -> None:
    ana, _ = _registrar("ana.perfil.inversa@example.com")
    bruno, bruno_id = _registrar("bruno.perfil.inversa@example.com")

    client.put(
        "/auth/me",
        json={"name": "Ana Original", "bio": "Bio da Ana"},
        headers=ana,
    )
    antes_ana = _perfil(ana)

    response = client.put(
        "/auth/me",
        json={"name": "Bruno Lima", "bio": "Bio do Bruno"},
        headers=bruno,
    )
    assert response.status_code == 200
    assert response.json()["user"]["id"] == bruno_id

    assert _perfil(ana) == antes_ana
    perfil_bruno = _perfil(bruno)
    assert perfil_bruno["name"] == "Bruno Lima"
    assert perfil_bruno["bio"] == "Bio do Bruno"


def test_rotas_de_notificacao_e_perfil_pedem_token() -> None:
    corpo_notificacao = {
        "enabled": True,
        "reminder_time": "08:00",
        "timezone": "UTC",
        "push_token": "",
    }

    assert client.get("/notifications/settings").status_code == 401
    assert (
        client.put("/notifications/settings", json=corpo_notificacao).status_code
        == 401
    )
    assert (
        client.put(
            "/auth/me",
            json={"name": "Sem Token", "bio": "Sem Token"},
        ).status_code
        == 401
    )
