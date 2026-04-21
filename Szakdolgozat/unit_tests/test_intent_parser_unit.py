import pytest
from app.services.intent_parser import parse_intent


def test_intent_add_expense_simple():
    msg = "I spent 2000 on food"
    intent = parse_intent(msg)

    assert intent["intent"] == "add_expense"
    assert intent["amount"] == 2000
    assert intent["category"] == "food"


def test_intent_add_expense_huf():
    msg = "I spent 3500 HUF on groceries"
    intent = parse_intent(msg)

    assert intent["intent"] == "add_expense"
    assert intent["amount"] == 3500
    assert intent["category"] == "other"   


def test_intent_update_income():
    msg = "update my income to 300000"
    intent = parse_intent(msg)

    assert intent["intent"] == "update_income"
    assert intent["amount"] == 300000


def test_intent_update_income_huf():
    msg = "set my monthly income to 450000 HUF"
    intent = parse_intent(msg)

    assert intent["intent"] == "update_income"
    assert intent["amount"] == 450000


def test_intent_get_recommendation():
    msg = "Can you recommend something?"
    intent = parse_intent(msg)

    assert intent["intent"] == "get_recommendation"


def test_intent_get_balance():
    msg = "What is my balance"
    intent = parse_intent(msg)

    assert intent["intent"] == "get_balance"


def test_intent_get_monthly_summary():
    msg = "Show me my monthly summary"
    intent = parse_intent(msg)

    assert intent["intent"] == "get_monthly_summary"


def test_intent_unknown():
    msg = "Hello, how are you?"
    intent = parse_intent(msg)

    assert intent["intent"] == "general"
