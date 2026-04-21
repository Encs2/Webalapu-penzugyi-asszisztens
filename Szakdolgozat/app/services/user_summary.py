from sqlalchemy.orm import Session
from app.models import Transaction, User

def build_user_financial_summary(db: Session, user: User) -> str:
    
    txs = (
        db.query(Transaction)
        .filter(Transaction.user_id == user.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )

    
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    balance = total_income - total_expense

    
    recent = "\n".join(
        f"- {t.type} | {t.category} | {t.amount} HUF"
        for t in txs[:5]
    ) or "No transactions yet."

    summary = f"""
User financial summary:
- Balance: {balance} HUF
- Total income: {total_income} HUF
- Total expense: {total_expense} HUF
- Monthly income: {user.monthly_income or "unknown"}
- Savings goal: {user.savings_goal or "none"}

Recent transactions:
{recent}
"""

    return summary
