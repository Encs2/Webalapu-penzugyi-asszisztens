import pytest
from unittest.mock import MagicMock
from app.routes.users import register_user
from app.schemas import UserCreate
from app.models import User
from app.auth import verify_password


def test_register_success():
    db = MagicMock()
    db.query().filter().first.return_value = None 

    user_data = UserCreate(
        username="testuser",
        email="test@example.com",
        password="StrongPass123",
        full_name="Test User",
        birth_date=None,
        gender="female",
        monthly_income=500000,
        savings_goal="travel"
    )

    result = register_user(user_data, db)

    assert result.username == "testuser"
    assert result.email == "test@example.com"
    assert result.full_name == "Test User"
    assert result.monthly_income == 500000

   
    assert result.hashed_password != "StrongPass123"
    assert verify_password("StrongPass123", result.hashed_password)


def test_register_existing_user():
    """Duplikált felhasználó unit tesztje"""

    db = MagicMock()
    db.query().filter().first.return_value = User()  

    user_data = UserCreate(
        username="testuser",
        email="test@example.com",
        password="StrongPass123"
    )

    with pytest.raises(Exception):
        register_user(user_data, db)


def test_register_password_trimming():
    """72 karakternél hosszabb jelszó levágása"""

    db = MagicMock()
    db.query().filter().first.return_value = None

    long_password = "a" * 200  
    user_data = UserCreate(
        username="trimtest",
        email="trim@example.com",
        password=long_password
    )

    result = register_user(user_data, db)

    assert len(result.hashed_password) < 200
    assert verify_password("a" * 72, result.hashed_password)


def test_register_optional_fields():
    """Opcionális mezők helyes kezelése"""

    db = MagicMock()
    db.query().filter().first.return_value = None

    user_data = UserCreate(
        username="optuser",
        email="opt@example.com",
        password="StrongPass123",
        full_name=None,
        birth_date=None,
        gender=None,
        monthly_income=None,
        savings_goal=None
    )

    result = register_user(user_data, db)

    assert result.full_name is None
    assert result.birth_date is None
    assert result.gender is None
    assert result.monthly_income == 0
    assert result.savings_goal is None
