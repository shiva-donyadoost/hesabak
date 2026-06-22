from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.budget import Budget
from app.models.transaction import Transaction
from app.models.notification import Notification
from app.models.category import Category


def get_budget_summary(user_id: int, db: Session):
    now = datetime.now()
    budgets = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == now.month,
        Budget.year == now.year,
    ).all()

    result = []
    for b in budgets:
        spent = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.category_id == b.category_id,
            Transaction.type == "expense",
            func.strftime("%m", Transaction.transaction_date) == f"{now.month:02d}",
            func.strftime("%Y", Transaction.transaction_date) == str(now.year),
        ).scalar() or 0.0

        remaining = b.amount - spent
        percentage = (spent / b.amount * 100) if b.amount > 0 else 0
        result.append({
            "budget": b,
            "spent": spent,
            "remaining": remaining,
            "percentage": min(percentage, 100),
        })
    return result


def check_budget_alerts(user_id: int, category_id: int, db: Session):
    now = datetime.now()
    budget = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.category_id == category_id,
        Budget.month == now.month,
        Budget.year == now.year,
    ).first()

    if not budget:
        return

    category = db.query(Category).filter(Category.id == category_id).first()
    cat_name = category.name if category else str(category_id)

    spent = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.category_id == category_id,
        Transaction.type == "expense",
        func.strftime("%m", Transaction.transaction_date) == f"{now.month:02d}",
        func.strftime("%Y", Transaction.transaction_date) == str(now.year),
    ).scalar() or 0.0

    if budget.amount == 0:
        return

    percentage = spent / budget.amount * 100
    thresholds = [80, 90, 100]

    for t in thresholds:
        existing = db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.title == f"هشدار بودجه: {cat_name}",
            Notification.message.like(f"%{int(t)}%"),
        ).first()

        if percentage >= t and not existing:
            msg = f"شما {int(percentage)}٪ بودجه {cat_name} را مصرف کرده‌اید."
            notification = Notification(
                user_id=user_id,
                title=f"هشدار بودجه: {cat_name}",
                message=msg,
            )
            db.add(notification)
            db.commit()
