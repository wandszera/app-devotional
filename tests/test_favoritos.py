from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import DevotionalModel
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


def _ids_dos_devocionais() -> list[int]:
    with SessionLocal() as session:
        devocionais = session.query(DevotionalModel).order_by(DevotionalModel.id).all()
    assert len(devocionais) >= 2, "o banco de teste deveria vir com o catálogo inicial"
    return [devocional.id for devocional in devocionais]


def _ids_nos_favoritos(headers: dict[str, str]) -> list[int]:
    response = client.get("/devotional/favorites", headers=headers)
    assert response.status_code == 200
    return [devocional["id"] for devocional in response.json()["devotionals"]]


def test_favoritar_e_desfavoritar_alterna_o_estado() -> None:
    headers = _registrar("favorito@example.com")
    devocional_id = _ids_dos_devocionais()[0]

    primeira = client.post(f"/devotional/{devocional_id}/favorite", headers=headers)
    assert primeira.status_code == 200
    assert primeira.json() == {"devotional_id": devocional_id, "is_favorited": True}
    assert _ids_nos_favoritos(headers) == [devocional_id]

    segunda = client.post(f"/devotional/{devocional_id}/favorite", headers=headers)
    assert segunda.status_code == 200
    assert segunda.json() == {"devotional_id": devocional_id, "is_favorited": False}
    assert _ids_nos_favoritos(headers) == []


def test_lista_de_favoritos_traz_somente_os_favoritos_do_usuario() -> None:
    ana = _registrar("ana@example.com")
    bruno = _registrar("bruno@example.com")
    primeiro, segundo = _ids_dos_devocionais()[:2]

    client.post(f"/devotional/{primeiro}/favorite", headers=ana)
    client.post(f"/devotional/{segundo}/favorite", headers=bruno)

    assert _ids_nos_favoritos(ana) == [primeiro]
    assert _ids_nos_favoritos(bruno) == [segundo]


def test_outro_usuario_nao_ve_nem_altera_o_favorito_de_quem_favoritou() -> None:
    ana = _registrar("ana@example.com")
    bruno = _registrar("bruno@example.com")
    devocional_id = _ids_dos_devocionais()[0]

    client.post(f"/devotional/{devocional_id}/favorite", headers=ana)

    # Bruno não enxerga o favorito de Ana.
    assert _ids_nos_favoritos(bruno) == []

    # Quando Bruno favorita o mesmo devocional, cria o favorito dele e não mexe no de Ana.
    resposta_bruno = client.post(f"/devotional/{devocional_id}/favorite", headers=bruno)
    assert resposta_bruno.json() == {"devotional_id": devocional_id, "is_favorited": True}
    assert _ids_nos_favoritos(ana) == [devocional_id]
    assert _ids_nos_favoritos(bruno) == [devocional_id]

    # Quando Bruno desfavorita, remove só o favorito dele.
    resposta_bruno = client.post(f"/devotional/{devocional_id}/favorite", headers=bruno)
    assert resposta_bruno.json() == {"devotional_id": devocional_id, "is_favorited": False}
    assert _ids_nos_favoritos(ana) == [devocional_id]
    assert _ids_nos_favoritos(bruno) == []


def test_favoritar_devocional_inexistente_retorna_404_e_nao_grava_nada() -> None:
    headers = _registrar("favorito@example.com")

    response = client.post("/devotional/999999/favorite", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "devotional not found"
    assert _ids_nos_favoritos(headers) == []


def test_rotas_de_favoritos_exigem_token() -> None:
    devocional_id = _ids_dos_devocionais()[0]

    assert client.post(f"/devotional/{devocional_id}/favorite").status_code == 401
    assert client.get("/devotional/favorites").status_code == 401
