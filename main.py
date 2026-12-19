from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select,func,extract
from sqlalchemy.orm import Session
from datetime import date

import models
import schemas
from database import get_db
from deps import get_current_user
from security import hash_password, verify_password, create_access_token

app = FastAPI(title="Smart Expense Tracker")
def apply_date_filters(query, start_date: date | None, end_date: date | None):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400, detail="start_date must not be after end_date"
        )
    if start_date:
        query = query.where(models.Expense.expense_date >= start_date)
    if end_date:
        query = query.where(models.Expense.expense_date <= end_date)
    return query

@app.post("/register", response_model=schemas.UserResponse, status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    email = user.email.lower()

    existing = db.scalar(select(models.User).where(models.User.email == email))
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    new_user = models.User(email=email, hashed_password=hash_password(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    user = db.scalar(
        select(models.User).where(models.User.email == form_data.username.lower())
    )
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@app.get("/me", response_model=schemas.UserResponse)
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user


# ---------- Expenses ----------

def get_own_expense(db: Session, expense_id: int, user: models.User) -> models.Expense:
    expense = db.get(models.Expense, expense_id)
    if expense is None or expense.user_id != user.id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.post("/expenses", response_model=schemas.ExpenseResponse, status_code=201)
def create_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_expense = models.Expense(**expense.model_dump(), user_id=current_user.id)
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense


@app.get("/expenses", response_model=list[schemas.ExpenseResponse])
def list_expenses(
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = select(models.Expense).where(models.Expense.user_id == current_user.id)

    if category:
        query = query.where(func.lower(models.Expense.category) == category.lower())
    query = apply_date_filters(query, start_date, end_date)

    query = (
        query.order_by(models.Expense.expense_date.desc(), models.Expense.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return db.scalars(query).all()


@app.get("/expenses/{expense_id}", response_model=schemas.ExpenseResponse)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_own_expense(db, expense_id, current_user)


@app.patch("/expenses/{expense_id}", response_model=schemas.ExpenseResponse)
def update_expense(
    expense_id: int,
    changes: schemas.ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    expense = get_own_expense(db, expense_id, current_user)

    for field, value in changes.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    expense = get_own_expense(db, expense_id, current_user)
    db.delete(expense)
    db.commit()

# ---------- Summaries ----------

@app.get("/summary/by-category", response_model=list[schemas.CategoryTotal])
def summary_by_category(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    total = func.sum(models.Expense.amount)
    query = (
        select(
            models.Expense.category,
            total.label("total"),
            func.count(models.Expense.id).label("count"),
        )
        .where(models.Expense.user_id == current_user.id)
        .group_by(models.Expense.category)
        .order_by(total.desc())
    )
    query = apply_date_filters(query, start_date, end_date)

    rows = db.execute(query).all()
    return [{"category": r.category, "total": r.total, "count": r.count} for r in rows]


@app.get("/summary/monthly", response_model=list[schemas.MonthlyTotal])
def summary_monthly(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    year = extract("year", models.Expense.expense_date)
    month = extract("month", models.Expense.expense_date)
    query = (
        select(
            year.label("yr"),
            month.label("mo"),
            func.sum(models.Expense.amount).label("total"),
            func.count(models.Expense.id).label("count"),
        )
        .where(models.Expense.user_id == current_user.id)
        .group_by(year, month)
        .order_by(year.desc(), month.desc())
    )
    query = apply_date_filters(query, start_date, end_date)

    rows = db.execute(query).all()
    return [
        {"month": f"{int(r.yr):04d}-{int(r.mo):02d}", "total": r.total, "count": r.count}
        for r in rows
    ]