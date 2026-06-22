from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.transfer import Transfer
from app.models.account import Account

router = APIRouter(prefix="/transfers", tags=["transfers"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def transfer_list(request: Request, db: Session = Depends(get_db),
                  user_id: int = Depends(require_auth)):
    transfers = db.query(Transfer).filter(Transfer.user_id == user_id).order_by(Transfer.date.desc()).all()
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    acc_names = {a.id: a.name for a in accounts}
    return templates.TemplateResponse("transfers/list.html", {
        "request": request, "transfers": transfers,
        "acc_names": acc_names, "now": datetime.now(),
    })


@router.get("/create")
def transfer_create_page(request: Request, db: Session = Depends(get_db),
                         user_id: int = Depends(require_auth)):
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    return templates.TemplateResponse("transfers/_form.html", {
        "request": request, "transfer": None,
        "accounts": accounts, "now": datetime.now(),
    })


@router.post("/create")
def transfer_create(request: Request, from_account_id: int = Form(...),
                    to_account_id: int = Form(...), amount: float = Form(...),
                    date: str = Form(...), description: str = Form(""),
                    db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    if from_account_id == to_account_id:
        accounts = db.query(Account).filter(Account.user_id == user_id).all()
        return templates.TemplateResponse("transfers/_form.html", {
            "request": request, "transfer": None,
            "accounts": accounts, "now": datetime.now(),
            "error": "حساب مبدأ و مقصد نمی‌توانند یکسان باشند.",
        })

    from_acc = db.query(Account).filter(Account.id == from_account_id, Account.user_id == user_id).first()
    to_acc = db.query(Account).filter(Account.id == to_account_id, Account.user_id == user_id).first()

    if not from_acc or not to_acc:
        return RedirectResponse(url="/transfers/", status_code=302)

    if from_acc.balance < amount:
        accounts = db.query(Account).filter(Account.user_id == user_id).all()
        return templates.TemplateResponse("transfers/_form.html", {
            "request": request, "transfer": None,
            "accounts": accounts, "now": datetime.now(),
            "error": "موجودی حساب مبدأ کافی نیست.",
        })

    t = Transfer(
        user_id=user_id, from_account_id=from_account_id,
        to_account_id=to_account_id, amount=amount,
        description=description,
        date=datetime.strptime(date, "%Y-%m-%d"),
    )
    db.add(t)

    from_acc.balance -= amount
    to_acc.balance += amount
    db.commit()
    return RedirectResponse(url="/transfers/", status_code=302)
