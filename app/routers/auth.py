from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import hash_password, verify_password, get_current_user
from app.models.user import User
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse("auth/login.html", {
            "request": request, "error": "نام کاربری یا رمز عبور اشتباه است."
        })
    request.session["user_id"] = user.id
    return RedirectResponse(url="/dashboard", status_code=302)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request})


@router.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...),
             full_name: str = Form(...), db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return templates.TemplateResponse("auth/register.html", {
            "request": request, "error": "این نام کاربری قبلاً ثبت شده است."
        })
    user = User(username=username, password_hash=hash_password(password), full_name=full_name)
    db.add(user)
    db.commit()
    db.refresh(user)

    from app.models.category import Category
    default_income_cats = ["حقوق", "فروش", "هدیه", "سرمایه‌گذاری"]
    default_expense_cats = ["خوراک", "درمان", "حمل و نقل", "قبوض", "تفریح", "خرید"]
    for name in default_income_cats:
        db.add(Category(user_id=user.id, name=name, type="income"))
    for name in default_expense_cats:
        db.add(Category(user_id=user.id, name=name, type="expense"))
    db.commit()

    request.session["user_id"] = user.id
    return RedirectResponse(url="/dashboard", status_code=302)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/auth/login", status_code=302)
