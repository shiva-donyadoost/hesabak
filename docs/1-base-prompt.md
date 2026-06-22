 

# مشخصات نهایی پروژه

### تکنولوژی‌ها

* Backend: Python + FastAPI
* Template Engine: Jinja2
* Frontend: TailwindCSS
* Database: SQLite
* ORM: SQLAlchemy
* Authentication: Session Based
* Language: فارسی
* Layout: RTL
* Icons: Lucide Icons
* Charts: ApexCharts
* Theme: Modern SaaS UI

---

# صفحات سیستم

## احراز هویت

### ورود

* نام کاربری
* رمز عبور
* ورود

---

## داشبورد

### کارت‌های آماری

* درآمد امروز
* هزینه امروز
* درآمد ماه
* هزینه ماه
* موجودی کل
* بودجه باقی‌مانده

### نمودارها

* روند درآمد و هزینه
* هزینه بر اساس دسته‌بندی
* درآمد بر اساس دسته‌بندی
* وضعیت حساب‌ها

### ویجت‌ها

* آخرین تراکنش‌ها
* تراکنش‌های تکرارشونده نزدیک
* هشدار بودجه

---

## درآمدها

### لیست درآمد

* جستجو
* فیلتر تاریخ
* فیلتر دسته‌بندی

### ثبت درآمد

فیلدها:

* عنوان
* مبلغ
* تاریخ
* حساب مقصد
* دسته‌بندی
* توضیحات
* تگ

---

## هزینه‌ها

### لیست هزینه

### ثبت هزینه

فیلدها:

* عنوان
* مبلغ
* تاریخ
* حساب مبدا
* دسته‌بندی
* توضیحات
* تگ

---

## بودجه‌ها

برای هر دسته‌بندی:

مثال:

* خوراک: ۵ میلیون
* حمل و نقل: ۲ میلیون

---

نمایش:

* مصرف شده
* باقی مانده
* درصد مصرف

---

هشدار:

* 80٪ مصرف
* 90٪ مصرف
* عبور از بودجه

---

## حساب‌های مالی

### انواع حساب

* نقدی
* کارت بانکی
* حساب بانکی
* صندوق

---

### امکانات

* افزودن حساب
* ویرایش
* حذف
* مشاهده موجودی

---

## انتقال بین حساب‌ها

مثال:

* از کارت ملت
* به نقدی
* مبلغ

---

سیستم موجودی‌ها را خودکار بروزرسانی می‌کند.

---

## دسته‌بندی‌ها

### درآمد

* حقوق
* فروش
* هدیه
* سرمایه‌گذاری

---

### هزینه

* خوراک
* درمان
* حمل و نقل
* قبوض
* تفریح
* خرید

---

کاربر می‌تواند:

* افزودن
* ویرایش
* حذف

---

## تراکنش‌های تکرارشونده

مثال:

* اجاره خانه
* اینترنت
* آب
* برق

---

تنظیمات:

* روزانه
* هفتگی
* ماهانه
* سالانه

---

## اعلان‌ها

### هشدار بودجه

مثال:

> شما 85٪ بودجه خوراک را مصرف کرده‌اید.

---

### تراکنش تکرارشونده

مثال:

> پرداخت اینترنت فردا سررسید می‌شود.

---

## پروفایل

* نام
* نام کاربری
* تصویر پروفایل
* رمز عبور

---

# ساختار منو

```text
داشبورد

مدیریت مالی
├── درآمدها
├── هزینه‌ها
├── انتقال حساب

حساب‌ها
├── حساب‌های مالی

بودجه
├── بودجه‌ها

تنظیمات
├── دسته‌بندی‌ها
├── تراکنش‌های تکرارشونده
├── اعلان‌ها

پروفایل
```

---

# ساختار دیتابیس

## users

```sql
id
username
password_hash
full_name
avatar
created_at
```

---

## accounts

```sql
id
user_id
name
type
balance
created_at
```

---

## categories

```sql
id
user_id
name
type
income|expense
icon
color
```

---

## transactions

```sql
id
user_id
account_id
category_id

title
amount

type
income|expense

description

transaction_date

created_at
```

---

## budgets

```sql
id
user_id
category_id

month
year

amount
```

---

## recurring_transactions

```sql
id
user_id

title
amount

type

account_id
category_id

frequency

daily
weekly
monthly
yearly

next_run
active
```

---

## notifications

```sql
id
user_id

title
message

is_read

created_at
```

---

## tags

```sql
id
user_id
name
```

---

## transaction_tags

```sql
transaction_id
tag_id
```

---

# ساختار پروژه

```text
app/

├── main.py

├── core/
│   ├── config.py
│   ├── security.py
│   └── database.py

├── models/
│   ├── user.py
│   ├── account.py
│   ├── category.py
│   ├── transaction.py
│   ├── budget.py
│   ├── recurring.py
│   └── notification.py

├── routers/
│   ├── auth.py
│   ├── dashboard.py
│   ├── expenses.py
│   ├── incomes.py
│   ├── accounts.py
│   ├── budgets.py
│   ├── categories.py
│   ├── recurring.py
│   ├── notifications.py
│   └── profile.py

├── services/
│   ├── budget_service.py
│   ├── notification_service.py
│   ├── recurring_service.py
│   └── statistics_service.py

├── templates/
│   ├── layouts/
│   │   └── base.html
│   │
│   ├── auth/
│   ├── dashboard/
│   ├── expenses/
│   ├── incomes/
│   ├── accounts/
│   ├── budgets/
│   ├── categories/
│   ├── recurring/
│   ├── notifications/
│   └── profile/

├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── fonts/

└── utils/
```

---

## ویژگی‌های UI

* RTL کامل
* فونت Vazirmatn
* TailwindCSS
* Dark Sidebar
* Cards مدرن
* Glassmorphism Light Effects
* Responsive
* Mobile Friendly
* Search Command Bar
* Toast Notifications
* Modal Forms
* Data Tables
* ApexCharts

 


 ------


 1-create .gitignore and fill it up based on this project
2- create bat file to run server for this project(i want run the file and access web page via url)
3- create a comprehensive readme.md about this project 
4- i have `docs` folder, analyze project, then in chapters of technical, UI/UX, Features / Database    create `md` file so Ai agent can understand these sections without exploreing