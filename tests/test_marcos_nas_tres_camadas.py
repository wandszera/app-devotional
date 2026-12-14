from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import UserStreakModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app
from app.services.devotional_service import devotional_service
from app.services.notification_service import notification_service
from app.services.streak_service import streak_service


client = TestClient(app)


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL, (
        "refusing to reset a database outside the isolated test directory"
    )
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


def _register(email: str = "marcos@example.com") -> tuple[dict[str, str], int]:
    response = client.post(
        "/auth/register", json={"email": email, "password": "segredo123"}
    )
    assert response.status_code == 201
    body = response.json()
    return {"Authorization": f"Bearer {body['access_token']}"}, body["user"]["id"]


def _set_streak(
    user_id: int, *, current: int, longest: int, last_activity: date | None
) -> None:
    session = SessionLocal()
    try:
        streak = session.get(UserStreakModel, user_id)
        assert streak is not None
        streak.current_streak = current
        streak.longest_streak = longest
        streak.last_activity_date = last_activity
        session.add(streak)
        session.commit()
    finally:
        session.close()


def test_lista_de_marcos_e_a_mesma_em_streak_devocional_e_notificacao() -> None:
    assert streak_service.milestone_days == devotional_service.milestone_days
    assert devotional_service.milestone_days == notification_service.milestone_days


def test_card_hoje_e_streak_concordam_que_o_marco_3_foi_alcancado() -> None:
    headers, user_id = _register()
    _set_streak(
        user_id,
        current=2,
        longest=2,
        last_activity=datetime.now(UTC).date() - timedelta(days=1),
    )

    complete = client.post("/devotional/complete", headers=headers)
    assert complete.status_code == 200
    assert complete.json()["feedback"]["milestone_hit"] == 3

    today = client.get("/devotional/today", headers=headers)
    assert today.status_code == 200
    guidance = today.json()["guidance"]
    assert guidance["current_streak"] == 3
    assert guidance["next_milestone"] == 7

    streak = client.get("/streak", headers=headers)
    assert streak.status_code == 200
    assert streak.json()["latest_milestone"] == 3


def test_aviso_de_vespera_avisa_que_falta_so_hoje_para_o_marco_7() -> None:
    streak = SimpleNamespace(
        current_streak=6,
        last_activity_date=date(2026, 12, 13),
    )

    tone, message, next_milestone = notification_service._build_message(
        local_date=date(2026, 12, 14),
        devotional_title="Devocional de hoje",
        streak=streak,
    )

    assert tone == "milestone"
    assert next_milestone == 7
    assert "Falta so hoje" in message
    assert "7 dias" in message
