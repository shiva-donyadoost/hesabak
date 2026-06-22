from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_auth
from app.services.notification_service import get_notifications, mark_as_read, get_unread_count

router = APIRouter(prefix="/notifications", tags=["notifications"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def notification_list(request: Request, db: Session = Depends(get_db),
                      user_id: int = Depends(require_auth)):
    notifications = get_notifications(user_id, db)
    unread = get_unread_count(user_id, db)
    return templates.TemplateResponse("notifications/list.html", {
        "request": request, "notifications": notifications, "unread": unread,
    })


@router.post("/{n_id}/read")
def notification_read(request: Request, n_id: int, db: Session = Depends(get_db),
                      user_id: int = Depends(require_auth)):
    mark_as_read(n_id, user_id, db)
    return RedirectResponse(url="/notifications/", status_code=302)


@router.post("/read-all")
def notification_read_all(request: Request, db: Session = Depends(get_db),
                          user_id: int = Depends(require_auth)):
    for n in get_notifications(user_id, db):
        mark_as_read(n.id, user_id, db)
    return RedirectResponse(url="/notifications/", status_code=302)
