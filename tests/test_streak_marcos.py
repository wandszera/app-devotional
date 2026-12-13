from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.init_db import init_db
from app.db.models import UserStreakModel
from app.db.session import Base, DATABASE_URL, SessionLocal, engine
from app.main import app
from app.services.streak_service import streak_service


client = TestClient(app)


def setup_function() -> None:
    assert "app_devocional_tests_" in DATABASE_URL
    settings.admin_emails = {"admin@example.com"}
    Base.metadata.drop_all(bind=engine)
    init_db()


def _register_user_id(email: str = "marcos@example.com") -> int:
    response = client.post(
        "/auth/register", json={"email": email, "password": "segredo123"}
    )
    assert response.status_code == 201
    return response.json()["user"]["id"]


def _latest_milestone(user_id: int, longest: int) -> int | None:
    with SessionLocal() as session:
        session.get(UserStreakModel, user_id).longest_streak = longest
        session.commit()
    with SessionLocal() as session:
        return streak_service.get_streak(session, user_id).latest_milestone


@pytest.mark.parametrize(
    ("longest", "expected"),
    [
        (0, None),
        (1, None),
        (2, None),
        (3, 3),
        (6, 3),
        (7, 7),
        (13, 7),
        (14, 14),
        (29, 14),
        (30, 30),
        (59, 30),
        (60, 60),
        (99, 60),
        (100, 100),
        (150, 100),
    ],
)
def test_latest_milestone_is_the_highest_mark_reached_by_longest_streak(
    longest: int, expected: int | None
) -> None:
    user_id = _register_user_id()
    assert _latest_milestone(user_id, longest) == expected


def test_milestone_is_kept_from_longest_streak_even_when_current_is_zero() -> None:
    user_id = _register_user_id()
    with SessionLocal() as session:
        streak = session.get(UserStreakModel, user_id)
        streak.current_streak = 0
        streak.longest_streak = 14
        streak.last_activity_date = date(2026, 12, 1)
        session.commit()

    with SessionLocal() as session:
        shown = streak_service.get_streak(
            session, user_id, today=date(2026, 12, 13)
        )
    assert shown.current_streak == 0
    assert shown.longest_streak == 14
    assert shown.latest_milestone == 14


def test_second_completion_on_the_same_day_does_not_raise_streak() -> None:
    user_id = _register_user_id()
    day = date(2026, 12, 1)
    next_day = day + timedelta(days=1)

    with SessionLocal() as session:
        first = streak_service.update_streak(session, user_id, day)
        assert first is not None
        assert first.current_streak == 1
        assert first.longest_streak == 1

        again = streak_service.update_streak(session, user_id, day)
        assert again.current_streak == 1
        assert again.longest_streak == 1

    with SessionLocal() as session:
        advanced = streak_service.update_streak(session, user_id, next_day)
        assert advanced.current_streak == 2

        repeated = streak_service.update_streak(session, user_id, next_day)
        assert repeated.current_streak == 2
        assert repeated.longest_streak == 2

        stored = session.get(UserStreakModel, user_id)
        assert stored.current_streak == 2
        assert stored.longest_streak == 2
        assert stored.last_activity_date == next_day


def test_missed_day_restarts_current_streak_and_keeps_longest() -> None:
    user_id = _register_user_id()
    start = date(2026, 12, 1)

    with SessionLocal() as session:
        for offset in (0, 1, 2):
            streak_service.update_streak(session, user_id, start + timedelta(days=offset))

    # Dia start+3 não tem conclusão: a sequência de 3 dias fica como recorde.
    with SessionLocal() as session:
        # Ainda dentro da tolerância de "ontem": continua aparecendo como 3.
        during_gap = streak_service.get_streak(
            session, user_id, today=start + timedelta(days=3)
        )
        assert during_gap.current_streak == 3

        # Depois de um dia perdido, a atual volta a zero na leitura.
        after_gap_read = streak_service.get_streak(
            session, user_id, today=start + timedelta(days=4)
        )
        assert after_gap_read.current_streak == 0
        assert after_gap_read.longest_streak == 3

    with SessionLocal() as session:
        restarted = streak_service.update_streak(session, user_id, start + timedelta(days=4))
        assert restarted is not None
        assert restarted.current_streak == 1
        assert restarted.longest_streak == 3
        assert restarted.latest_milestone == 3

        resumed = streak_service.update_streak(session, user_id, start + timedelta(days=5))
        assert resumed.current_streak == 2
        assert resumed.longest_streak == 3
