import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import UserProgressModel, UserStreakModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app


client = TestClient(app)

ROTAS_PROTEGIDAS = [
    ("GET", "/devotional/today"),
    ("POST", "/devotional/complete"),
    ("GET", "/progress"),
    ("GET", "/streak"),
]


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


def _registrar(email: str) -> dict[str, str]:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _contagem_de_gravacoes() -> tuple[int, int]:
    # Conta as linhas de progresso e de sequência de todos os usuários, para
    # pegar qualquer escrita, inclusive a de um usuário diferente.
    with SessionLocal() as session:
        return (
            session.query(UserProgressModel).count(),
            session.query(UserStreakModel).count(),
        )


def _progresso(headers: dict[str, str]) -> list[str]:
    response = client.get("/progress", headers=headers)
    assert response.status_code == 200
    return [item["date"] for item in response.json()["completed_days"]]


def _sequencia(headers: dict[str, str]) -> int:
    response = client.get("/streak", headers=headers)
    assert response.status_code == 200
    return response.json()["current_streak"]


@pytest.mark.parametrize(("metodo", "caminho"), ROTAS_PROTEGIDAS)
def test_rota_de_progresso_sem_token_responde_401_e_nao_grava(
    metodo: str, caminho: str
) -> None:
    _registrar("ana.sem.token@example.com")
    antes = _contagem_de_gravacoes()

    response = client.request(metodo, caminho)

    assert response.status_code == 401
    assert response.json()["detail"] == "authentication required"
    assert _contagem_de_gravacoes() == antes


def test_401_nas_rotas_nao_muda_o_progresso_de_quem_tem_token() -> None:
    ana = _registrar("ana.depois.401@example.com")
    assert _progresso(ana) == []
    assert _sequencia(ana) == 0

    for metodo, caminho in ROTAS_PROTEGIDAS:
        assert client.request(metodo, caminho).status_code == 401

    # Ana, com token válido, continua sem dias concluídos e com sequência zero.
    assert _progresso(ana) == []
    assert _sequencia(ana) == 0


def test_token_invalido_em_complete_responde_401_e_nao_cria_progresso() -> None:
    ana = _registrar("ana.token.invalido@example.com")
    antes = _contagem_de_gravacoes()

    response = client.post(
        "/devotional/complete",
        headers={"Authorization": "Bearer token.invalido.aqui"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid or expired token"
    assert _contagem_de_gravacoes() == antes
    assert _progresso(ana) == []
    assert _sequencia(ana) == 0
