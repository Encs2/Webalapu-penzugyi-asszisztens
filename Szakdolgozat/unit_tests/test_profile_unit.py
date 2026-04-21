import pytest
from unittest.mock import MagicMock
from app.routes.users import update_user_profile
from app.schemas import UserUpdate
from app.models import User


def test_profile_update_success():

    db = MagicMock()

    
    current_user = User(
        username="testuser",
        email="test@example.com",
        full_name="Old Name",
        monthly_income=300000,
        savings_goal="old_goal"
    )

    update_data = UserUpdate(
        full_name="New Name",
        monthly_income=450000
    )

    result = update_user_profile(update_data, current_user, db)

    assert result.full_name == "New Name"
    assert result.monthly_income == 450000

    
    assert result.savings_goal == "old_goal"
    assert result.username == "testuser"


def test_profile_update_partial():

    db = MagicMock()

    current_user = User(
        username="partial",
        email="partial@example.com",
        full_name="Original",
        monthly_income=200000
    )

    update_data = UserUpdate(full_name="Updated Name")

    result = update_user_profile(update_data, current_user, db)

    assert result.full_name == "Updated Name"
    assert result.monthly_income == 200000 


def test_profile_update_invalid_field():
   

    db = MagicMock()

    current_user = User(
        username="invalid",
        email="invalid@example.com"
    )

    update_data = UserUpdate(extra_field="value") 

    result = update_user_profile(update_data, current_user, db)

    
    assert not hasattr(result, "extra_field")
