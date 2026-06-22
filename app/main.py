from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, JSONResponse
from starlette.middleware.sessions import SessionMiddleware
from app.core.config import SECRET_KEY, SESSION_MAX_AGE
from app.core.database import engine, Base, SessionLocal
from app.core.security import get_current_user
from app.models import *  # noqa
from app.services.notification_service import get_unread_count

from app.routers import auth, dashboard, incomes, expenses, accounts, transfers, budgets, categories, recurring, notifications, profile

app = FastAPI(title="مدیریت مالی شخصی")

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(incomes.router)
app.include_router(expenses.router)
app.include_router(accounts.router)
app.include_router(transfers.router)
app.include_router(budgets.router)
app.include_router(categories.router)
app.include_router(recurring.router)
app.include_router(notifications.router)
app.include_router(profile.router)


@app.middleware("http")
async def auth_and_context_middleware(request: Request, call_next):
    public_paths = ["/auth/login", "/auth/register", "/"]
    is_public = request.url.path in public_paths or request.url.path.startswith("/static")
    user_id = get_current_user(request) if "session" in request.scope else None

    if not is_public and not user_id:
        return RedirectResponse(url="/auth/login", status_code=302)

    request.state.user_id = user_id

    if user_id:
        db = SessionLocal()
        request.state.unread_count = get_unread_count(user_id, db)
        db.close()
    else:
        request.state.unread_count = 0

    response = await call_next(request)
    return response


app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, max_age=SESSION_MAX_AGE)


@app.exception_handler(HTTPException)
async def redirect_exception_handler(request, exc):
    if exc.status_code in (301, 302, 303) and "Location" in exc.headers:
        return RedirectResponse(url=exc.headers["Location"], status_code=exc.status_code)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/")
def root():
    return RedirectResponse(url="/dashboard", status_code=302)


@app.get("/nav-data")
def nav_data(request: Request):
    return {"unread_count": getattr(request.state, "unread_count", 0)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
