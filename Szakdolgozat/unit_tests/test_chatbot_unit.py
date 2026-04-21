import pytest
from unittest.mock import MagicMock, patch
from app.routes.chatbot import chatbot_message, ChatRequest
from app.models import User


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.query().filter().order_by().limit().all.return_value = []
    return db


@pytest.fixture
def mock_user():
    return User(id=1, username="test", email="test@example.com")


@pytest.fixture
def mock_request():
    req = MagicMock()
    req.headers = {"authorization": "Bearer testtoken"}
    return req



@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_update_income(mock_intent, mock_put, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "update_income", "amount": 500000}
    mock_put.return_value.status_code = 200

    req = ChatRequest(message="update my income")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert "updated your monthly income" in response.reply



@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.requests.post")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_add_expense(mock_intent, mock_post, mock_put, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "add_expense", "category": "food", "amount": 1200}
    mock_put.return_value.status_code = 200
    mock_post.return_value.status_code = 201

    req = ChatRequest(message="I spent 1200 on food")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert "recorded your expense" in response.reply



@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.requests.get")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_get_balance(mock_intent, mock_get, mock_put, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "get_balance"}
    mock_put.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"balance": 12345}
    mock_get.return_value.status_code = 200

    req = ChatRequest(message="balance")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert "12345" in response.reply



@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.requests.get")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_monthly_summary(mock_intent, mock_get, mock_put, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "get_monthly_summary"}
    mock_put.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"summary": {"food": 5000}}
    mock_get.return_value.status_code = 200

    req = ChatRequest(message="monthly summary")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert "food" in response.reply



@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.requests.get")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_recommendation(mock_intent, mock_get, mock_put, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "get_recommendation"}
    mock_put.return_value.status_code = 200

    mock_get.side_effect = [
        MagicMock(json=lambda: {"savings_goal": "travel"}, status_code=200),
        MagicMock(json=lambda: [{"name": "TravelSaver", "monthly": 5000, "description": "desc"}], status_code=200)
    ]

    req = ChatRequest(message="recommend")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert "TravelSaver" in response.reply


@patch("app.routes.chatbot.requests.get")
@patch("app.routes.chatbot.requests.put")
@patch("app.routes.chatbot.call_local_llm")
@patch("app.routes.chatbot.clean_response")
@patch("app.routes.chatbot.parse_intent")
def test_chatbot_fallback(mock_intent, mock_clean, mock_llm, mock_put, mock_get, mock_db, mock_user, mock_request):
    mock_intent.return_value = {"intent": "unknown"}

    mock_put.return_value.status_code = 200

    mock_get.return_value.json.return_value = []
    mock_get.return_value.status_code = 200

    mock_llm.return_value = "raw"
    mock_clean.return_value = "cleaned"

    req = ChatRequest(message="hello")
    response = chatbot_message(req, mock_request, mock_db, mock_user)

    assert response.reply == "cleaned"
