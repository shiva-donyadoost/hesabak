from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_auth
from app.core.security import hash_password, verify_password
from app.models.user import User

router = APIRouter(prefix="/profile", tags=["profile"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def profile_page(request: Request, db: Session = Depends(get_db),
                 user_id: int = Depends(require_auth)):
    user = db.query(User).filter(User.id == user_id).first()
    return templates.TemplateResponse("profile/index.html", {
        "request": request, "user": user,
    })


@router.post("/update")
def profile_update(request: Request, full_name: str = Form(...),
                   username: str = Form(...), db: Session = Depends(get_db),
                   user_id: int = Depends(require_auth)):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        existing = db.query(User).filter(User.username == username, User.id != user_id).first()
        if existing:
            return templates.TemplateResponse("profile/index.html", {
                "request": request, "user": user,
                "error": "این نام کاربری قبلاً استفاده شده است.",
            })
        user.full_name = full_name
        user.username = username
        db.commit()
    return RedirectResponse(url="/profile/", status_code=302)


@router.post("/change-password")
def change_password(request: Request, current_password: str = Form(...),
                    new_password: str = Form(...), db: Session = Depends(get_db),
                    user_id: int = Depends(require_auth)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not verify_password(current_password, user.password_hash):
        return templates.TemplateResponse("profile/index.html", {
            "request": request, "user": user,
            "error": "رمز عبور فعلی اشتباه است.",
        })
    user.password_hash = hash_password(new_password)
    db.commit()
    return RedirectResponse(url="/profile/", status_code=302)
