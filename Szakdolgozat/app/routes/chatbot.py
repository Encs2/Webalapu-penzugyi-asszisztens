from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from datetime import date, time
import requests
import re

from app.database import get_db
from app.auth import get_current_user
from app.models import ConversationHistory, User, Transaction
from app.services.local_llm import call_local_llm
from app.services.intent_parser import parse_intent
from app.services.response_cleaner import clean_response
from app.services.monthly_income_service import apply_monthly_income

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str


@router.post("/message", response_model=ChatResponse)
def chatbot_message(
    req: ChatRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(" Incoming message:", req.message)

    auth_header = request.headers.get("authorization")
    intent = parse_intent(req.message)
    apply_monthly_income(db, current_user)
    print(" Detected intent:", intent)

    
    msg = req.message.lower()


    
    goal_map = {
        "travel": "travel",
        "trip": "travel",
        "vacation": "travel",

        "property": "property",
        "house": "property",
        "home": "property",
        "real estate": "property",

        "emergency": "emergency",
        "safety": "emergency",
        "unexpected": "emergency",

        "balanced": "balanced",
        "general": "balanced",
        "normal": "balanced",

        "food": "food",
        "groceries": "food",
        "eating": "food",

        "entertainment": "entertainment",
        "movies": "entertainment",
        "gaming": "entertainment",
        "fun": "entertainment"
    }

    detected_goal = None
    for keyword, goal in goal_map.items():
        if keyword in msg:
            detected_goal = goal
            break

    if detected_goal:
    
        INTENT_TO_ENUM = {
            "travel": "travel",
            "property": "property",
            "emergency": "emergency_fund",
            "balanced": "general"
        }

        goal_enum_value = INTENT_TO_ENUM.get(detected_goal, "general")

        requests.put(
            "http://localhost:8000/users/me",
            headers={"Authorization": auth_header},
            json={"savings_goal": goal_enum_value}
        )
        print(f"🎯 Auto-detected goal (mapped): {goal_enum_value}")


    
    if intent["intent"] == "update_income":
        amount = intent["amount"]
        requests.put(
            "http://localhost:8000/users/me",
            headers={"Authorization": auth_header, "Content-Type": "application/json"},
            json={"monthly_income": amount}
        )
        reply = f"I have updated your monthly income to {amount} HUF."
        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    
    if intent["intent"] == "add_expense":
        requests.post(
            "http://localhost:8000/transactions/",
            headers={"Authorization": auth_header, "Content-Type": "application/json"},
            json={
                "type": "expense",
                "category": intent["category"],
                "amount": intent["amount"]
            }
        )
        reply = f"I have recorded your expense: {intent['amount']} HUF ({intent['category']})."
        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    
    if intent["intent"] == "get_recommendation":
    
        updated_user = requests.get(
            "http://localhost:8000/users/me",
            headers={"Authorization": auth_header}
        ).json()
        print("🔄 Updated user goal:", updated_user.get("savings_goal"))


        response = requests.get(
            "http://localhost:8000/recommendations/",
            headers={"Authorization": auth_header}
        )

        if response.status_code != 200:
            return ChatResponse(reply="Recommendation service error.")

        recs = response.json()

        
        if not recs:
            return ChatResponse(reply="No recommendation available right now.")

        rec = recs[0]
        reply = f"I recommend this saving package:\n- {rec['name']} ({rec['monthly']} HUF): {rec['description']}"

        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    
    if intent["intent"] == "get_balance":
        summary = requests.get(
            "http://localhost:8000/transactions/summary",
            headers={"Authorization": auth_header}
        ).json()
        reply = f"Your current balance is {summary['balance']} HUF."
        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    
    if intent["intent"] == "get_monthly_summary":
        summary = requests.get(
            "http://localhost:8000/transactions/monthly-summary",
            headers={"Authorization": auth_header}
        ).json()
        text = "\n".join([f"{k}: {v} HUF" for k, v in summary["summary"].items()])
        reply = f"Your monthly spending:\n{text}"
        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    
    if intent["intent"] == "get_package_details":
        last_assistant_msg = (
            db.query(ConversationHistory)
            .filter(
                ConversationHistory.user_id == current_user.id,
                ConversationHistory.role == "assistant"
            )
            .order_by(ConversationHistory.created_at.desc())
            .first()
        )

        if not last_assistant_msg:
            reply = "I don't know which package you're referring to. Please ask for a recommendation first."
            _save_history(db, current_user.id, req.message, reply)
            return ChatResponse(reply=reply)

        match = re.search(
            r"(BalancedSaver|FoodSaver Lite|Entertainment Cutback|TravelSaver Lite|TravelSaver Plus|PropertyStarter|EmergencyFund Basic)",
            last_assistant_msg.message
        )

        if not match:
            reply = "I couldn't identify the package name. Please ask for a recommendation again."
            _save_history(db, current_user.id, req.message, reply)
            return ChatResponse(reply=reply)

        package_name = match.group(1)

        details = requests.get(
            f"http://localhost:8000/packages/{package_name}"
        ).json()

        reply = (
            f"{details['name']} includes the following: "
            f"{details['details']}"
        )

        _save_history(db, current_user.id, req.message, reply)
        return ChatResponse(reply=reply)

    history = (
        db.query(ConversationHistory)
        .filter(ConversationHistory.user_id == current_user.id)
        .order_by(ConversationHistory.created_at.desc())
        .limit(5)
        .all()
    )

    if history:
        history_text = "\n".join(
            [f"{h.role}: {h.message}" for h in reversed(history)]
        )
    else:
        history_text = "No previous messages."

    reply = _generate_model_reply(req.message, db, current_user, auth_header, history_text)
    _save_history(db, current_user.id, req.message, reply)
    return ChatResponse(reply=reply)




def _save_history(db, user_id, user_msg, bot_msg):
    db.add(ConversationHistory(user_id=user_id, role="user", message=user_msg))
    db.add(ConversationHistory(user_id=user_id, role="assistant", message=bot_msg))
    db.commit()


def _generate_model_reply(message, db, current_user, auth_header, history_text):
    txs = db.query(Transaction).filter(Transaction.user_id == current_user.id).all()
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    balance = total_income - total_expense

    today = date.today()
    first_day = date(today.year, today.month, 1)
    next_month = date(today.year + (today.month == 12), (today.month % 12) + 1, 1)

    monthly_rows = (
        db.query(Transaction.category, func.sum(Transaction.amount).label("total"))
        .filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
            Transaction.created_at >= first_day,
            Transaction.created_at < next_month,
        )
        .group_by(Transaction.category)
        .all()
    )

    monthly_summary_text = "\n".join(
        [f"- {row.category}: {row.total} HUF" for row in monthly_rows]
    ) if monthly_rows else "No expenses recorded this month."

    
    rec_list = requests.get(
        "http://localhost:8000/recommendations/",
        headers={"Authorization": auth_header}
    ).json()

    rec = rec_list[0] if rec_list else {}

    package_name = rec.get("name", "No package")
    package_amount = rec.get("monthly", 0)
    package_description = rec.get("description", "")

    prompt = f"""
You are a concise financial assistant.

Follow these rules strictly:
- Answer in 3–5 sentences.
- Do NOT use emojis or hashtags.
- Do NOT repeat the user's question.
- Do NOT repeat any financial data provided in the prompt.
- Keep the tone professional, neutral and practical.
- Focus on actionable financial advice.
- Avoid motivational or emotional language.

Conversation history:
{history_text}

User financial data:
Balance: {balance} HUF
Income: {total_income} HUF
Expenses: {total_expense} HUF

Monthly spending:
{monthly_summary_text}

Recommended package:
{package_name} – {package_amount} HUF
{package_description}

User question:
{message}

Your answer:
"""

    raw_reply = call_local_llm(prompt)
    cleaned = clean_response(raw_reply)
    return cleaned
