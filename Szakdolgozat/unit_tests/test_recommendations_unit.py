import pytest
from unittest.mock import MagicMock
from app.routes.recommendations import get_recommendations
from app.models import User, SavingsGoalEnum


@pytest.fixture
def mock_db():
    return MagicMock()


def test_recommend_travel(mock_db):
    user = User(id=1, savings_goal=SavingsGoalEnum.TRAVEL)

    recs = get_recommendations(user, mock_db)


    assert len(recs) == 4
    assert all("travel" in p["name"].lower() for p in recs)


def test_recommend_property(mock_db):
    user = User(id=1, savings_goal=SavingsGoalEnum.PROPERTY)

    recs = get_recommendations(user, mock_db)


    assert len(recs) == 3
    assert all("home" in p["name"].lower() for p in recs)


def test_recommend_emergency(mock_db):
    user = User(id=1, savings_goal=SavingsGoalEnum.EMERGENCY_FUND)

    recs = get_recommendations(user, mock_db)


    assert len(recs) == 3
    assert all("emergency" in p["name"].lower() for p in recs)


def test_recommend_general(mock_db):
    user = User(id=1, savings_goal=SavingsGoalEnum.GENERAL)

    recs = get_recommendations(user, mock_db)


    assert len(recs) == 3
    assert all("general" in p["name"].lower() for p in recs)


def test_recommend_unknown_fallback_balanced(mock_db):
    user = User(id=1, savings_goal=None)

    recs = get_recommendations(user, mock_db)


    assert len(recs) == 2
    assert all("balanced" in p["name"].lower() for p in recs)
