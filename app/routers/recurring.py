from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.recurring import RecurringTransaction
from app.models.account import Account
from app.models.category import Category

router = APIRouter(prefix="/recurring", tags=["recurring"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def recurring_list(request: Request, db: Session = Depends(get_db),
                   user_id: int = Depends(require_auth)):
    items = db.query(RecurringTransaction).filter(RecurringTransaction.user_id == user_id).all()
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    categories = db.query(Category).filter(Category.user_id == user_id).all()
    acc_names = {a.id: a.name for a in accounts}
    cat_names = {c.id: c.name for c in categories}
    return templates.TemplateResponse("recurring/list.html", {
        "request": request, "items": items,
        "acc_names": acc_names, "cat_names": cat_names,
        "now": datetime.now(),
    })


@router.get("/create")
def recurring_create_page(request: Request, db: Session = Depends(get_db),
                          user_id: int = Depends(require_auth)):
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    categories = db.query(Category).filter(Category.user_id == user_id).all()
    return templates.TemplateResponse("recurring/_form.html", {
        "request": request, "item": None,
        "accounts": accounts, "categories": categories,
        "now": datetime.now(),
    })


@router.post("/create")
def recurring_create(request: Request, title: str = Form(...), amount: float = Form(...),
                     type: str = Form(...), account_id: int = Form(...),
                     category_id: int = Form(0), frequency: str = Form(...),
                     next_run: str = Form(...), db: Session = Depends(get_db),
                     user_id: int = Depends(require_auth)):
    cat_id = category_id if category_id > 0 else None
    item = RecurringTransaction(
        user_id=user_id, title=title, amount=amount,
        type=type, account_id=account_id, category_id=cat_id,
        frequency=frequency,
        next_run=datetime.strptime(next_run, "%Y-%m-%d"),
    )
    db.add(item)
    db.commit()
    return RedirectResponse(url="/recurring/", status_code=302)


@router.post("/{r_id}/toggle")
def recurring_toggle(request: Request, r_id: int, db: Session = Depends(get_db),
                     user_id: int = Depends(require_auth)):
    item = db.query(RecurringTransaction).filter(
        RecurringTransaction.id == r_id, RecurringTransaction.user_id == user_id
    ).first()
    if item:
        item.active = not item.active
        db.commit()
    return RedirectResponse(url="/recurring/", status_code=302)


@router.post("/{r_id}/delete")
def recurring_delete(request: Request, r_id: int, db: Session = Depends(get_db),
                     user_id: int = Depends(require_auth)):
    item = db.query(RecurringTransaction).filter(
        RecurringTransaction.id == r_id, RecurringTransaction.user_id == user_id
    ).first()
    if item:
        db.delete(item)
        db.commit()
    return RedirectResponse(url="/recurring/", status_code=302)
