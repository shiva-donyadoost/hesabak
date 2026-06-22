from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.budget import Budget
from app.models.category import Category
from app.services.budget_service import get_budget_summary

router = APIRouter(prefix="/budgets", tags=["budgets"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def budget_list(request: Request, db: Session = Depends(get_db),
                user_id: int = Depends(require_auth)):
    summary = get_budget_summary(user_id, db)
    categories = db.query(Category).filter(Category.user_id == user_id).all()
    cat_names = {c.id: c.name for c in categories}
    return templates.TemplateResponse("budgets/list.html", {
        "request": request, "budgets": summary,
        "cat_names": cat_names, "now": datetime.now(),
    })


@router.get("/create")
def budget_create_page(request: Request, db: Session = Depends(get_db),
                       user_id: int = Depends(require_auth)):
    categories = db.query(Category).filter(Category.user_id == user_id, Category.type == "expense").all()
    return templates.TemplateResponse("budgets/_form.html", {
        "request": request, "budget": None,
        "categories": categories, "now": datetime.now(),
    })


@router.post("/create")
def budget_create(request: Request, category_id: int = Form(...),
                  amount: float = Form(...), db: Session = Depends(get_db),
                  user_id: int = Depends(require_auth)):
    now = datetime.now()
    existing = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.category_id == category_id,
        Budget.month == now.month,
        Budget.year == now.year,
    ).first()
    if existing:
        existing.amount = amount
    else:
        b = Budget(user_id=user_id, category_id=category_id,
                   month=now.month, year=now.year, amount=amount)
        db.add(b)
    db.commit()
    return RedirectResponse(url="/budgets/", status_code=302)


@router.post("/{b_id}/delete")
def budget_delete(request: Request, b_id: int, db: Session = Depends(get_db),
                  user_id: int = Depends(require_auth)):
    b = db.query(Budget).filter(Budget.id == b_id, Budget.user_id == user_id).first()
    if b:
        db.delete(b)
        db.commit()
    return RedirectResponse(url="/budgets/", status_code=302)
