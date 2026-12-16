from datetime import UTC, date, datetime

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import NotificationSettingsModel, UserProgressModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app
from app.services import user_day_service


client = TestClient(app)

# Caracterização (F08): estes testes descrevem o comportamento ATUAL do servidor
# para uma conta que ficou com o fuso padrão "UTC" (o app não preenche o fuso
# sozinho). Para quem está em Brasília, o dia do servidor vira às 21h, enquanto
# o app vira à meia-noite. Quando a escolha (o) do docs/rotina/PROGRESSO.md
# (F09) for feita, estes testes são invertidos.


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


class _Relogio:
    """Relógio controlável no lugar de `datetime` em user_day_service.

    Mesmo recurso usado em tests/test_fuso_virada_do_dia.py: as rotas
    /devotional/today e /devotional/complete leem o dia por `datetime.now`.
    """

    instante = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)

    @classmethod
    def now(cls, tz=None):
        return cls.instante if tz is None else cls.instante.astimezone(tz)


@pytest.fixture
def relogio(monkeypatch) -> type[_Relogio]:
    _Relogio.instante = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
    monkeypatch.setattr(user_day_service, "datetime", _Relogio)
    return _Relogio


def _conta_com_fuso_padrao(email: str) -> tuple[dict[str, str], int]:
    response = client.post(
        "/auth/register", json={"email": email, "password": "segredo123"}
    )
    assert response.status_code == 201
    body = response.json()
    user_id = body["user"]["id"]

    with SessionLocal() as session:
        ajustes = session.get(NotificationSettingsModel, user_id)
        assert ajustes is not None
        assert ajustes.timezone == "UTC"

    return {"Authorization": f"Bearer {body['access_token']}"}, user_id


@pytest.mark.parametrize(
    ("instante_utc", "dia_servidor_esperado"),
    [
        # 20h59 do dia 15 em Brasília: o servidor ainda conta o dia 15.
        (datetime(2026, 12, 15, 23, 59, tzinfo=UTC), "2026-12-15"),
        # 21h00 do dia 15 em Brasília (00h00 UTC do dia 16): o servidor já conta o dia 16.
        (datetime(2026, 12, 16, 0, 0, tzinfo=UTC), "2026-12-16"),
    ],
)
def test_conta_com_fuso_padrao_muda_o_devocional_as_21h_de_brasilia(
    relogio, instante_utc: datetime, dia_servidor_esperado: str
) -> None:
    headers, _ = _conta_com_fuso_padrao("virada-21h@example.com")
    relogio.instante = instante_utc

    response = client.get("/devotional/today", headers=headers)

    assert response.status_code == 200
    assert response.json()["devotional"]["date"] == dia_servidor_esperado


def test_conta_com_fuso_padrao_as_21h30_de_brasilia_conta_o_dia_seguinte(
    relogio,
) -> None:
    headers, user_id = _conta_com_fuso_padrao("dia-seguinte@example.com")

    # 21h30 do dia 15 em Brasília = 00h30 do dia 16 em UTC.
    relogio.instante = datetime(2026, 12, 16, 0, 30, tzinfo=UTC)

    # O devocional de hoje, para quem está em Brasília, é o do dia 15; o servidor
    # devolve o do dia 16.
    hoje = client.get("/devotional/today", headers=headers)
    assert hoje.status_code == 200
    assert hoje.json()["devotional"]["date"] == "2026-12-16"
    assert hoje.json()["completed"] is False

    # Concluir agora grava o dia 16 e não o dia 15.
    concluido = client.post("/devotional/complete", headers=headers)
    assert concluido.status_code == 200
    body = concluido.json()
    assert body["streak"]["last_activity_date"] == "2026-12-16"
    assert body["streak"]["current_streak"] == 1

    with SessionLocal() as session:
        dias_concluidos = [
            row.date
            for row in session.query(UserProgressModel)
            .filter(UserProgressModel.user_id == user_id)
            .all()
        ]
    assert dias_concluidos == [date(2026, 12, 16)]
