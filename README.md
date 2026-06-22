# مدیریت مالی شخصی | Personal Finance Manager

A comprehensive personal finance management web application built with Python FastAPI, SQLAlchemy, and TailwindCSS. Features full RTL Persian language support, real-time charts, budget alerts, recurring transactions, and multi-account management.

---

## Screenshots

| Dashboard | Transactions | Budgets |
|-----------|-------------|---------|
| Stats cards, 4 charts, widgets | Search, filter, CRUD | Progress bars, alerts |

---

## Features

### Core Financial Management
- Track **income** and **expenses** with categories and tags
- **Multi-account** management (cash, card, bank, fund)
- **Transfer** money between accounts with automatic balance updates
- **Search & filter** transactions by date range and category

### Budgeting
- Monthly budgets per expense category
- Visual **progress bars** with color-coded warnings
- Auto-generated **alerts** at 80%, 90%, and 100% consumption
- Remaining budget calculation on dashboard

### Recurring Transactions
- Support for daily, weekly, monthly, and yearly frequencies
- **Auto-execution** on dashboard load
- Automatic transaction creation + notification on due date

### Dashboard Analytics
- **6 stats cards**: today income/expense, month income/expense, total balance, remaining budget
- **4 ApexCharts**: income/expense trend line, expense by category donut, income by category donut, account balances bar
- **3 widgets**: recent transactions, upcoming recurring, budget alerts

### User Management
- Session-based authentication (signed cookies)
- Registration with default categories auto-created
- Profile editing and password change
- Initials-based avatars (CSS-generated)

### Notifications
- Budget threshold alerts
- Recurring transaction reminders
- Read/unread tracking with badge counter

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+ / FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite |
| Templates | Jinja2 |
| Frontend | TailwindCSS (CDN) |
| Icons | Lucide |
| Charts | ApexCharts |
| Auth | Session-based (signed cookies) |
| Font | Vazirmatn (Google Fonts) |

---

## Project Structure

```
app/
├── main.py                  # FastAPI app, middleware, routes
├── core/
│   ├── config.py            # Environment config
│   ├── database.py          # SQLAlchemy engine & session
│   ├── security.py          # Password hashing, session utils
│   └── deps.py              # Auth dependency
├── models/                  # SQLAlchemy models (10)
│   ├── user.py, account.py, category.py
│   ├── transaction.py, transfer.py, budget.py
│   ├── recurring.py, notification.py, tag.py
├── routers/                 # Route handlers (11)
│   ├── auth.py, dashboard.py
│   ├── incomes.py, expenses.py, transfers.py
│   ├── accounts.py, categories.py
│   ├── budgets.py, recurring.py
│   ├── notifications.py, profile.py
├── services/                # Business logic (4)
│   ├── budget_service.py
│   ├── notification_service.py
│   ├── recurring_service.py
│   └── statistics_service.py
├── templates/               # Jinja2 templates
│   ├── layouts/base.html    # RTL layout with sidebar
│   ├── auth/, dashboard/
│   ├── incomes/, expenses/
│   ├── accounts/, transfers/
│   ├── budgets/, categories/
│   ├── recurring/, notifications/
│   └── profile/
├── static/
│   ├── css/                 # TailwindCSS build
│   └── js/                  # App scripts
└── utils/
```

---

## Quick Start

### Prerequisites
- Python 3.11 or higher
- Windows (for `.bat` launcher) or any OS (manual launch)

### Run (Windows)

```powershell
run.bat
```

This will activate the virtual environment, install dependencies if needed, start the server, and open your browser.

### Run (Manual)

```bash
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open **http://localhost:8000** in your browser.

### First-Time Setup

1. Register a new account
2. Default income/expense categories are created automatically
3. Create accounts (cash, cards, bank accounts)
4. Start recording incomes and expenses

---

## API Routes

| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/auth/login` | Login page & action |
| GET/POST | `/auth/register` | Registration page & action |
| GET | `/auth/logout` | Logout |
| GET | `/dashboard` | Dashboard with stats & charts |
| GET/POST | `/incomes/` | List & create incomes |
| POST | `/incomes/{id}/delete` | Delete income |
| GET/POST | `/expenses/` | List & create expenses |
| POST | `/expenses/{id}/delete` | Delete expense |
| GET/POST | `/accounts/` | List & create accounts |
| GET/POST | `/accounts/{id}/edit` | Edit account |
| POST | `/accounts/{id}/delete` | Delete account |
| GET/POST | `/transfers/` | List & create transfers |
| GET/POST | `/budgets/` | List & create budgets |
| POST | `/budgets/{id}/delete` | Delete budget |
| GET/POST | `/categories/` | List & create categories |
| GET/POST | `/categories/{id}/edit` | Edit category |
| POST | `/categories/{id}/delete` | Delete category |
| GET/POST | `/recurring/` | List & create recurring |
| POST | `/recurring/{id}/toggle` | Enable/disable recurring |
| POST | `/recurring/{id}/delete` | Delete recurring |
| GET | `/notifications/` | Notification list |
| POST | `/notifications/{id}/read` | Mark as read |
| POST | `/notifications/read-all` | Mark all as read |
| GET/POST | `/profile/` | View & update profile |
| POST | `/profile/change-password` | Change password |

---

## Database Schema

The app uses 10 tables: `users`, `accounts`, `categories`, `transactions`, `transfers`, `budgets`, `recurring_transactions`, `notifications`, `tags`, `transaction_tags`. Full schema details in `docs/`.

---

## License

MIT
