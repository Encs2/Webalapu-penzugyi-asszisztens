from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from app.models import GenderEnum, SavingsGoalEnum
from typing import Optional, Union

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None
    birth_date: Optional[Union[datetime, str]] = None
    gender: Optional[Union[GenderEnum, str]] = None
    monthly_income: Optional[float] = Field(None, ge=0)
    savings_goal: Optional[Union[SavingsGoalEnum, str]] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    birth_date: Optional[datetime] = None
    gender: Optional[GenderEnum] = None
    monthly_income: Optional[float] = Field(None, ge=0)
    savings_goal: Optional[SavingsGoalEnum] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    is_active: bool
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"



class TransactionBase(BaseModel):
    type: str = Field(..., pattern="^(income|expense)$")
    category: str = Field(..., min_length=1, max_length=50)
    amount: float = Field(..., gt=0)

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True


class GoalLimitUpdate(BaseModel):
    goal_limit: int | None
