from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, EmailStr


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    category: str = Field(min_length=1, max_length=50)
    expense_date: date
    note: str | None = Field(default=None, max_length=255)


class ExpenseResponse(ExpenseCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ExpenseUpdate(BaseModel):
        title: str | None = Field(default=None, min_length=1, max_length=100)
        amount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
        category: str | None = Field(default=None, min_length=1, max_length=50)
        expense_date: date | None = None
        note: str | None = Field(default=None, max_length=255)

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class CategoryTotal(BaseModel):
    category: str
    total: Decimal
    count: int


class MonthlyTotal(BaseModel):
    month: str
    total: Decimal
    count: int