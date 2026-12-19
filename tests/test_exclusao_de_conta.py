from datetime import date, datetime

from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.firebase import GoogleIdentity
from app.db.init_db import init_db
from app.db.models import (
    DevotionalModel,
    NotificationDeliveryModel,
    NotificationSettingsModel,
    UserFavoriteModel,
    UserModel,
    UserProgressModel,
)
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app


client = TestClient(app)

DATA_DO_PROGRESSO = date(2026, 1, 10)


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
    corpo = response.json()
    return {"Authorization": f"Bearer {corpo['access_token']}"}, corpo["user"]["id"]


def _ids_dos_devocionais() -> list[int]:
    with SessionLocal() as session:
        devocionais = session.query(DevotionalModel).order_by(DevotionalModel.id).all()
    assert len(devocionais) >= 2, "o banco de teste deveria vir com o catálogo inicial"
    return [devocional.id for devocional in devocionais]


def _gravar_dados_do_usuario(user_id: int, devotional_id: int) -> None:
    """Cria progresso, favorito e entrega de notificação para o usuário."""
    with SessionLocal() as session:
        assert session.get(NotificationSettingsModel, user_id) is not None, (
            "o cadastro deveria criar as configurações de notificação"
        )
        session.add(
            UserProgressModel(user_id=user_id, date=DATA_DO_PROGRESSO, completed=True)
        )
        session.add(UserFavoriteModel(user_id=user_id, devotional_id=devotional_id))
        session.add(
            NotificationDeliveryModel(
                user_id=user_id,
                scheduled_for=datetime(2026, 1, 10, 11, 0),
                status="sent",
                title="Semente",
                message="Seu devocional do dia está pronto.",
            )
        )
        session.commit()


def _contar(model, user_id: int) -> int:
    with SessionLocal() as session:
        return session.query(model).filter(model.user_id == user_id).count()


def _excluir_com_senha(headers: dict[str, str], password: str = "segredo123"):
    return client.request(
        "DELETE", "/auth/me", headers=headers, json={"password": password}
    )


def test_exclusao_remove_progresso_favoritos_e_entregas_do_usuario() -> None:
    headers, user_id = _registrar("sai@example.com")
    devocional_id = _ids_dos_devocionais()[0]
    _gravar_dados_do_usuario(user_id, devocional_id)
    assert _contar(UserProgressModel, user_id) == 1
    assert _contar(UserFavoriteModel, user_id) == 1
    assert _contar(NotificationDeliveryModel, user_id) == 1

    assert _excluir_com_senha(headers).status_code == 204

    assert _contar(UserProgressModel, user_id) == 0
    assert _contar(UserFavoriteModel, user_id) == 0
    assert _contar(NotificationDeliveryModel, user_id) == 0
    with SessionLocal() as session:
        assert session.get(UserModel, user_id) is None


def test_exclusao_remove_configuracoes_de_notificacao() -> None:
    headers, user_id = _registrar("sem-lembretes@example.com")

    assert _excluir_com_senha(headers).status_code == 204

    with SessionLocal() as session:
        assert session.get(NotificationSettingsModel, user_id) is None


def test_exclusao_mantem_o_catalogo_de_devocionais() -> None:
    headers, user_id = _registrar("catalogo@example.com")
    ids_antes = _ids_dos_devocionais()
    devocional_id = ids_antes[0]
    _gravar_dados_do_usuario(user_id, devocional_id)

    assert _excluir_com_senha(headers).status_code == 204

    assert _ids_dos_devocionais() == ids_antes


def test_outro_usuario_mantem_progresso_favoritos_e_entregas() -> None:
    ana_headers, ana_id = _registrar("ana-sai@example.com")
    bruno_headers, bruno_id = _registrar("bruno-fica@example.com")
    primeiro, segundo = _ids_dos_devocionais()[:2]
    _gravar_dados_do_usuario(ana_id, primeiro)
    _gravar_dados_do_usuario(bruno_id, segundo)

    assert _excluir_com_senha(ana_headers).status_code == 204

    assert _contar(UserProgressModel, bruno_id) == 1
    assert _contar(UserFavoriteModel, bruno_id) == 1
    assert _contar(NotificationDeliveryModel, bruno_id) == 1
    with SessionLocal() as session:
        assert session.get(NotificationSettingsModel, bruno_id) is not None

    favoritos = client.get("/devotional/favorites", headers=bruno_headers)
    assert favoritos.status_code == 200
    assert [d["id"] for d in favoritos.json()["devotionals"]] == [segundo]


def test_exclusao_de_conta_google_remove_os_mesmos_dados(monkeypatch) -> None:
    identidade = GoogleIdentity(uid="uid-exclusao-dados", email="gexcl@example.com", name="G")
    monkeypatch.setattr(
        "app.services.user_service.verify_google_id_token", lambda _t: identidade
    )
    corpo = client.post("/auth/google", json={"id_token": "a" * 32}).json()
    headers = {"Authorization": f"Bearer {corpo['access_token']}"}
    user_id = corpo["user"]["id"]
    devocional_id = _ids_dos_devocionais()[0]
    _gravar_dados_do_usuario(user_id, devocional_id)

    resposta = client.request(
        "DELETE", "/auth/me", headers=headers, json={"id_token": "b" * 32}
    )
    assert resposta.status_code == 204

    assert _contar(UserProgressModel, user_id) == 0
    assert _contar(UserFavoriteModel, user_id) == 0
    assert _contar(NotificationDeliveryModel, user_id) == 0
    with SessionLocal() as session:
        assert session.get(NotificationSettingsModel, user_id) is None
        assert session.get(UserModel, user_id) is None
