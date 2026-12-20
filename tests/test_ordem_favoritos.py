from datetime import datetime

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import DevotionalModel, UserFavoriteModel, UserModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app


client = TestClient(app)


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


def _ids_dos_devocionais(quantidade: int) -> list[int]:
    with SessionLocal() as session:
        devocionais = session.query(DevotionalModel).order_by(DevotionalModel.id).all()
    assert len(devocionais) >= quantidade, "o banco de teste deveria vir com o catálogo inicial"
    return [devocional.id for devocional in devocionais[:quantidade]]


def _ids_nos_favoritos(headers: dict[str, str]) -> list[int]:
    response = client.get("/devotional/favorites", headers=headers)
    assert response.status_code == 200
    return [devocional["id"] for devocional in response.json()["devotionals"]]


def _datar_favorito(email: str, devocional_id: int, momento: datetime) -> None:
    # Fixa o momento em que o favorito foi criado, para a ordem não depender do relógio.
    with SessionLocal() as session:
        usuario = session.query(UserModel).filter(UserModel.email == email).one()
        favorito = (
            session.query(UserFavoriteModel)
            .filter(
                UserFavoriteModel.user_id == usuario.id,
                UserFavoriteModel.devotional_id == devocional_id,
            )
            .one()
        )
        favorito.created_at = momento
        session.commit()


def test_lista_de_favoritos_sai_do_mais_recente_para_o_mais_antigo() -> None:
    email = "ordem@example.com"
    headers = _registrar(email)
    primeiro, segundo, terceiro = _ids_dos_devocionais(3)

    # Favoritados nesta ordem: primeiro, segundo, terceiro.
    # Os momentos são embaralhados de propósito: a ordem da lista tem de seguir created_at, não o id.
    for devocional_id in (primeiro, segundo, terceiro):
        client.post(f"/devotional/{devocional_id}/favorite", headers=headers)
    _datar_favorito(email, primeiro, datetime(2026, 1, 1, 10, 0))
    _datar_favorito(email, segundo, datetime(2026, 2, 1, 10, 0))
    _datar_favorito(email, terceiro, datetime(2026, 3, 1, 10, 0))

    assert _ids_nos_favoritos(headers) == [terceiro, segundo, primeiro]


def test_ordem_dos_favoritos_nao_mistura_favoritos_de_outro_usuario() -> None:
    ana = "ana.ordem@example.com"
    bruno = "bruno.ordem@example.com"
    headers_ana = _registrar(ana)
    headers_bruno = _registrar(bruno)
    primeiro, segundo, terceiro = _ids_dos_devocionais(3)

    # Ana: primeiro (janeiro) e segundo (março).
    client.post(f"/devotional/{primeiro}/favorite", headers=headers_ana)
    client.post(f"/devotional/{segundo}/favorite", headers=headers_ana)
    _datar_favorito(ana, primeiro, datetime(2026, 1, 1, 10, 0))
    _datar_favorito(ana, segundo, datetime(2026, 3, 1, 10, 0))

    # Bruno: terceiro (abril, o favorito mais recente do app) e segundo (fevereiro).
    client.post(f"/devotional/{terceiro}/favorite", headers=headers_bruno)
    client.post(f"/devotional/{segundo}/favorite", headers=headers_bruno)
    _datar_favorito(bruno, terceiro, datetime(2026, 4, 1, 10, 0))
    _datar_favorito(bruno, segundo, datetime(2026, 2, 1, 10, 0))

    # O favorito mais recente de Bruno não entra na lista de Ana, e vice-versa.
    assert _ids_nos_favoritos(headers_ana) == [segundo, primeiro]
    assert _ids_nos_favoritos(headers_bruno) == [terceiro, segundo]
