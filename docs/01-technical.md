# Technical Architecture

> For AI agents: This document describes the technical architecture, code structure, and design patterns. Use it to understand how the codebase is organized before making changes.

---

## 1. Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Language | Python | 3.11+ |
| Web Framework | FastAPI | 0.115 |
| ASGI Server | Uvicorn | 0.30 |
| ORM | SQLAlchemy | 2.0 |
| Database | SQLite | (built-in) |
| Template Engine | Jinja2 | 3.1 |
| Auth Sessions | Starlette SessionMiddleware | (signed cookies) |
| Password Hashing | bcrypt | 4.2 |
| Frontend (CSS) | TailwindCSS via CDN | 3.x |
| Charts | ApexCharts | (CDN) |
| Icons | Lucide | (CDN) |
| Font | Vazirmatn | (Google Fonts) |

---

## 2. Project Structure

```
E:\ai-project/
├── .env                          # Environment variables (DB URL, secret key)
├── .gitignore
├── requirements.txt              # Python dependencies
├── run.bat                       # Windows launcher
├── README.md
├── docs/
│   ├── 01-technical.md
│   ├── 02-ui-ux.md
│   ├── 03-features.md
│   └── 04-database.md
├── venv/                         # Python virtual environment (not committed)
├── app.db                        # SQLite database file (not committed)
│
└── app/
    ├── __init__.py
    ├── main.py                   # App entry, middleware, error handlers
    │
    ├── core/
    │   ├── __init__.py
    │   ├── config.py             # Pydantic/env config
    │   ├── database.py           # Engine, SessionLocal, get_db()
    │   ├── security.py           # bcrypt hash/verify, session reader
    │   └── deps.py               # require_auth dependency
    │
    ├── models/
    │   ├── __init__.py           # Imports all models for Base metadata
    │   ├── user.py
    │   ├── account.py
    │   ├── category.py
    │   ├── transaction.py
    │   ├── transfer.py
    │   ├── budget.py
    │   ├── recurring.py
    │   ├── notification.py
    │   └── tag.py
    │
    ├── routers/
    │   ├── __init__.py
    │   ├── auth.py               # Login, register, logout
    │   ├── dashboard.py          # Aggregated dashboard data
    │   ├── incomes.py            # CRUD + balance update
    │   ├── expenses.py           # CRUD + balance update + budget alerts
    │   ├── accounts.py           # CRUD
    │   ├── transfers.py          # CRUD + dual balance update
    │   ├── budgets.py            # CRUD + progress display
    │   ├── categories.py         # CRUD
    │   ├── recurring.py          # CRUD + toggle active
    │   ├── notifications.py      # List, mark read
    │   └── profile.py            # View, update, change password
    │
    ├── services/
    │   ├── __init__.py
    │   ├── budget_service.py     # Budget summary + alert checking
    │   ├── notification_service.py
    │   ├── recurring_service.py  # Due transaction processor
    │   └── statistics_service.py # Aggregation queries for dashboard
    │
    ├── templates/
    │   ├── layouts/
    │   │   └── base.html         # RTL layout, sidebar, header, modals
    │   ├── auth/                 # login.html, register.html
    │   ├── dashboard/            # index.html (stats + 4 charts + 3 widgets)
    │   ├── incomes/              # list.html, _form.html
    │   ├── expenses/             # list.html, _form.html
    │   ├── accounts/             # list.html, _form.html
    │   ├── transfers/            # list.html, _form.html
    │   ├── budgets/              # list.html, _form.html
    │   ├── categories/           # list.html, _form.html
    │   ├── recurring/            # list.html, _form.html
    │   ├── notifications/        # list.html
    │   └── profile/              # index.html
    │
    └── static/
        ├── css/
        └── js/
```

---

## 3. Application Flow

### 3.1 Request Lifecycle

```
Browser Request
    │
    ▼
SessionMiddleware (outermost)
    │  - Decrypts signed session cookie
    │  - Populates request.scope["session"]
    ▼
auth_and_context_middleware
    │  - Reads request.session["user_id"]
    │  - Redirects to /auth/login if unauthenticated
    │  - Sets request.state.user_id
    │  - Queries unread notification count → request.state.unread_count
    ▼
Route Handler (sync function)
    │  - Executes business logic
    │  - Returns RedirectResponse or TemplateResponse
    ▼
SessionMiddleware wraps response
    │  - Signs session data into Set-Cookie header
    ▼
Response to Browser
```

### 3.2 Middleware Ordering

Middlewares are applied in **reverse order** (last added is executed first):

```python
1. auth_and_context_middleware  (@app.middleware - added first, inner)
2. SessionMiddleware            (app.add_middleware - added second, OUTER)
```

Execution: SessionMiddleware first → auth middleware second → route handler → response flows back.

---

## 4. Key Design Patterns

### 4.1 Dependency Injection Pattern

```python
# Standard route signature
@router.get("/")
def list_items(
    request: Request,
    db: Session = Depends(get_db),        # DB session
    user_id: int = Depends(require_auth), # Auth guard + user ID
):
    ...
```

### 4.2 Auth Guard Pattern

`app/core/deps.py` → `require_auth(request)`:
- Reads `request.state.user_id` (set by middleware)
- If missing → raises `HTTPException(302, headers={"Location": "/auth/login"})`
- Custom `@app.exception_handler(HTTPException)` catches 3xx status codes and returns a proper `RedirectResponse`

Important: If you add new routes that require auth, either:
- Use `Depends(require_auth)` in the route signature, OR
- Ensure the middleware doesn't treat the path as public

### 4.3 Public Paths (No Auth Required)

Defined in `app/main.py` → `auth_and_context_middleware`:
```python
public_paths = ["/auth/login", "/auth/register", "/"]
is_public = request.url.path in public_paths or request.url.path.startswith("/static")
```

Add paths here if new public routes are needed.

### 4.4 CRUD Route Pattern

Each resource follows this standard 6-route pattern:

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/resource/` | List all (with optional filters) |
| GET | `/resource/create` | Show creation form |
| POST | `/resource/create` | Process creation |
| GET | `/resource/{id}/edit` | Show edit form |
| POST | `/resource/{id}/edit` | Process update |
| POST | `/resource/{id}/delete` | Process deletion |

### 4.5 Template Pattern

All templates extend `layouts/base.html` and use Jinja2 blocks:

```html
{% extends "layouts/base.html" %}
{% block page_title %}Page Title{% endblock %}
{% block page_subtitle %}Subtitle text{% endblock %}
{% block content %}
    <!-- Page-specific content -->
{% endblock %}
```

### 4.6 Form Error Display Pattern

Errors are passed via template context as `error` variable:
```python
return templates.TemplateResponse("form.html", {
    "request": request, "error": "Error message text",
})
```

In template:
```html
{% if error %}
<div class="bg-red-50 text-red-600 text-sm p-3 rounded-xl flex items-center gap-2">
    <i data-lucide="alert-circle" class="w-4 h-4"></i><span>{{ error }}</span>
</div>
{% endif %}
```

---

## 5. Balance Update Logic

This is critical for data integrity. Rules:

| Action | Source Account | Effect |
|--------|---------------|--------|
| Create Income | Destination | `balance += amount` |
| Delete Income | Destination | `balance -= amount` |
| Create Expense | Source | `balance -= amount` |
| Delete Expense | Source | `balance += amount` |
| Create Transfer | From | `balance -= amount` |
| Create Transfer | To | `balance += amount` |

Note: There is no delete for transfers (simplification).

---

## 6. Template Context Variables

The base template depends on these `request.state` variables:

| Variable | Set By | Used For |
|----------|--------|----------|
| `request.state.user_id` | Middleware | Auth check, sidebar visibility |
| `request.state.unread_count` | Middleware | Notification badge count |

Available in ALL templates via `request.state.unread_count`.

---

## 7. Configuration

All configuration is in `app/core/config.py` / `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./app.db` | SQLite database path |
| `SECRET_KEY` | `default-secret-key...` | Session signing key (CHANGE IN PROD) |
| `SESSION_MAX_AGE` | 604800 (7 days) | Session cookie lifetime in seconds |

---

## 8. Extending the Application

### Add a new model:
1. Create `app/models/your_model.py` (inherit `Base`)
2. Import in `app/models/__init__.py`
3. Table auto-created on next startup via `Base.metadata.create_all()`

### Add a new router:
1. Create `app/routers/your_router.py` (APIRouter with prefix)
2. Import and `app.include_router()` in `app/main.py`
3. Create template directory `app/templates/your_router/`

### Add a new service:
1. Create `app/services/your_service.py`
2. Import and use in routers

### Modify an existing feature:
- **Data logic** → update the service file
- **Route/API** → update the router file
- **UI** → update the template file
- **Schema** → update the model file (may need migration for existing DB)
