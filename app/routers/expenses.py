from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.transaction import Transaction
from app.models.account import Account
from app.models.category import Category
from app.services.budget_service import check_budget_alerts

router = APIRouter(prefix="/expenses", tags=["expenses"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def expense_list(request: Request, search: str = "", month: str = "",
                 category_id: str = "", db: Session = Depends(get_db),
                 user_id: int = Depends(require_auth)):
    q = db.query(Transaction).filter(
        Transaction.user_id == user_id, Transaction.type == "expense"
    )
    if search:
        q = q.filter(Transaction.title.contains(search))
    if month:
        parts = month.split("-")
        if len(parts) == 2:
            q = q.filter(func.strftime("%m", Transaction.transaction_date) == parts[1])
            q = q.filter(func.strftime("%Y", Transaction.transaction_date) == parts[0])
    if category_id:
        q = q.filter(Transaction.category_id == int(category_id))

    transactions = q.order_by(Transaction.transaction_date.desc()).all()
    categories = db.query(Category).filter(Category.user_id == user_id, Category.type == "expense").all()
    all_cats = db.query(Category).filter(Category.user_id == user_id).all()
    cat_names = {c.id: c.name for c in all_cats}

    now = datetime.now()
    return templates.TemplateResponse("expenses/list.html", {
        "request": request, "transactions": transactions,
        "categories": categories, "now": now,
        "search": search, "month": month, "cat_id": category_id,
        "cat_names": cat_names,
    })


@router.get("/create")
def expense_create_page(request: Request, db: Session = Depends(get_db),
                        user_id: int = Depends(require_auth)):
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    categories = db.query(Category).filter(Category.user_id == user_id, Category.type == "expense").all()
    return templates.TemplateResponse("expenses/_form.html", {
        "request": request, "transaction": None,
        "accounts": accounts, "categories": categories,
        "now": datetime.now(),
    })


@router.post("/create")
def expense_create(request: Request, title: str = Form(...), amount: float = Form(...),
                   account_id: int = Form(...), category_id: int = Form(...),
                   transaction_date: str = Form(...), description: str = Form(""),
                   db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    t = Transaction(
        user_id=user_id, account_id=account_id, category_id=category_id,
        title=title, amount=amount, type="expense",
        description=description,
        transaction_date=datetime.strptime(transaction_date, "%Y-%m-%d"),
    )
    db.add(t)

    acc = db.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()
    if acc:
        acc.balance -= amount
    db.commit()

    check_budget_alerts(user_id, category_id, db)
    return RedirectResponse(url="/expenses/", status_code=302)


@router.post("/{t_id}/delete")
def expense_delete(request: Request, t_id: int, db: Session = Depends(get_db),
                   user_id: int = Depends(require_auth)):
    t = db.query(Transaction).filter(Transaction.id == t_id, Transaction.user_id == user_id).first()
    if t:
        acc = db.query(Account).filter(Account.id == t.account_id).first()
        if acc:
            acc.balance += t.amount
        db.delete(t)
        db.commit()
    return RedirectResponse(url="/expenses/", status_code=302)
