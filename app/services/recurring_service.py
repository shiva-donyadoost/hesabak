from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.recurring import RecurringTransaction
from app.models.transaction import Transaction
from app.models.notification import Notification


def process_due_recurring(user_id: int, db: Session):
    now = datetime.now()
    due_items = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == user_id,
        RecurringTransaction.active == True,
        RecurringTransaction.next_run <= now,
    ).all()

    for item in due_items:
        t = Transaction(
            user_id=user_id,
            account_id=item.account_id,
            category_id=item.category_id,
            title=item.title,
            amount=item.amount,
            type=item.type,
            transaction_date=now,
        )
        db.add(t)

        import calendar
        if item.frequency == "daily":
            delta = timedelta(days=1)
        elif item.frequency == "weekly":
            delta = timedelta(weeks=1)
        elif item.frequency == "monthly":
            month = item.next_run.month + 1
            year = item.next_run.year
            if month > 12:
                month = 1
                year += 1
            last_day = calendar.monthrange(year, month)[1]
            day = min(item.next_run.day, last_day)
            item.next_run = item.next_run.replace(year=year, month=month, day=day)
            delta = None
        elif item.frequency == "yearly":
            item.next_run = item.next_run.replace(year=item.next_run.year + 1)
            delta = None

        if delta:
            item.next_run = item.next_run + delta

        db.add(item)

        n = Notification(
            user_id=user_id,
            title="تراکنش تکرارشونده",
            message=f"تراکنش '{item.title}' به مبلغ {item.amount:,.0f} ریال به صورت خودکار ثبت شد.",
        )
        db.add(n)

    db.commit()
    return len(due_items)
