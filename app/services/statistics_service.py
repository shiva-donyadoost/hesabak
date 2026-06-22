from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.transaction import Transaction
from app.models.account import Account


def get_today_stats(user_id: int, db: Session):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)

    income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "income",
        Transaction.transaction_date >= today,
        Transaction.transaction_date < tomorrow,
    ).scalar() or 0.0

    expense = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense",
        Transaction.transaction_date >= today,
        Transaction.transaction_date < tomorrow,
    ).scalar() or 0.0

    return {"income": income, "expense": expense}


def get_month_stats(user_id: int, db: Session):
    now = datetime.now()
    income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "income",
        func.strftime("%m", Transaction.transaction_date) == f"{now.month:02d}",
        func.strftime("%Y", Transaction.transaction_date) == str(now.year),
    ).scalar() or 0.0

    expense = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense",
        func.strftime("%m", Transaction.transaction_date) == f"{now.month:02d}",
        func.strftime("%Y", Transaction.transaction_date) == str(now.year),
    ).scalar() or 0.0

    return {"income": income, "expense": expense}


def get_total_balance(user_id: int, db: Session) -> float:
    balance = db.query(func.sum(Account.balance)).filter(
        Account.user_id == user_id,
    ).scalar() or 0.0
    return balance


def get_income_expense_trend(user_id: int, db: Session, months: int = 6):
    now = datetime.now()
    result = []
    for i in range(months - 1, -1, -1):
        m = now.month - i
        y = now.year
        while m <= 0:
            m += 12
            y -= 1

        income = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "income",
            func.strftime("%m", Transaction.transaction_date) == f"{m:02d}",
            func.strftime("%Y", Transaction.transaction_date) == str(y),
        ).scalar() or 0.0

        expense = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense",
            func.strftime("%m", Transaction.transaction_date) == f"{m:02d}",
            func.strftime("%Y", Transaction.transaction_date) == str(y),
        ).scalar() or 0.0

        months_map = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
            5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
            9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند",
        }
        result.append({
            "month": months_map.get(m, str(m)),
            "income": income,
            "expense": expense,
        })
    return result


def get_category_breakdown(user_id: int, db: Session, type: str):
    from app.models.category import Category
    now = datetime.now()
    results = db.query(
        Category.name, func.sum(Transaction.amount)
    ).join(
        Transaction, Transaction.category_id == Category.id
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == type,
        func.strftime("%m", Transaction.transaction_date) == f"{now.month:02d}",
        func.strftime("%Y", Transaction.transaction_date) == str(now.year),
    ).group_by(Category.name).all()

    return [{"name": r[0], "amount": r[1]} for r in results]


def get_account_balances(user_id: int, db: Session):
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    return [{"name": a.name, "balance": a.balance} for a in accounts]


def get_recent_transactions(user_id: int, db: Session, limit: int = 5):
    return db.query(Transaction).filter(
        Transaction.user_id == user_id,
    ).order_by(Transaction.transaction_date.desc()).limit(limit).all()
