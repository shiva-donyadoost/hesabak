# Features

> For AI agents: This document describes all application features, their business logic, and data flow. Use it to understand feature behavior before modifying.

---

## 1. Authentication

### Login
- **Route**: `GET/POST /auth/login`
- **Form fields**: username, password
- **Logic**: Verify username exists → verify bcrypt password → set `request.session["user_id"] = user.id` → redirect to `/dashboard`
- **Error**: Invalid credentials shown as form error

### Register
- **Route**: `GET/POST /auth/register`
- **Form fields**: name, username, password, confirm password
- **Logic**: Validate password match → check username uniqueness → hash password → create user → seed 10 default categories (6 expense + 4 income) → auto-login (set session) → redirect to `/dashboard`
- **Validation**: Username must be unique, password confirmation must match

### Logout
- **Route**: `GET /auth/logout`
- **Logic**: `request.session.clear()` → redirect to `/auth/login`

### Default Categories (seeded on registration)

| Expense | Income |
|---------|--------|
| خوراک (Food) | حقوق (Salary) |
| درمان (Healthcare) | فروش (Sales) |
| حمل و نقل (Transportation) | هدیه (Gift) |
| قبوض (Bills) | سرمایه‌گذاری (Investment) |
| تفریح (Entertainment) | |
| خرید (Shopping) | |

---

## 2. Dashboard

- **Route**: `GET /dashboard`
- **Template**: `dashboard/index.html`
- **Context** (from `statistics_service.py`):

| Context Variable | Source | Description |
|-----------------|--------|-------------|
| `total_balance` | account sum | Sum of all account balances |
| `total_income` | transaction sum | Sum of income-type transactions |
| `total_expense` | transaction sum | Sum of expense-type transactions |
| `today_expenses` | today filter | Sum of today's expenses |
| `transaction_count` | count | Total transaction count |
| `budget_consumption` | budget calc | Total spent / total budget % |
| `daily_totals` | 30-day aggregation | Daily income/expense arrays for trend chart |
| `category_breakdown` | category sum | Income/expense per category for bar chart |
| `expense_categories` | expense filter | Expense breakdown for pie chart |
| `income_categories` | income filter | Income breakdown for pie chart |
| `recent_transactions` | last 5 | Most recent transactions with category |
| `upcoming_recurring` | next 5 due | Recurring transactions sorted by next run |
| `budget_alerts` | threshold calc | Budgets exceeding 80/90/100% thresholds |

**Side effect**: Every dashboard load calls `recurring_service.process_due_recurring(db, user_id)` to auto-execute any overdue recurring transactions before computing stats.

---

## 3. Incomes

- **Routes**: `GET/POST /incomes`, `GET/POST /incomes/{id}/edit`, `POST /incomes/{id}/delete`
- **Fields**: name, amount, date, account_id, category_id (income type), description (optional)
- **Balance effect**: Create → adds to account balance. Delete → subtracts from account balance.
- **List**: Shows all income-type transactions with account, category, date, amount (green)

---

## 4. Expenses

- **Routes**: `GET/POST /expenses`, `GET/POST /expenses/{id}/edit`, `POST /expenses/{id}/delete`
- **Fields**: name, amount, date, account_id, category_id (expense type), description (optional)
- **Balance effect**: Create → subtracts from account balance. Delete → adds to account balance.
- **List**: Shows all expense-type transactions with account, category, date, amount (red)
- **Budget alerts**: On expense creation, if any budget exceeds 80%/90%/100%, create notification if one doesn't already exist for today

---

## 5. Accounts

- **Routes**: `GET/POST /accounts`, `GET/POST /accounts/{id}/edit`, `POST /accounts/{id}/delete`
- **Fields**: name, description (optional)
- **Note**: No initial balance field; accounts start at 0 and update as transactions are added/deleted
- **Delete**: Only if no transactions or transfers reference this account (checked via DB query)

---

## 6. Transfers

- **Routes**: `GET/POST /transfers`, `GET/POST /transfers/{id}/edit`
- **Fields**: name, amount, date, from_account_id, to_account_id (must differ), description (optional)
- **Balance effect**: Create → subtract from source, add to destination
- **Delete**: Not implemented (simplification; transfers persist forever)

---

## 7. Budgets

- **Routes**: `GET/POST /budgets`, `GET/POST /budgets/{id}/edit`, `POST /budgets/{id}/delete`
- **Fields**: name, amount (limit), category_id, start_date, end_date, description (optional)
- **Progress**: Computed as `spent / limit * 100` based on expense-type transactions for that category in the date range
- **Alerts** (in `budget_service.py`):
  - 80% threshold → "نزدیک به اتمام" (near limit)
  - 90% threshold → "نزدیک به اتمام" (near limit, higher urgency)
  - 100% threshold → "تخلف از بودجه" (budget exceeded)
  - Alerts are created as notifications; duplicates within the same day are suppressed
- **Dashboard widget**: Shows budgets sorted by consumption descending if consumption > 0

---

## 8. Categories

- **Routes**: `GET/POST /categories`, `GET/POST /categories/{id}/edit`, `POST /categories/{id}/delete`
- **Fields**: name, type (`income` or `expense`)
- **Delete**: Only if no transactions reference this category
- **Default**: 10 categories auto-created on registration (6 expense, 4 income)

---

## 9. Recurring Transactions

- **Routes**: `GET/POST /recurring`, `GET/POST /recurring/{id}/edit`, `POST /recurring/{id}/delete`
- **Fields**: name, amount, type (income/expense), category_id, account_id, interval_days, next_run (date), is_active, description (optional)
- **Auto-execution** (`recurring_service.py`):
  - `process_due_recurring(db, user_id)`: For all active recurring where `next_run <= today`:
    1. Create a Transaction record (type, category, account, amount)
    2. Update account balance (income → add, expense → subtract)
    3. Advance `next_run` by `interval_days`
    4. Create notification
  - Executed on every dashboard load
- **Upcoming widget**: Shows next 5 due recurring sorted by next_run

---

## 10. Notifications

- **Routes**: `GET /notifications`, `POST /notifications/{id}/mark-read`
- **Fields**: user_id, message, type (info/success/warning/error), is_read, created_at
- **Created by**:
  - Budget threshold alerts (budget_service)
  - Recurring execution (recurring_service)
  - (future: any system event)
- **Listing**: All notifications sorted by created_at DESC
- **Mark read**: POST marks is_read = True (via simple toggle)
- **Unread count**: Computed per-request in middleware for badge display
- **Note**: There's no mark-all-read; each notification marked individually

---

## 11. Profile

- **Route**: `GET/POST /profile`
- **Fields** (edit): name, username
- **Change password**: old_password, new_password, confirm_password
- **Logic**: Verify old_password → hash new_password → update user

---

## 12. Search

- **Modal**: Accessible via magnifying glass icon in header
- **Filters**: Text search + type filter (income/expense) + date range + account + category
- **Implementation**: Currently UI-only (modal template in base.html); search functionality to be wired to backend
- The modal is always present in the DOM but hidden (`hidden` class), shown/toggled via JavaScript

---

## 13. Statistics Service (`statistics_service.py`)

Provides all dashboard aggregation:

| Function | Returns | Description |
|----------|---------|-------------|
| `get_total_balance(db, user_id)` | int | Sum of all account balances |
| `get_total_income(db, user_id)` | int | Sum of income transactions |
| `get_total_expense(db, user_id)` | int | Sum of expense transactions |
| `get_today_expenses(db, user_id)` | int | Today's expense sum |
| `get_transaction_count(db, user_id)` | int | Count of all transactions |
| `get_budget_consumption(db, user_id)` | dict | Budget summary with consumption % |
| `get_daily_totals(db, user_id, days)` | list | Income/expense per recent day |
| `get_category_breakdown(db, user_id)` | dict | Income/expense per category name |
| `get_recent_transactions(db, user_id, limit)` | list | Last N transactions with category names |
| `get_upcoming_recurring(db, user_id, limit)` | list | Next N due recurring |
| `get_budget_alerts(db, user_id)` | list | Budgets exceeding thresholds |

---

## 14. Budget Service (`budget_service.py`)

| Function | Description |
|----------|-------------|
| `get_budget_summary(db, user_id)` | For each budget: spent, limit, consumption %. Includes category name. |
| `check_and_alert_budget(db, user_id)` | Check all budgets; create notifications for thresholds. Called on expense creation. |

Threshold logic:
- `spent / limit >= 0.8` AND `spent / limit < 0.9` → type: `warning`
- `spent / limit >= 0.9` AND `spent / limit < 1.0` → type: `warning` (stronger)
- `spent / limit >= 1.0` → type: `error`

---

## 15. Recurring Service (`recurring_service.py`)

| Function | Description |
|----------|-------------|
| `process_due_recurring(db, user_id)` | Find all active recurring with `next_run <= today`. For each: create transaction, update balance, advance next_run, create notification. |
| `get_upcoming(db, user_id, limit)` | Active recurring sorted by next_run, limited to N. |

---

## 16. Notification Service (`notification_service.py`)

| Function | Description |
|----------|-------------|
| `create_notification(db, user_id, message, type)` | Create new notification |
| `get_user_notifications(db, user_id)` | All notifications DESC |
| `get_unread_count(db, user_id)` | Count of unread notifications |
| `mark_as_read(db, notification_id)` | Set is_read = True |

---

## 17. Cross-Cutting Concerns

### 17.1 Data Integrity
- Account balances are updated manually (not computed on the fly) when transactions are created or deleted
- Transactions that are deleted restore the account balance to its previous state

### 17.2 Localization
- All user-facing text is in Persian (فارسی)
- All dates are Persian (Solar Hijri) via fallback (displayed as-is from date input)
- Number formatting: Persian numerals can be used for display

### 17.3 Error Handling
- Form errors shown as red alert boxes at top of form
- Server errors (500) caught by FastAPI; user redirected with error message
- Not-found (404) handled by Jinja2; returns simple error page
