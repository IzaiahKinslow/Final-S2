# Finance Tracker — Project Specification

**Version:** 2.0  
**Date:** 2026-05-10  
**Status:** Final (as built)

---

## 1. Project Overview

A desktop personal finance tracker built in Python using Tkinter and matplotlib. The application allows users to log income and expense transactions, visualize spending patterns through charts, set monthly budgets with live breach alerts, filter and search transaction history, edit any previously entered transaction, and export data to CSV. All data persists locally to a JSON file so the user maintains a running balance across sessions without needing to re-enter data each day.

---

## 2. Goals

- Dark, minimalist GUI that feels modern rather than like a default Tkinter app
- Live animated ticker bar showing financial stats (and budget alerts) at all times
- Full transaction lifecycle: add, view, edit, delete, search, filter, export
- Persistent local storage so data survives between app sessions
- Charts and trend analysis that update in real time as data changes
- Budget tracking with visual progress bars and breach notifications
- Scrollable layout that works on 13" laptop screens without clipping content

---

## 3. Technology Stack

| Layer | Choice | Notes |
|---|---|---|
| Language | Python 3.10+ | f-strings, `match` not used; type hints used where helpful |
| GUI framework | Tkinter + ttk | Standard library; no third-party GUI required |
| Charts | matplotlib (TkAgg backend) | `pip install matplotlib` |
| Data persistence | JSON via `json` module | Built-in; human-readable file |
| CSV export | `csv` module | Built-in |
| Validation | Custom helpers | `utils/validation.py` |

---

## 4. Application Layout

```
┌──────────────────────────────────────────────────────────────┐
│  Ticker bar — stats scroll LEFT                              │  ← always visible
│  Budget alert bar — alerts scroll RIGHT                      │
├──────────────────────────────────────────────────────────────┤
│  Input panel (collapsible):                                  │
│    Description | Amount | Date | Note | Category            │
│    [ ▲ ADD INCOME ]  [ ▼ ADD EXPENSE ]                       │
├──────────────────────────────────────────────────────────────┤
│  Metrics bar:  Balance | Income | Expenses | Count           │
│                                [ 💾 SAVE NOW ] [ ⬇ EXPORT ] │
├─────────────────┬────────────────────────────────────────────┤
│  ▲ Hide panel   │  (toggle strip)                           │
├─────────────────┼────────────────────────────────────────────┤
│  NAVIGATE       │                                            │
│  📈 Trends      │  Active page content (scrollable)          │
│  📋 Transactions│                                            │
│  🥧 Charts      │                                            │
│  🎯 Budget      │                                            │
│                 │                                            │
│  ─────────────  │                                            │
│  AUTO-SAVE      │                                            │
│  ✓ Saved 14:32  │                                            │
│  finance_data…  │                                            │
└─────────────────┴────────────────────────────────────────────┘
```

Window: opens at 92% of screen size, capped at 1060×740. Minimum: 720×480.

---

## 5. Data Model

### Transaction

```python
{
    "id":   int,    # unique identifier (Python id() at creation time)
    "type": str,    # "Income" or "Expense"
    "desc": str,    # description text
    "amt":  float,  # always positive
    "cat":  str,    # category name (see section 7)
    "date": str,    # ISO format: "YYYY-MM-DD"
    "note": str,    # optional; empty string if omitted
}
```

### Budget

```python
{
    "Food":     float | None,   # monthly limit in dollars, or None = no limit
    "Housing":  float | None,
    # ... one key per expense category
}
```

All transactions are held in a single in-memory list, sorted by date descending. Budgets are a flat dict.

---

## 6. Persistence — `utils/storage.py`

### File location

`finance_data.json` — same directory as `main.py`.

### File schema

```json
{
  "version": 1,
  "saved_at": "2026-05-10T14:32:05",
  "transactions": [ ... ],
  "budgets": { "Food": 300.0, "Housing": null }
}
```

### Save triggers

| Event | Auto-save? |
|---|---|
| Add transaction | ✓ |
| Delete transaction | ✓ |
| Edit transaction | ✓ |
| Save budgets | ✓ |
| Window close | ✓ |
| SAVE NOW button | ✓ (manual) |

### Load behaviour

- On startup, `storage_load()` is called before the UI is built so data is ready to populate all views immediately.
- If the file does not exist (first run), returns `([], {})` silently.
- If the file is present but malformed, shows an error dialog and starts with empty data.

---

## 7. Categories

| Category | Type | Color (hex) |
|---|---|---|
| Food | Expense | `#4ade80` (green) |
| Housing | Expense | `#60a5fa` (blue) |
| Transport | Expense | `#fbbf24` (amber) |
| Entertainment | Expense | `#f472b6` (pink) |
| Health | Expense | `#34d399` (teal) |
| Shopping | Expense | `#fb923c` (orange) |
| Utilities | Expense | `#a78bfa` (purple) |
| Salary | Income | `#4ade80` (dark green) |
| Other | Either | `#94a3b8` (gray) |

The same color is used consistently in: the category dropdown dot, transaction table rows, pie chart wedges, chart legends, and the ticker bar.

---

## 8. Feature Specifications

### 8.1 Animated Ticker Bar (`ui/ticker.py`)

Two-row canvas at the very top of the window. Height: 34px × 2 + 1px divider = 69px total.

**Top bar — scrolls LEFT at 1px/frame (~60fps)**

Live stats rebuilt on every data change:

| Stat | Color |
|---|---|
| Net balance (▲/▼) | Green if positive, red if negative |
| Total income | Green |
| Total expenses | Red |
| This-month income | Green |
| This-month expenses | Red |
| This-month net | Green/red |
| Month-over-month income % | Green if up, red if down |
| Month-over-month expenses % | Red if up, green if down |
| Top spending category | Category color |
| Average transaction amount | Secondary text |
| Transaction count | Blue |

**Bottom bar — scrolls RIGHT at 1px/frame, dark red background (`#110a0a`)**

| State | Content |
|---|---|
| No budgets set | Grey placeholder message |
| All within budget | Green "All categories within budget" confirmation |
| One or more over budget | Red: category name, amount spent, limit, overage, percentage |

### 8.2 Input Panel (`ui/input_panel.py`)

Always visible above the metrics bar (unless collapsed). Fields:

| Field | Type | Required | Validation |
|---|---|---|---|
| Description | Text entry | Yes | Non-empty |
| Amount | Number entry | Yes | Positive float |
| Date | Text entry | Yes | ISO format, not future |
| Note | Text entry | No | Any text |
| Category | Combobox (readonly) | Yes | One of 9 categories |

Buttons: **▲ ADD INCOME** (green), **▼ ADD EXPENSE** (red). Both call the same `add_transaction()` with the type pre-set. On success, all fields except Category are cleared and Date resets to today.

### 8.3 Metrics Bar

Four stat cards shown horizontally:

| Card | Value | Color |
|---|---|---|
| NET BALANCE | Total income − total expenses | Green if ≥ 0, red if < 0 |
| TOTAL INCOME | Sum of all income | Green |
| TOTAL EXPENSES | Sum of all expenses | Red |
| TRANSACTIONS | Count of all records | White |

Two action buttons on the right: **💾 SAVE NOW** and **⬇ EXPORT CSV**.

### 8.4 Collapsible Header

A thin toggle strip below the metrics bar. Clicking it (or pressing `H`) hides/shows the entire input + metrics section. The strip text changes between "▲ Hide input panel" and "▼ Show input panel".

### 8.5 Sidebar Navigation

Fixed-width (160px) left sidebar. Four nav items: Trends, Transactions, Charts, Budget. Active item highlighted in blue-bold. Hover state lightens text. Bottom of sidebar shows AUTO-SAVE status and file path.

### 8.6 Transactions Tab (`ui/transactions.py`)

**Filter bar:** Type dropdown, Category dropdown, Month text field (YYYY-MM), Search text field, Clear button, ⟳ Refresh button. Refresh flashes green on activation. Hint text reads "Double-click a row to edit".

**Category legend:** Horizontal strip below the filter bar showing all 9 categories as colored dot + label, split across two rows.

**Table columns:** Date | Type | Description | Category | Amount | ✏ | ✕

- ✏ single-click or row double-click opens the Edit dialog
- ✕ single-click deletes the row immediately (no confirmation)
- Alternating row background for readability
- Income rows colored green; expense rows colored red

**Budget alert banner:** Appears above the filter bar in red when any category exceeds its monthly limit. Lists each over-budget category and the overage amount.

**Edit dialog (`EditDialog`):** Modal `Toplevel` window. Fields: Type (radio buttons), Description, Amount, Category (combobox with live color dot preview), Date, Note. Buttons: ✓ Save Changes (blue), Cancel. Validates all fields before saving. Centers itself over the parent window.

### 8.7 Trends Tab (`ui/trends.py`)

**Controls bar:** Show checkboxes (Income, Expense, Net) and chart type radio buttons (Bar, Line, Area). All controls update charts immediately on change.

**Main chart — Monthly Income & Expense Trends (full width)**

| Chart type | Income | Expense | Net |
|---|---|---|---|
| Bar | Green bars | Red bars | Green/red bars by sign |
| Line | Green line + circles | Red line + squares | Dashed line, colored by sign per segment |
| Area | Green fill + line | Red fill + line | Blue dashed line + pos/neg fill |

**Net savings chart (full width, shorter)** — one bar per month, green if positive, red if negative, dollar value labeled on each bar.

### 8.8 Charts Tab (`ui/charts.py`)

Three charts, all scrollable:

**Income vs Expense by Month (bar chart, full width)**
- Grouped bars: green for income, red for expense
- Tkinter legend below: green rect = Income, red rect = Expense

**Expense by Category (doughnut chart, left half)**
- Each category shown in its assigned color
- Percentage labels inside wedges (only if slice ≥ 5%)
- Tkinter category legend below: 2 rows of 5 dots + labels showing all 9 categories

**Running Balance (line chart, right half)**
- Blue line = cumulative balance
- Green fill above zero, red fill below zero
- Tkinter legend below: blue rect, green rect, red rect

### 8.9 Budget Tab (`ui/budget.py`)

**Budget inputs:** Grid of expense categories (4 columns). Each has a label and number entry. Blank = no limit. SAVE BUDGETS button (blue).

**Progress bars:** One row per category that has a budget set. Shows: category name | progress bar | percentage | "$spent / $limit". Bar color: green < 80%, amber 80–99%, red ≥ 100%.

### 8.10 Scrollable Pages (`ui/scrollable.py`)

All four page tabs wrap their content in a `ScrollableFrame` — a Canvas + inner Frame + Scrollbar combination. Mouse wheel scrolling works on Windows (MouseWheel event), macOS (delta-based), and Linux (Button-4/5). The inner frame always stretches to full canvas width.

### 8.11 CSV Export (`utils/export.py`)

Opens a file save dialog. Exported columns: Date, Type, Category, Description, Amount, Note. Amount is positive for income, negative for expense (for easy Excel summation). Warns if no transactions exist.

---

## 9. Validation Rules (`utils/validation.py`)

| Input | Rule | Error shown |
|---|---|---|
| Description (add) | Non-empty | `showwarning` |
| Amount (add) | Positive float | `showwarning` / `showerror` |
| Date (add) | ISO format, not in future | `showwarning` |
| Description (edit) | Non-empty | `showwarning` in dialog |
| Amount (edit) | Positive float | `showerror` in dialog |
| Date (edit) | 10 chars, dashes at positions 4 and 7 | `showerror` in dialog |
| Type (edit) | Must be selected | `showwarning` in dialog |
| Budget input | Positive float or blank | `showerror` in Budget tab |
| Export with no data | Block export | `showwarning` |

---

## 10. Color Palette (Dark Theme)

| Token | Hex | Usage |
|---|---|---|
| `BG_DARK` | `#0d1117` | App background, sidebar |
| `BG_SURFACE` | `#161b22` | Cards, panels, filter bar |
| `BG_ELEVATED` | `#1c2128` | Input fields, alt rows, metric cards |
| `BORDER_COLOR` | `#30363d` | Dividers, field borders |
| `ACCENT_GREEN` | `#4ade80` | Income, positive balance, save status |
| `ACCENT_RED` | `#f87171` | Expense, negative balance, alerts |
| `ACCENT_BLUE` | `#60a5fa` | Active nav, edit button, save button |
| `TEXT_PRIMARY` | `#e6edf3` | Main readable text |
| `TEXT_SECONDARY` | `#8b949e` | Labels, column headers |
| `TEXT_MUTED` | `#484f58` | Section labels, hints, timestamps |

matplotlib charts use matching dark backgrounds (`#161b22` figure, `#1c2128` axes) with `#30363d` gridlines.

---

## 11. File Structure

```
expense_tracker/
├── main.py              ← entry point; keyboard shortcut bindings
├── tracker.py           ← FinanceTracker class: layout, callbacks, persistence wiring
├── constants.py         ← palette, fonts, categories, color map
├── README.md            ← user-facing documentation
├── specs.md             ← this document
├── finance_data.json    ← auto-generated on first save (not in zip)
├── ui/
│   ├── __init__.py
│   ├── ticker.py        ← double animated ticker bar
│   ├── input_panel.py   ← transaction entry form
│   ├── transactions.py  ← table, filters, edit dialog, legend
│   ├── charts.py        ← three matplotlib charts with legends
│   ├── trends.py        ← trend charts with toggleable series
│   ├── budget.py        ← budget inputs and progress bars
│   └── scrollable.py    ← reusable ScrollableFrame widget
└── utils/
    ├── __init__.py
    ├── storage.py       ← JSON save/load, schema versioning
    ├── export.py        ← CSV export with file dialog
    └── validation.py    ← input validation helpers
```

---

## 12. Out of Scope (v2)

- Multi-user / accounts
- Cloud sync or remote backup
- Recurring / scheduled transactions
- Receipt image attachments
- Dark/light mode toggle
- Currency conversion
- Undo/redo for deleted transactions
- Mobile or web interface

---

## 13. Acceptance Criteria

The application is complete when all of the following hold:

1. Launching the app loads all previously saved transactions and budgets with no user action required.
2. Adding a transaction immediately updates the ticker, metrics, table, and charts and auto-saves to disk.
3. Editing a transaction via the dialog updates every field correctly and auto-saves.
4. Deleting a transaction removes it from all views and auto-saves.
5. Filtering by type, category, month, and search text all work independently and in combination.
6. The Trends tab shows correct monthly aggregates and responds to chart type and series toggles.
7. The Charts tab shows correct doughnut, bar, and line charts, each with a readable Tkinter legend.
8. Setting budget limits and adding expenses shows accurate progress bars and budget alert banners.
9. The bottom ticker bar scrolls right showing correct breach data when any budget is exceeded.
10. Closing the window saves data; reopening the app restores the exact same state.
11. Exporting produces a correctly formatted CSV with all transactions.
12. The app opens and scrolls correctly on a 1280×800 laptop screen.
