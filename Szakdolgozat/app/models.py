from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class GenderEnum(enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"

class SavingsGoalEnum(enum.Enum):
    TRAVEL = "travel"
    PROPERTY = "property"
    EDUCATION = "education"
    EMERGENCY_FUND = "emergency_fund"
    RETIREMENT = "retirement"
    GENERAL = "general"
    OTHER = "other"

class SavingAccount(Base):
    __tablename__ = "saving_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    package_name = Column(String, nullable=False)
    monthly_amount = Column(Integer, nullable=False)
    category = Column(String, nullable=True)   
    balance = Column(Integer, default=0)
    is_frozen = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    goal_limit = Column(Integer, nullable=True)
    last_charge = Column(DateTime, nullable=True)


    user = relationship("User", back_populates="saving_accounts")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)

    temp_password = Column(String, nullable=True)

    full_name = Column(String(100))
    birth_date = Column(DateTime)
    gender = Column(Enum(GenderEnum))
    monthly_income = Column(Float, default=0.0)
    savings_goal = Column(Enum(SavingsGoalEnum))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    saving_accounts = relationship("SavingAccount", back_populates="user")


class Transaction(Base):
    """Tranzakció modell - bevételek és kiadások"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    type = Column(String(10), nullable=False)  
    category = Column(String(50), nullable=False)
    amount = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", backref="transactions")

class ConversationHistory(Base):
    __tablename__ = "conversation_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String)  
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
