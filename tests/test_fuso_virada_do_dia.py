from datetime import UTC, date, datetime

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import DevotionalModel, NotificationSettingsModel, UserProgressModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app
from app.services import user_day_service
from app.services.user_day_service import get_user_local_date


client = TestClient(app)

FUSO_SAO_PAULO = "America/Sao_Paulo"  # UTC-3, sem horário de verão


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


class _Relogio:
    """Relógio controlável usado no lugar de `datetime` em user_day_service.

    As rotas /streak e /devotional/complete não recebem `now_utc`; leem o dia
    local por `get_user_local_date`, que usa `datetime.now`. Trocar só esse
    módulo deixa o teste dono do instante sem mexer no resto do app.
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


def _usuario_em_fuso(email: str, fuso: str) -> tuple[dict[str, str], int]:
    response = client.post(
        "/auth/register", json={"email": email, "password": "segredo123"}
    )
    assert response.status_code == 201
    body = response.json()
    user_id = body["user"]["id"]

    session = SessionLocal()
    try:
        ajustes = session.get(NotificationSettingsModel, user_id)
        assert ajustes is not None
        ajustes.timezone = fuso
        session.commit()
    finally:
        session.close()

    return {"Authorization": f"Bearer {body['access_token']}"}, user_id


@pytest.mark.parametrize(
    ("instante_utc", "dia_local_esperado"),
    [
        # 23:59 do dia 15 em São Paulo: ainda é o dia 15, mesmo com o UTC já no 16.
        (datetime(2026, 12, 16, 2, 59, 59, tzinfo=UTC), date(2026, 12, 15)),
        # 00:00 do dia 16 em São Paulo: o dia local virou.
        (datetime(2026, 12, 16, 3, 0, 0, tzinfo=UTC), date(2026, 12, 16)),
    ],
)
def test_dia_local_vira_a_meia_noite_do_fuso_e_nao_a_da_utc(
    instante_utc: datetime, dia_local_esperado: date
) -> None:
    _, user_id = _usuario_em_fuso("virada@example.com", FUSO_SAO_PAULO)

    # Nos dois casos o dia UTC já é 16: uma implementação que usasse UTC
    # daria 16 também no primeiro e o teste acusaria.
    assert instante_utc.date() == date(2026, 12, 16)

    with SessionLocal() as session:
        assert (
            get_user_local_date(session, user_id, now_utc=instante_utc)
            == dia_local_esperado
        )


def test_conclusao_perto_da_meia_noite_local_conta_o_dia_local(relogio) -> None:
    headers, user_id = _usuario_em_fuso("meia-noite@example.com", FUSO_SAO_PAULO)
    relogio.instante = datetime(2026, 12, 16, 2, 30, tzinfo=UTC)  # 23:30 do dia 15

    response = client.post("/devotional/complete", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["streak"]["last_activity_date"] == "2026-12-15"
    assert body["streak"]["current_streak"] == 1

    with SessionLocal() as session:
        dias_concluidos = [
            row.date
            for row in session.query(UserProgressModel)
            .filter(UserProgressModel.user_id == user_id)
            .all()
        ]
        devocional = session.get(DevotionalModel, body["devotional_id"])
    assert dias_concluidos == [date(2026, 12, 15)]
    assert devocional is not None
    assert devocional.date == date(2026, 12, 15)

    hoje = client.get("/devotional/today", headers=headers)
    assert hoje.status_code == 200
    assert hoje.json()["devotional"]["date"] == "2026-12-15"
    assert hoje.json()["completed"] is True


def test_sequencia_sobe_so_quando_o_dia_local_seguinte_e_concluido(relogio) -> None:
    headers, _ = _usuario_em_fuso("sequencia@example.com", FUSO_SAO_PAULO)

    # 23:59 do dia 15 em São Paulo.
    relogio.instante = datetime(2026, 12, 16, 2, 59, tzinfo=UTC)
    primeira = client.post("/devotional/complete", headers=headers)
    assert primeira.status_code == 200
    assert primeira.json()["streak"]["current_streak"] == 1
    assert primeira.json()["streak"]["last_activity_date"] == "2026-12-15"

    # 00:00 do dia 16 em São Paulo: o dia local virou, mas ainda não há conclusão.
    relogio.instante = datetime(2026, 12, 16, 3, 0, tzinfo=UTC)
    antes = client.get("/streak", headers=headers)
    assert antes.status_code == 200
    assert antes.json()["current_streak"] == 1
    assert antes.json()["last_activity_date"] == "2026-12-15"

    hoje = client.get("/devotional/today", headers=headers)
    assert hoje.json()["devotional"]["date"] == "2026-12-16"
    assert hoje.json()["completed"] is False
    assert hoje.json()["guidance"]["current_streak"] == 1

    # Concluir no dia local seguinte: como ontem é o dia 15 local, a sequência sobe.
    segunda = client.post("/devotional/complete", headers=headers)
    assert segunda.status_code == 200
    assert segunda.json()["streak"]["current_streak"] == 2
    assert segunda.json()["streak"]["last_activity_date"] == "2026-12-16"

    depois = client.get("/streak", headers=headers)
    assert depois.json()["current_streak"] == 2
    assert depois.json()["longest_streak"] == 2


def test_sequencia_so_zera_depois_de_dois_dias_locais_sem_concluir(relogio) -> None:
    headers, _ = _usuario_em_fuso("pausa@example.com", FUSO_SAO_PAULO)

    relogio.instante = datetime(2026, 12, 16, 2, 59, tzinfo=UTC)  # dia 15 local
    assert client.post("/devotional/complete", headers=headers).status_code == 200

    # 23:30 do dia 16 em São Paulo: ontem (dia 15) ainda conta.
    relogio.instante = datetime(2026, 12, 17, 2, 30, tzinfo=UTC)
    ainda_conta = client.get("/streak", headers=headers)
    assert ainda_conta.json()["current_streak"] == 1

    # 00:00 do dia 17 em São Paulo: o dia 16 passou sem conclusão.
    relogio.instante = datetime(2026, 12, 17, 3, 0, tzinfo=UTC)
    quebrada = client.get("/streak", headers=headers)
    assert quebrada.json()["current_streak"] == 0
    assert quebrada.json()["longest_streak"] == 1
