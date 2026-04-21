from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.routes.package_details import get_category_for_package
from app.database import get_db
from app.auth import get_current_user
from app.models import SavingAccount, User
from app.schemas import GoalLimitUpdate
from datetime import datetime, timedelta

router = APIRouter(prefix="/saving_accounts", tags=["Saving Accounts"])


class CreateSavingAccount(BaseModel):
    package_name: str
    monthly_amount: int



def process_monthly_charges(db: Session, user_id: int):
    accounts = db.query(SavingAccount).filter_by(user_id=user_id).all()
    reached_goals = []  

    for acc in accounts:
        if acc.last_charge is None:
            acc.last_charge = datetime.utcnow()
            db.commit()
            continue

        if datetime.utcnow() - acc.last_charge < timedelta(days=30):
            continue

        acc.balance += acc.monthly_amount
        acc.last_charge = datetime.utcnow()

        if acc.goal_limit is not None and acc.balance >= acc.goal_limit:
            reached_goals.append(acc.id)  

    db.commit()
    return reached_goals



@router.post("/")
@router.post("/")
def create_saving_account(
    data: CreateSavingAccount,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    category = get_category_for_package(data.package_name)
    if not category:
        raise HTTPException(status_code=400, detail="Unknown package")

    existing_same_package = db.query(SavingAccount).filter(
        SavingAccount.user_id == current_user.id,
        SavingAccount.package_name == data.package_name
    ).first()

    if existing_same_package:
        raise HTTPException(status_code=400, detail="This package is already active")

    existing_same_category = db.query(SavingAccount).filter(
        SavingAccount.user_id == current_user.id,
        SavingAccount.category == category
    ).first()

    if existing_same_category:
        existing_same_category.package_name = data.package_name
        existing_same_category.monthly_amount = data.monthly_amount
        db.commit()
        db.refresh(existing_same_category)
        return {"message": "Package updated", "account": existing_same_category}

    account = SavingAccount(
        user_id=current_user.id,
        package_name=data.package_name,
        monthly_amount=data.monthly_amount,
        category=category,
        balance=0,
        is_frozen=False
    )
    db.add(account)
    db.commit()
    db.refresh(account)

    return {"message": "Saving account created", "account": account}



@router.get("/")
def list_saving_accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reached = process_monthly_charges(db, current_user.id)

    accounts = db.query(SavingAccount).filter(
        SavingAccount.user_id == current_user.id
    ).all()

    return {
        "accounts": accounts,
        "reached_goals": reached
    }


@router.post("/{account_id}/freeze")
def freeze_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    acc = db.query(SavingAccount).filter(
        SavingAccount.id == account_id,
        SavingAccount.user_id == current_user.id
    ).first()

    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    acc.is_frozen = True
    db.commit()

    return {"message": "Account frozen"}


@router.post("/{account_id}/unfreeze")
def unfreeze_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    acc = db.query(SavingAccount).filter(
        SavingAccount.id == account_id,
        SavingAccount.user_id == current_user.id
    ).first()

    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    acc.is_frozen = False
    db.commit()

    return {"message": "Account unfrozen"}

@router.patch("/{account_id}/goal_limit")
def update_goal_limit(
    account_id: int,
    data: GoalLimitUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    account = db.query(SavingAccount).filter_by(id=account_id, user_id=current_user.id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Saving account not found")

    account.goal_limit = data.goal_limit
    db.commit()
    db.refresh(account)

    return {"message": "Goal limit updated", "goal_limit": account.goal_limit}


@router.delete("/{account_id}")
def delete_saving_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    acc = db.query(SavingAccount).filter(
        SavingAccount.id == account_id,
        SavingAccount.user_id == current_user.id
    ).first()

    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    db.delete(acc)
    db.commit()

    return {"message": "Saving account deleted"}
