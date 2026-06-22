from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.account import Account

router = APIRouter(prefix="/accounts", tags=["accounts"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def account_list(request: Request, db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    return templates.TemplateResponse("accounts/list.html", {
        "request": request, "accounts": accounts,
    })


@router.get("/create")
def account_create_page(request: Request, user_id: int = Depends(require_auth)):
    return templates.TemplateResponse("accounts/_form.html", {
        "request": request, "account": None,
    })


@router.post("/create")
def account_create(request: Request, name: str = Form(...), type: str = Form(...),
                   balance: float = Form(0.0), db: Session = Depends(get_db),
                   user_id: int = Depends(require_auth)):
    acc = Account(user_id=user_id, name=name, type=type, balance=balance)
    db.add(acc)
    db.commit()
    return RedirectResponse(url="/accounts/", status_code=302)


@router.get("/{acc_id}/edit")
def account_edit_page(request: Request, acc_id: int, db: Session = Depends(get_db),
                      user_id: int = Depends(require_auth)):
    acc = db.query(Account).filter(Account.id == acc_id, Account.user_id == user_id).first()
    if not acc:
        return RedirectResponse(url="/accounts/", status_code=302)
    return templates.TemplateResponse("accounts/_form.html", {
        "request": request, "account": acc,
    })


@router.post("/{acc_id}/edit")
def account_edit(request: Request, acc_id: int, name: str = Form(...),
                 type: str = Form(...), balance: float = Form(...),
                 db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    acc = db.query(Account).filter(Account.id == acc_id, Account.user_id == user_id).first()
    if acc:
        acc.name = name
        acc.type = type
        acc.balance = balance
        db.commit()
    return RedirectResponse(url="/accounts/", status_code=302)


@router.post("/{acc_id}/delete")
def account_delete(request: Request, acc_id: int, db: Session = Depends(get_db),
                   user_id: int = Depends(require_auth)):
    acc = db.query(Account).filter(Account.id == acc_id, Account.user_id == user_id).first()
    if acc:
        db.delete(acc)
        db.commit()
    return RedirectResponse(url="/accounts/", status_code=302)
