from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from pydantic import BaseModel

from app.database import get_db
from app.auth import get_current_user
from app.models import User, Transaction

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


PACKAGE_GROUPS = {
    "travel": [
        {
            "name": "Travel Start",
            "monthly": 20000,
            "description": "Goal-based savings plan for smaller travel goals.",
            "details": "Includes travel goal tracking, progress reports, and optional automatic deposits.",
            "popularity": 87
        },
        {
            "name": "Travel Boost",
            "monthly": 40000,
            "description": "Faster savings plan for bigger travel goals.",
            "details": "Includes accelerated savings options, travel budgeting tools, and goal forecasting.",
            "popularity": 65
        },
        {
            "name": "Travel Max",
            "monthly": 60000,
            "description": "High-intensity savings plan for major travel goals.",
            "details": "Designed for rapid savings accumulation with advanced travel planning tools.",
            "popularity": 42
        },
        {
            "name": "Travel Premium",
            "monthly": 80000,
            "description": "Premium travel savings for long-distance or multi-country trips.",
            "details": "Includes multi-goal travel planning, currency forecasting, and seasonal travel insights.",
            "popularity": 38
        }
    ],

    "property": [
        {
            "name": "Home Start",
            "monthly": 60000,
            "description": "Long-term savings plan for property goals.",
            "details": "Includes long-term savings projections, property goal planning, and financial health reports.",
            "popularity": 90
        },
        {
            "name": "Home Pro",
            "monthly": 90000,
            "description": "Advanced savings plan for faster property acquisition.",
            "details": "Includes enhanced projections, investment suggestions, and property market insights.",
            "popularity": 55
        },
        {
            "name": "Home Max",
            "monthly": 120000,
            "description": "High-tier plan for rapid home purchase or renovation goals.",
            "details": "Includes renovation budgeting, mortgage readiness scoring, and property investment analytics.",
            "popularity": 33
        }
    ],

    "education": [
        {
            "name": "Edu Basic",
            "monthly": 15000,
            "description": "Entry-level savings plan for smaller education expenses.",
            "details": "Includes tuition tracking, semester budgeting, and study material planning.",
            "popularity": 78
        },
        {
            "name": "Edu Plus",
            "monthly": 30000,
            "description": "Mid-tier plan for long-term education goals.",
            "details": "Includes multi-year tuition forecasting, scholarship planning tools, and academic milestone tracking.",
            "popularity": 52
        },
        {
            "name": "Edu Max",
            "monthly": 50000,
            "description": "Premium savings plan for university or international studies.",
            "details": "Includes international tuition comparison, visa cost planning, and education investment insights.",
            "popularity": 41
        }
    ],

    "emergency": [
        {
            "name": "Emergency Basic",
            "monthly": 20000,
            "description": "Basic emergency fund plan to build a safety net.",
            "details": "Includes emergency fund tracking, risk alerts, and monthly financial stability reports.",
            "popularity": 95
        },
        {
            "name": "Emergency Plus",
            "monthly": 35000,
            "description": "Enhanced emergency fund plan for greater financial protection.",
            "details": "Includes advanced risk analysis, emergency forecasting, and savings automation.",
            "popularity": 70
        },
        {
            "name": "Emergency Max",
            "monthly": 50000,
            "description": "High-level emergency savings for maximum financial security.",
            "details": "Includes crisis scenario simulations, income loss protection planning, and emergency liquidity tools.",
            "popularity": 48
        }
    ],

    "retirement": [
        {
            "name": "Retirement Basic",
            "monthly": 25000,
            "description": "Starter plan for long-term retirement savings.",
            "details": "Includes retirement age projection, pension gap analysis, and monthly contribution suggestions.",
                       "popularity": 82
        },
        {
            "name": "Retirement Plus",
            "monthly": 50000,
            "description": "Balanced retirement savings plan for stable long-term growth.",
            "details": "Includes inflation-adjusted forecasting, risk scoring, and retirement lifestyle planning.",
            "popularity": 60
        },
        {
            "name": "Retirement Premium",
            "monthly": 80000,
            "description": "Premium retirement plan for high-income users.",
            "details": "Includes investment diversification insights, long-term wealth modeling, and tax optimization tools.",
            "popularity": 39
        }
    ],

    "general": [
        {
            "name": "General Start",
            "monthly": 10000,
            "description": "Flexible savings plan for everyday goals.",
            "details": "Includes simple budgeting tools, goal tracking, and spending insights.",
            "popularity": 88
        },
        {
            "name": "General Plus",
            "monthly": 25000,
            "description": "Mid-tier general savings plan for multi-purpose goals.",
            "details": "Includes multi-goal management, smart deposit suggestions, and spending pattern analysis.",
            "popularity": 57
        },
        {
            "name": "General Max",
            "monthly": 45000,
            "description": "High-tier general savings plan for larger financial targets.",
            "details": "Includes advanced analytics, savings automation, and long-term financial planning tools.",
            "popularity": 36
        }
    ],

    "other": [
        {
            "name": "Custom Basic",
            "monthly": 15000,
            "description": "Flexible savings plan for unique personal goals.",
            "details": "Includes customizable goal templates, progress tracking, and reminders.",
            "popularity": 74
        },
        {
            "name": "Custom Plus",
            "monthly": 30000,
            "description": "Enhanced plan for more complex or multi-step goals.",
            "details": "Includes milestone planning, cost breakdown tools, and smart deposit recommendations.",
            "popularity": 51
        }
    ],

    "balanced": [
        {
            "name": "Balanced Basic",
            "monthly": 25000,
            "description": "Balanced savings plan that fits a stable budget.",
            "details": "Includes automatic monthly deposit, no withdrawal fees, and flexible savings adjustments.",
            "popularity": 80
        },
        {
            "name": "Balanced Plus",
            "monthly": 40000,
            "description": "Improved balanced plan for medium-term goals.",
            "details": "Includes risk-adjusted forecasting, spending balance analysis, and savings optimization.",
            "popularity": 58
        }
    ]
}

def get_category_for_package(package_name: str):
    for category, packages in PACKAGE_GROUPS.items():
        for p in packages:
            if p["name"] == package_name:
                return category
    return None


def analyze_user_spending(current_user: User, db: Session):
    today = date.today()
    first_day = date(today.year, today.month, 1)

    next_month_first = (
        date(today.year + 1, 1, 1)
        if today.month == 12
        else date(today.year, today.month + 1, 1)
    )

    monthly_rows = (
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

    txs = db.query(Transaction).filter(Transaction.user_id == current_user.id).all()
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    balance = total_income - total_expense

    biggest = max(monthly_rows, key=lambda r: r.total) if monthly_rows else None

    return balance, biggest




class Feedback(BaseModel):
    recommendation: str
    accepted: bool

@router.post("/feedback")
def save_feedback(
    fb: Feedback,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"📌 Feedback from {current_user.username}: {fb.recommendation} → {fb.accepted}")
    return {"message": "Feedback saved successfully"}
