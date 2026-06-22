# UI / UX Design

> For AI agents: This document describes visual design, layout, component structure, and interaction patterns. Use it to ensure UI changes remain consistent.

---

## 1. Design System

| Property | Value |
|----------|-------|
| Language | Persian (RTL) |
| Base Font | Vazirmatn (Google Fonts, variable wght 400-700) |
| CSS Framework | TailwindCSS 3.x (CDN) |
| Icons | Lucide via CDN (`<i data-lucide="...">`) |
| Charts | ApexCharts via CDN |
| Icon initialization | `lucide.createIcons()` called after DOM load on every page |

---

## 2. Layout Structure

```
┌─────────────────────────────────────────────┐
│  Top Header Bar (z-30)                      │
│  [logo] [search icon] [bell+count] [avatar] │
├────────┬────────────────────────────────────┤
│ Sidebar│  Main Content Area                 │
│ (w-64)  │  (overflow-y-auto, px-6)          │
│ z-20   │                                    │
│ fixed  │  ┌─ Page Title ──────────────────┐ │
│        │  │                                │ │
│ Home   │  │  [Heading + Subtitle]          │ │
│ Incomes│  │                                │ │
│ Exps.  │  │  Content (form / table / etc) │ │
│ Accs.  │  │                                │ │
│ Trans. │  └────────────────────────────────┘ │
│ Budgets│                                    │
│ Cats.  │                                    │
│ Rec.   │                                    │
│ Notif. │                                    │
│ Profile│                                    │
└────────┴────────────────────────────────────┘
```

- **Sidebar**: Fixed left (in RTL), dark background (`bg-slate-900`), width 256px, scrollable
- **Header**: Fixed top, right-padded for sidebar, contains search, notifications, user avatar
- **Content**: Pushes right (in RTL) by sidebar width, scrollable vertically

---

## 3. Color Palette

| Token | Hex | Usage |
|-------|-----|-------|
| Primary | `#6366f1` (indigo-500) | Buttons, links, active states |
| Primary hover | `#4f46e5` (indigo-600) | Button hover |
| Sidebar bg | `#0f172a` (slate-900) | Sidebar background |
| Sidebar hover | `#1e293b` (slate-800) | Sidebar item hover |
| Sidebar active | `#6366f1` (indigo-500) | Active menu item |
| Danger | `#ef4444` (red-500) | Delete buttons, errors |
| Success | `#22c55e` (green-500) | Income, positive amounts |
| Card bg | `white` | Main content cards |
| Page bg | `#f1f5f9` (slate-100) | Page background |

---

## 4. Component Patterns

### 4.1 Cards
```html
<div class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
    <!-- card content -->
</div>
```

### 4.2 Buttons

| Variant | Classes |
|---------|---------|
| Primary | `bg-indigo-500 hover:bg-indigo-600 text-white px-4 py-2 rounded-xl text-sm` |
| Danger | `bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-xl text-sm` |
| Danger outline | `bg-white border border-red-500 text-red-500 hover:bg-red-50 px-4 py-2 rounded-xl text-sm` |
| Secondary outline | `bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 px-4 py-2 rounded-xl text-sm` |
| Ghost (icon) | `p-2 rounded-xl hover:bg-slate-100 text-slate-500` |

### 4.3 Form Inputs
```html
<input type="text" class="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500" />
```

Select elements use the same styling. The form submit button is always indigo primary.

### 4.4 Forms

Standard pattern for forms:
- `_form.html` partial with `name`, `id` fields + any resource-specific fields
- Errors displayed at top of form in red alert box
- "ذخیره" (Save) submit button
- "انصراف" (Cancel) link back to list page

### 4.5 Tables / Lists

Standard list page includes:
1. Page title + subtitle (with "افزودن" button top-right)
2. Responsive table with alternating zebra striping (`bg-slate-50`)
3. Action buttons per row: ویرایش (edit), حذف (delete)
4. Delete confirmation via onclick `return confirm('آیا اطمینان دارید؟')`
5. "موردی یافت نشد" message when empty

### 4.6 Notifications Badge

Bell icon in header always shows unread count:
```html
{% if request.state.unread_count > 0 %}
<span class="absolute -top-1 -left-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">{{ request.state.unread_count }}</span>
{% endif %}
```

### 4.7 Search Modal

Triggered by magnifying glass icon in header. An overlay modal with a search input and filter dropdowns (type, date range, account, category). Modal can be toggled via JavaScript.

---

## 5. Dashboard Layout

```
┌──────────────────────────────────────────────┐
│  6 Stat Cards (3×2 grid)                     │
│  ┌──────┐ ┌──────┐ ┌──────┐                 │
│  │ Bal. │ │ Inc. │ │ Exp. │                 │
│  └──────┘ └──────┘ └──────┘                 │
│  ┌──────┐ ┌──────┐ ┌──────┐                 │
│  │ Today│ │Trans.│ │Budgt│                 │
│  └──────┘ └──────┘ └──────┘                 │
├──────────────────────────────────────────────┤
│  Charts (2×2 grid)                           │
│  ┌─────────────────┐ ┌─────────────────┐    │
│  │ Line: 30-day    │ │ Bar: Income/Exp │    │
│  │ trend           │ │ by category     │    │
│  └─────────────────┘ └─────────────────┘    │
│  ┌─────────────────┐ ┌─────────────────┐    │
│  │ Pie: Expense    │ │ Pie: Income     │    │
│  │ distribution    │ │ distribution    │    │
│  └─────────────────┘ └─────────────────┘    │
├──────────────────────────────────────────────┤
│  Widgets (3 columns)                         │
│  ┌────────────┐ ┌────────────┐ ┌───────────┐│
│  │ Recent     │ │ Upcoming   │ │ Budget    ││
│  │ Transactions│ │ Recurring  │ │ Alerts    ││
│  └────────────┘ └────────────┘ └───────────┘│
└──────────────────────────────────────────────┘
```

6 Stat cards show: موجودی کل (total balance), مجموع درآمدها (total income), مجموع هزینه‌ها (total expenses), هزینه‌های امروز (today's expenses), تعداد تراکنش‌ها (transaction count), بودجه مصرف شده (budget consumption).

4 ApexCharts:
1. **Trend line** (area): last 30 days income vs expense
2. **Category bar**: income vs expense per category
3. **Expense pie**: distribution by category
4. **Income pie**: distribution by category

3 Widgets:
1. Recent transactions (last 5, with type icon + color)
2. Upcoming recurring (next 5 due)
3. Budget alerts (budgets exceeding thresholds)

---

## 6. Responsive Behavior

While the app is designed for desktop primarily:
- Sidebar collapses on smaller screens (can be extended with hamburger menu)
- Tables become horizontally scrollable on overflow

---

## 7. Toast / Notification Messages

The base template includes a toast container (`#toast-container`) fixed bottom-left. Toasts are created via JavaScript:
```javascript
function showToast(message, type = 'success')
```
Types: `success` (green), `error` (red), `info` (blue).
Toasts auto-dismiss after 3 seconds.

---

## 8. Menu Items (Sidebar)

Ordered list:
1. خانه (Home) → `/dashboard`
2. درآمدها (Incomes) → `/incomes`
3. هزینه‌ها (Expenses) → `/expenses`
4. حساب‌ها (Accounts) → `/accounts`
5. انتقال وجه (Transfers) → `/transfers`
6. بودجه (Budgets) → `/budgets`
7. دسته‌بندی (Categories) → `/categories`
8. تراکنش‌های دوره‌ای (Recurring) → `/recurring`
9. اعلان‌ها (Notifications) → `/notifications`
10. پروفایل (Profile) → `/profile`

Active state: menu item whose `href` matches `request.url.path`.

---

## 9. Avatar Display

User avatar is always the **first two characters** of the user's name, displayed in a colored circle (`w-9 h-9 rounded-full bg-indigo-500 text-white flex items-center justify-center text-sm font-bold`).

---

## 10. Form Field Conventions

| Field | Type | Notes |
|-------|------|-------|
| `name` | text | Max 100 chars |
| `description` | textarea | Optional, max 255 chars |
| `amount` | number | Step 1000, always positive |
| `type` | select | `income` or `expense` (for categories) |
| `date` | date | Defaults to today |
| `account_id` | select | Linked to accounts |
| `category_id` | select | Linked to categories |
| `is_active` | checkbox | Default checked (for recurring) |
| `interval_days` | number | For recurring, default 30 |
| `destination_account_id` | select | For transfers |
| `from_account_id` | select | For transfers |
| `old_password`, `new_password` | password | For profile change |
