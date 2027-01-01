import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import DevotionalModel, NotificationDeliveryModel, UserModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app


client = TestClient(app)

EMAIL_ADMIN = "admin@example.com"
EMAIL_USUARIO = "ana.comum@example.com"

CORPO_NOVO_DEVOCIONAL = {
    "title": "Tentativa de usuário comum",
    "content": "Conteúdo que não deveria entrar.",
    "date": "2030-02-02",
}

ROTAS_ADMIN = [
    ("GET", "/devotional/admin", None),
    ("POST", "/devotional/admin", CORPO_NOVO_DEVOCIONAL),
    ("PUT", "/devotional/admin/{devotional_id}", {"title": "Título trocado"}),
    ("DELETE", "/devotional/admin/{devotional_id}", None),
    ("GET", "/notifications/admin/due", None),
    ("POST", "/notifications/admin/dispatch", None),
    ("GET", "/notifications/admin/deliveries", None),
    ("POST", "/notifications/admin/{user_id}/mark-sent", None),
]


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {EMAIL_ADMIN}
    Base.metadata.drop_all(bind=engine)
    init_db()


def _registrar(email: str) -> dict[str, str]:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "segredo123"},
    )
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _devocional_do_admin(headers: dict[str, str]) -> int:
    response = client.post(
        "/devotional/admin",
        headers=headers,
        json={
            "title": "Esperança para amanhã",
            "content": "Permaneça firme e confiante.",
            "date": "2030-01-01",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def _id_do_usuario(email: str) -> int:
    with SessionLocal() as session:
        return session.query(UserModel).filter_by(email=email).one().id


def _contagens() -> tuple[int, int]:
    # Conta devocionais e entregas de notificação de todos os usuários, para
    # pegar qualquer escrita, inclusive a que tentasse atingir outro usuário.
    with SessionLocal() as session:
        return (
            session.query(DevotionalModel).count(),
            session.query(NotificationDeliveryModel).count(),
        )


def _titulo_do_devocional(headers: dict[str, str], devotional_id: int) -> str:
    response = client.get(
        "/devotional/admin",
        headers=headers,
        params={"start_date": "2030-01-01", "end_date": "2030-01-01"},
    )
    assert response.status_code == 200
    por_id = {item["id"]: item for item in response.json()["devotionals"]}
    return por_id[devotional_id]["title"]


def _caminho(modelo: str, devotional_id: int, user_id: int) -> str:
    return modelo.format(devotional_id=devotional_id, user_id=user_id)


@pytest.mark.parametrize(("metodo", "modelo", "corpo"), ROTAS_ADMIN)
def test_usuario_comum_recebe_403_e_nao_grava_em_rota_admin(
    metodo: str, modelo: str, corpo: dict | None
) -> None:
    admin = _registrar(EMAIL_ADMIN)
    devotional_id = _devocional_do_admin(admin)
    ana = _registrar(EMAIL_USUARIO)
    user_id = _id_do_usuario(EMAIL_USUARIO)
    antes = _contagens()

    response = client.request(
        metodo,
        _caminho(modelo, devotional_id, user_id),
        headers=ana,
        json=corpo,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "admin access required"
    assert _contagens() == antes


def test_usuario_comum_nao_altera_nem_apaga_devocional_do_admin() -> None:
    admin = _registrar(EMAIL_ADMIN)
    devotional_id = _devocional_do_admin(admin)
    ana = _registrar(EMAIL_USUARIO)

    put = client.put(
        f"/devotional/admin/{devotional_id}",
        headers=ana,
        json={"title": "Título trocado pela Ana"},
    )
    delete = client.delete(f"/devotional/admin/{devotional_id}", headers=ana)

    assert put.status_code == 403
    assert delete.status_code == 403
    assert _titulo_do_devocional(admin, devotional_id) == "Esperança para amanhã"


@pytest.mark.parametrize(("metodo", "modelo", "corpo"), ROTAS_ADMIN)
def test_rota_admin_sem_token_responde_401_e_nao_grava(
    metodo: str, modelo: str, corpo: dict | None
) -> None:
    admin = _registrar(EMAIL_ADMIN)
    devotional_id = _devocional_do_admin(admin)
    _registrar(EMAIL_USUARIO)
    user_id = _id_do_usuario(EMAIL_USUARIO)
    antes = _contagens()

    response = client.request(
        metodo,
        _caminho(modelo, devotional_id, user_id),
        json=corpo,
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "authentication required"
    assert _contagens() == antes


def test_admin_com_token_continua_recebendo_200_nas_rotas_de_leitura() -> None:
    # Controle positivo: se o admin também tomasse 403, os casos acima
    # passariam por engano.
    admin = _registrar(EMAIL_ADMIN)
    _devocional_do_admin(admin)

    due = client.get("/notifications/admin/due", headers=admin)
    deliveries = client.get("/notifications/admin/deliveries", headers=admin)
    devotionals = client.get(
        "/devotional/admin",
        headers=admin,
        params={"start_date": "2030-01-01", "end_date": "2030-01-01"},
    )

    assert due.status_code == 200
    assert deliveries.status_code == 200
    assert devotionals.status_code == 200
