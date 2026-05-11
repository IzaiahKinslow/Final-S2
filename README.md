# Finance Tracker

A dark-themed desktop personal finance tracker built in Python with Tkinter. Track income and expenses, visualize spending trends, set monthly budgets, and keep a persistent running balance — all locally, with no internet connection or account required.

---

## Features

- **Animated ticker bar** — two scrolling bars at the top of the app:
  - Top bar scrolls left with live financial stats (balance, income, expenses, MoM changes, top category)
  - Bottom bar scrolls right with budget breach alerts for the current month
- **Transaction management** — add, edit, delete, and search transactions with full field editing via a double-click modal dialog
- **Category system** — 9 built-in categories (Food, Housing, Transport, Entertainment, Health, Shopping, Utilities, Salary, Other), each with a consistent color used across all charts and legends
- **Trends tab** — monthly income/expense trend charts with toggleable series (Income, Expense, Net) and three chart types (Bar, Line, Area), plus a monthly net savings bar chart
- **Charts tab** — income vs expense bar chart, expense-by-category doughnut chart, and running balance line chart — all with Tkinter color legends
- **Budget tab** — set monthly spending limits per expense category; progress bars turn amber at 80% and red when exceeded
- **Local persistence** — all data auto-saves to `finance_data.json` in the app folder on every change and on close; loads automatically on next launch
- **CSV export** — export all transactions to a spreadsheet-ready CSV file
- **Collapsible input panel** — hide the form and metrics bar to give charts more vertical space (click the toggle strip or press `H`)
- **Scrollable pages** — every tab scrolls vertically so all content is reachable on small/laptop screens
- **Screen-aware sizing** — window opens at 92% of screen size, minimum 720×480

---

## Requirements

| Requirement | Version |
|---|---|
| Python | 3.10 or newer |
| matplotlib | Any recent version |
| Tkinter | Included with Python |

Tkinter ships with the standard Python installer on Windows and macOS. On Linux you may need to install it separately:

```bash
# Debian / Ubuntu
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter
```

---

## Installation

### 1. Download and extract

Unzip `Final S2.zip` to a folder of your choice.

```
expense_tracker/
├── main.py
├── tracker.py
├── constants.py
├── README.md
├── specs.md
├── ui/
│   ├── budget.py
│   ├── charts.py
│   ├── input_panel.py
│   ├── scrollable.py
│   ├── ticker.py
│   ├── transactions.py
│   └── trends.py
└── utils/
    ├── export.py
    ├── storage.py
    └── validation.py
```

### 2. Install matplotlib

```bash
pip install matplotlib
```

### 3. Run the app

```bash
cd expense_tracker
python main.py
```

The app window opens immediately. No configuration needed.

---

## Usage

### Adding a transaction

Fill in the **Description**, **Amount**, **Date**, **Note** (optional), and **Category** fields in the input panel at the top, then click **▲ ADD INCOME** or **▼ ADD EXPENSE**.

### Editing a transaction

In the **Transactions** tab, either:
- **Double-click** any row, or
- **Click the ✏ icon** in the edit column

The edit dialog lets you change every field including the transaction type (Income ↔ Expense), amount, category, date, and note.

### Setting budgets

Open the **Budget** tab, enter a monthly dollar limit for any expense category, and click **SAVE BUDGETS**. Progress bars appear showing how much of each budget you have used this month. The bottom ticker bar highlights any categories that are over budget.

### Viewing trends

The **Trends** tab shows monthly income and expense data. Use the checkboxes to toggle Income, Expense, and Net series, and the radio buttons to switch between Bar, Line, and Area chart styles.

### Exporting data

Click **⬇ EXPORT CSV** in the metrics bar to save all transactions to a `.csv` file you can open in Excel or Google Sheets.

---

## Data storage

All data is saved automatically to **`finance_data.json`** in the `expense_tracker/` folder every time you:

- Add a transaction
- Delete a transaction
- Edit a transaction
- Save budget limits
- Close the application

The file is plain JSON and can be backed up, copied to another machine, or opened in a text editor. Do not edit it manually while the app is running.

The sidebar shows the timestamp of the last successful save. You can also trigger a manual save at any time by clicking **💾 SAVE NOW** in the metrics bar.

### finance_data.json schema

```json
{
  "version": 1,
  "saved_at": "2026-05-10T14:32:05",
  "transactions": [
    {
      "id": 1234567890,
      "type": "Income",
      "desc": "May salary",
      "amt": 3500.00,
      "cat": "Salary",
      "date": "2026-05-01",
      "note": ""
    }
  ],
  "budgets": {
    "Food": 300.0,
    "Housing": 1200.0,
    "Transport": null
  }
}
```

`null` budget values mean no limit is set for that category.

---

## Keyboard shortcuts

| Key | Action |
|---|---|
| `H` | Toggle the input panel and metrics bar |

---

## Category colours

| Category | Colour |
|---|---|
| Food | Green |
| Housing | Blue |
| Transport | Amber |
| Entertainment | Pink |
| Health | Teal |
| Shopping | Orange |
| Utilities | Purple |
| Salary | Dark green |
| Other | Gray |

---

## Troubleshooting

**The window is too small / content is cut off**
Use the scroll wheel inside any tab to scroll. Press `H` to collapse the input panel and give charts more space.

**Charts are blank**
matplotlib may not be installed. Run `pip install matplotlib` and restart the app.

**`finance_data.json` is missing**
The file is created automatically on the first transaction. If you have not added any transactions yet, the file does not exist yet — this is normal.

**Data did not load on startup**
If the JSON file is corrupt (e.g. manually edited incorrectly), the app will show an error dialog and start with empty data. Your original file is left untouched so you can recover it.

---

## License

This project is provided as-is for personal use.
