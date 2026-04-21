from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from app.database import get_db
from app.models import Transaction, User
from app.schemas import TransactionCreate, TransactionResponse
from app.auth import get_current_user
from datetime import datetime, date, timedelta
from sqlalchemy import func


router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_tx = Transaction(
        user_id=current_user.id,
        type=transaction.type,
        category=transaction.category,
        amount=transaction.amount,
    )
    db.add(new_tx)
    db.commit()
    db.refresh(new_tx)
    return new_tx

@router.get("/", response_model=List[TransactionResponse])
def list_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(Transaction)
        .filter(Transaction.user_id == current_user.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )

@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tx = (
        db.query(Transaction)
        .filter(Transaction.id == transaction_id, Transaction.user_id == current_user.id)
        .first()
    )

    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

    db.delete(tx)
    db.commit()
    return None

@router.get("/summary")
def transactions_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict:
    txs = db.query(Transaction).filter(Transaction.user_id == current_user.id).all()

    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    balance = total_income - total_expense

    monthly = {}
    for t in txs:
        key = t.created_at.strftime("%Y-%m")
        if key not in monthly:
            monthly[key] = {"income": 0.0, "expense": 0.0}
        monthly[key][t.type] += t.amount

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "monthly": monthly
    }

@router.get("/monthly-summary")
def get_monthly_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()
    first_day = date(today.year, today.month, 1)
    
    if today.month == 12:
        next_month_first = date(today.year + 1, 1, 1)
    else:
        next_month_first = date(today.year, today.month + 1, 1)

    
    rows = (
        db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total")
        )
        .filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
            Transaction.created_at >= first_day,
            Transaction.created_at < next_month_first,
        )
        .group_by(Transaction.category)
        .all()
    )

    summary = {row.category: row.total for row in rows}
    return {"month": today.strftime("%Y-%m"), "summary": summary}
