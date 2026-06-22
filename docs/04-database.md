# Database Schema

> For AI agents: This document describes all tables, columns, relationships, and constraints. Use it to understand data models before modifying or querying.

---

## 1. Conventions

- **Naming**: Snake case for models, tables, and columns
- **Primary key**: `id` (Integer, auto-increment, primary key) on every table
- **Timestamps**: `created_at` (DateTime, default=utcnow) on most tables
- **Foreign keys**: `user_id` on all user-scoped tables
- **Cascade deletes**: `CASCADE` for user-scoped tables (all deleted when user is deleted)
- **Nullability**: `nullable=False` unless explicitly noted

---

## 2. Entity Relationship Diagram

```
User (1) ──< Account (N)
User (1) ──< Category (N)
User (1) ──< Transaction (N)
User (1) ──< Transfer (N)
User (1) ──< Budget (N)
User (1) ──< RecurringTransaction (N)
User (1) ──< Notification (N)
User (1) ──< Tag (N)

Account (1) ──< Transaction (N)
Account (1) ──< Transfer (N) as from_account
Account (1) ──< Transfer (N) as to_account
Account (1) ──< RecurringTransaction (N)

Category (1) ──< Transaction (N)
Category (1) ──< Budget (N)
Category (1) ──< RecurringTransaction (N)

Transaction (N) >──< Tag (N)  [via TransactionTag]
```

---

## 3. Table Definitions

### 3.1 users

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| name | String(100) | NOT NULL | Full name (for avatar) |
| username | String(50) | NOT NULL, UNIQUE | Login identifier |
| hashed_password | String(255) | NOT NULL | bcrypt hash |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_users_username` (unique index on `username`)

---

### 3.2 accounts

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| name | String(100) | NOT NULL | e.g. "کیف پول", "بانک" |
| balance | Integer | NOT NULL, default=0 | Updated manually on transaction CRUD |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_accounts_user_id`
**Cascade**: DELETE CASCADE on user_id

---

### 3.3 categories

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| name | String(100) | NOT NULL | e.g. "خوراک", "حقوق" |
| type | String(10) | NOT NULL, check IN ('income','expense') | Determines transaction type |

**Indexes**: `ix_categories_user_id`
**Cascade**: DELETE CASCADE on user_id

---

### 3.4 transactions

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| account_id | Integer | FK → accounts.id, NOT NULL | |
| category_id | Integer | FK → categories.id, NOT NULL | |
| type | String(10) | NOT NULL, check IN ('income','expense') | |
| name | String(100) | NOT NULL | Description of transaction |
| amount | Integer | NOT NULL | Positive integer |
| date | Date | NOT NULL | Transaction date |
| description | String(255) | NULLABLE | Optional notes |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_transactions_user_id`, `ix_transactions_date`
**Cascade**: DELETE CASCADE on user_id, account_id, category_id

---

### 3.5 transfers

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| from_account_id | Integer | FK → accounts.id, NOT NULL | Source account |
| to_account_id | Integer | FK → accounts.id, NOT NULL | Destination account |
| name | String(100) | NOT NULL | Transfer description |
| amount | Integer | NOT NULL | Positive integer |
| date | Date | NOT NULL | Transfer date |
| description | String(255) | NULLABLE | Optional notes |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_transfers_user_id`
**Cascade**: DELETE CASCADE on user_id, from_account_id, to_account_id

---

### 3.6 budgets

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| category_id | Integer | FK → categories.id, NOT NULL | Budget for specific category |
| name | String(100) | NOT NULL | Budget name |
| amount | Integer | NOT NULL | Budget limit (positive) |
| start_date | Date | NOT NULL | Budget period start |
| end_date | Date | NOT NULL | Budget period end |
| description | String(255) | NULLABLE | Optional notes |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_budgets_user_id`
**Cascade**: DELETE CASCADE on user_id, category_id

---

### 3.7 recurring_transactions

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| account_id | Integer | FK → accounts.id, NOT NULL | |
| category_id | Integer | FK → categories.id, NOT NULL | |
| type | String(10) | NOT NULL, check IN ('income','expense') | |
| name | String(100) | NOT NULL | |
| amount | Integer | NOT NULL | Positive integer |
| interval_days | Integer | NOT NULL, default=30 | Days between executions |
| next_run | Date | NOT NULL | Next scheduled date |
| is_active | Boolean | NOT NULL, default=True | Toggle on/off |
| description | String(255) | NULLABLE | Optional notes |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_recurring_user_id`
**Cascade**: DELETE CASCADE on user_id, account_id, category_id

---

### 3.8 notifications

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| message | String(255) | NOT NULL | Notification text |
| type | String(20) | NOT NULL, default='info' | info, success, warning, error |
| is_read | Boolean | NOT NULL, default=False | Read/unread status |
| created_at | DateTime | NOT NULL, default=utcnow | |

**Indexes**: `ix_notifications_user_id`, `ix_notifications_is_read`
**Cascade**: DELETE CASCADE on user_id

---

### 3.9 tags

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| user_id | Integer | FK → users.id, NOT NULL | |
| name | String(50) | NOT NULL | Tag name |

**Indexes**: `ix_tags_user_id`, unique constraint on (user_id, name)
**Cascade**: DELETE CASCADE on user_id

---

### 3.10 transaction_tags (Many-to-Many)

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| transaction_id | Integer | FK → transactions.id, PK (composite) | |
| tag_id | Integer | FK → tags.id, PK (composite) | |

---

## 4. Relationship Summary

| Model | Relationship | Back Populates |
|-------|-------------|----------------|
| User | `accounts` → Account[] | `account.user` |
| User | `categories` → Category[] | `category.user` |
| User | `transactions` → Transaction[] | `transaction.user` |
| User | `transfers` → Transfer[] | `transfer.user` |
| User | `budgets` → Budget[] | `budget.user` |
| User | `recurring` → RecurringTransaction[] | `recurring.user` |
| User | `notifications` → Notification[] | `notification.user` |
| User | `tags` → Tag[] | `tag.user` |
| Account | `transactions` → Transaction[] | `transaction.account` |
| Account | `transfers_from` → Transfer[] | `transfer.from_account` |
| Account | `transfers_to` → Transfer[] | `transfer.to_account` |
| Account | `recurring` → RecurringTransaction[] | `recurring.account` |
| Category | `transactions` → Transaction[] | `transaction.category` |
| Category | `budgets` → Budget[] | `budget.category` |
| Category | `recurring` → RecurringTransaction[] | `recurring.category` |
| Transaction | `tags` → Tag[] (via TransactionTag) | `tag.transactions` (M2M) |

---

## 5. Key Query Patterns

### 5.1 Get current month income
```python
db.query(func.coalesce(func.sum(Transaction.amount), 0))
  .filter(Transaction.user_id == user_id)
  .filter(Transaction.type == 'income')
  .filter(extract('month', Transaction.date) == now.month)
  .filter(extract('year', Transaction.date) == now.year)
  .scalar()
```

### 5.2 Get account balance (manual tracking)
Balance is a column on `accounts` table, updated on each transaction/transfer create/delete. Not computed on the fly.

### 5.3 Get budget consumption for a category
```python
spent = db.query(func.coalesce(func.sum(Transaction.amount), 0))
  .filter(Transaction.user_id == user_id)
  .filter(Transaction.type == 'expense')
  .filter(Transaction.category_id == budget.category_id)
  .filter(Transaction.date >= budget.start_date)
  .filter(Transaction.date <= budget.end_date)
  .scalar()
consumption = spent / budget.amount * 100
```

### 5.4 Dashboard 30-day trend
```python
for i in range(30, -1, -1):
    day = today - timedelta(days=i)
    income = query income for day
    expense = query expense for day
    append to daily_totals
```

---

## 6. Cascade Rules

| Parent → Child | On Delete |
|----------------|-----------|
| user → all | CASCADE |
| account → transaction, transfer, recurring | CASCADE |
| category → transaction, budget, recurring | CASCADE |
| transaction → transaction_tag | CASCADE |
| tag → transaction_tag | CASCADE |

No ON UPDATE cascade (PKs are immutable auto-increment integers).

---

## 7. Constraints & Validations

| Table | Constraint | Implementation |
|-------|-----------|----------------|
| users | Unique username | `unique=True` in model + form validation |
| users | Password min length | 4 chars (validated in form) |
| categories | type must be income/expense | String field validated in form |
| transactions | type must be income/expense | String field validated in form |
| transactions | amount must be positive | HTML number min + backend validation |
| transfers | from != to | Validated in form backend |
| tags | name unique per user | `UniqueConstraint('user_id', 'name')` |
| transfers, accounts | Cannot delete account with references | Checked in router before delete |
| categories | Cannot delete category with transactions | Checked in router before delete |

---

## 8. Init / Seed Data

On app startup (`app/main.py`):
```python
Base.metadata.create_all(bind=engine)
```

On user registration:
```python
default_expense_categories = ["خوراک", "درمان", "حمل و نقل", "قبوض", "تفریح", "خرید"]
default_income_categories = ["حقوق", "فروش", "هدیه", "سرمایه‌گذاری"]
```
