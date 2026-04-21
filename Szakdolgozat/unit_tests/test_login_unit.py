import pytest
from unittest.mock import MagicMock
from app.routes.users import login
from app.schemas import UserLogin
from app.models import User
from app.auth import hash_password


def test_login_success():
    

    
    db = MagicMock()

    
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("StrongPass123"),
        is_active=True
    )

    db.query().filter().first.return_value = user

    credentials = UserLogin(username="testuser", password="StrongPass123")

    result = login(credentials, db)

    assert "access_token" in result
    assert result["token_type"] == "bearer"


def test_login_wrong_password():
    

    db = MagicMock()

    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("CorrectPassword"),
        is_active=True
    )

    db.query().filter().first.return_value = user

    credentials = UserLogin(username="testuser", password="WrongPassword")

    with pytest.raises(Exception):
        login(credentials, db)


def test_login_user_not_found():
    

    db = MagicMock()
    db.query().filter().first.return_value = None  

    credentials = UserLogin(username="ghost", password="anything")

    with pytest.raises(Exception):
        login(credentials, db)


def test_login_inactive_user():

    db = MagicMock()

    user = User(
        username="inactive",
        email="inactive@example.com",
        hashed_password=hash_password("StrongPass123"),
        is_active=False
    )

    db.query().filter().first.return_value = user

    credentials = UserLogin(username="inactive", password="StrongPass123")

    with pytest.raises(Exception):
        login(credentials, db)
