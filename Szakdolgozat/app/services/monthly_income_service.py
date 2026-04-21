from datetime import date
from sqlalchemy.orm import Session
from app.models import Transaction, User

def apply_monthly_income(db: Session, user: User):
    today = date.today()

    
    if not (1 <= today.day <= 10):
        return

    
    existing = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user.id,
            Transaction.type == "income",
            Transaction.category == "monthly_income",
            Transaction.created_at >= date(today.year, today.month, 1)
        )
        .first()
    )

    if existing:
        return  

    
    if not user.monthly_income:
        return

    
    tx = Transaction(
        user_id=user.id,
        type="income",
        category="monthly_income",
        amount=user.monthly_income
    )
    db.add(tx)
    db.commit()
