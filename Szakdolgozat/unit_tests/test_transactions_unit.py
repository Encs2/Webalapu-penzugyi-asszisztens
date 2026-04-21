import pytest
from unittest.mock import MagicMock
from app.routes.transactions import create_transaction
from app.schemas import TransactionCreate
from app.models import Transaction, User


def test_create_transaction_success():
    

    db = MagicMock()

    current_user = User(id=1, username="testuser", email="test@example.com")

    transaction_data = TransactionCreate(
    amount=15000,
    category="food",
    description="Teszt vásárlás",
    type="expense"  
)

    result = result = create_transaction(transaction_data, db, current_user)


    
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()

    
    assert result.amount == 15000
    assert result.category == "food"
    assert result.user_id == 1


def test_create_transaction_invalid_amount():
    

    db = MagicMock()
    current_user = User(id=1, username="testuser", email="test@example.com")

    with pytest.raises(Exception):
        TransactionCreate(
            amount=-5000,
            category="food",
            description="Hibás tranzakció"
        )


def test_create_transaction_user_id_set():
   
    db = MagicMock()
    current_user = User(id=99, username="owner", email="owner@example.com")

    transaction_data = TransactionCreate(
    amount=20000,
    category="shopping",
    description="Teszt",
    type="expense"   
)


    result = create_transaction(transaction_data, db, current_user)


    assert result.user_id == 99
