from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_auth
from app.services.statistics_service import (
    get_today_stats, get_month_stats, get_total_balance,
    get_income_expense_trend, get_category_breakdown,
    get_account_balances, get_recent_transactions,
)
from app.services.budget_service import get_budget_summary
from app.services.recurring_service import process_due_recurring
from app.services.notification_service import get_unread_count
from app.models.recurring import RecurringTransaction
from app.models.category import Category

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def dashboard(request: Request, db: Session = Depends(get_db),
              user_id: int = Depends(require_auth)):
    process_due_recurring(user_id, db)

    today = get_today_stats(user_id, db)
    month = get_month_stats(user_id, db)
    total_balance = get_total_balance(user_id, db)

    budget_summary = get_budget_summary(user_id, db)
    total_budget = sum(b["budget"].amount for b in budget_summary)
    total_spent = sum(b["spent"] for b in budget_summary)
    remaining_budget = total_budget - total_spent

    trend = get_income_expense_trend(user_id, db)
    expense_cats = get_category_breakdown(user_id, db, "expense")
    income_cats = get_category_breakdown(user_id, db, "income")
    account_balances = get_account_balances(user_id, db)
    recent = get_recent_transactions(user_id, db)
    unread = get_unread_count(user_id, db)

    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_names = {c.id: c.name for c in categories}

    now = datetime.now()
    upcoming_recurring = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == user_id,
        RecurringTransaction.active == True,
    ).order_by(RecurringTransaction.next_run.asc()).limit(5).all()

    return templates.TemplateResponse("dashboard/index.html", {
        "request": request,
        "today": today,
        "month": month,
        "total_balance": total_balance,
        "remaining_budget": remaining_budget,
        "trend": trend,
        "expense_cats": expense_cats,
        "income_cats": income_cats,
        "account_balances": account_balances,
        "recent": recent,
        "now": now,
        "budget_summary": budget_summary,
        "upcoming_recurring": upcoming_recurring,
        "unread": unread,
        "cat_names": cat_names,
    })
