from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
import requests, time

from app.auth import get_current_user
from app.models import SavingsGoalEnum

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


def pick_recommendations(user: User, db: Session):
    goal = user.savings_goal if user.savings_goal else "balanced"

    if goal in PACKAGE_GROUPS:
        sorted_packages = sorted(
            PACKAGE_GROUPS[goal],
            key=lambda x: -x["popularity"]
        )
        return [sorted_packages[0]]

    return []


def map_goal_to_category(goal_enum: SavingsGoalEnum | None) -> str:
    if goal_enum is None:
        return "balanced"

    if goal_enum == SavingsGoalEnum.TRAVEL:
        return "travel"

    if goal_enum == SavingsGoalEnum.PROPERTY:
        return "property"

    if goal_enum == SavingsGoalEnum.EDUCATION:
        return "education"

    if goal_enum == SavingsGoalEnum.EMERGENCY_FUND:
        return "emergency"

    if goal_enum == SavingsGoalEnum.RETIREMENT:
        return "retirement"

    if goal_enum == SavingsGoalEnum.GENERAL:
        return "general"

    if goal_enum == SavingsGoalEnum.OTHER:
        return "other"

   
    return "balanced"



@router.get("/")
def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category_key = map_goal_to_category(current_user.savings_goal)
    packages = PACKAGE_GROUPS.get(category_key, [])
    return packages

@router.get("/all")
def get_all_packages():
    all_packages = []
    for category, packages in PACKAGE_GROUPS.items():
        for p in packages:
            all_packages.append({
                "name": p["name"],
                "monthly": p["monthly"],
                "description": p["description"],
                "details": p["details"],
                "category": category,
                "popularity": p["popularity"]
            })
    return all_packages
