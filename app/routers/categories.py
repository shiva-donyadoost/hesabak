from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_auth
from app.models.category import Category

router = APIRouter(prefix="/categories", tags=["categories"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def category_list(request: Request, db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    cats = db.query(Category).filter(Category.user_id == user_id).order_by(Category.type, Category.name).all()
    return templates.TemplateResponse("categories/list.html", {
        "request": request, "categories": cats,
        "now": __import__("datetime").datetime.now(),
    })


@router.get("/create")
def category_create_page(request: Request, user_id: int = Depends(require_auth)):
    return templates.TemplateResponse("categories/_form.html", {
        "request": request, "category": None,
    })


@router.post("/create")
def category_create(request: Request, name: str = Form(...), type: str = Form(...),
                    db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    cat = Category(user_id=user_id, name=name, type=type)
    db.add(cat)
    db.commit()
    return RedirectResponse(url="/categories/", status_code=302)


@router.get("/{cat_id}/edit")
def category_edit_page(request: Request, cat_id: int, db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    cat = db.query(Category).filter(Category.id == cat_id, Category.user_id == user_id).first()
    if not cat:
        return RedirectResponse(url="/categories/", status_code=302)
    return templates.TemplateResponse("categories/_form.html", {
        "request": request, "category": cat,
    })


@router.post("/{cat_id}/edit")
def category_edit(request: Request, cat_id: int, name: str = Form(...),
                  type: str = Form(...), db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    cat = db.query(Category).filter(Category.id == cat_id, Category.user_id == user_id).first()
    if cat:
        cat.name = name
        cat.type = type
        db.commit()
    return RedirectResponse(url="/categories/", status_code=302)


@router.post("/{cat_id}/delete")
def category_delete(request: Request, cat_id: int, db: Session = Depends(get_db), user_id: int = Depends(require_auth)):
    cat = db.query(Category).filter(Category.id == cat_id, Category.user_id == user_id).first()
    if cat:
        db.delete(cat)
        db.commit()
    return RedirectResponse(url="/categories/", status_code=302)
