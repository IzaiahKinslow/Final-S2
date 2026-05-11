"""Budget tab — dark theme, scrollable."""

import tkinter as tk
from tkinter import ttk, messagebox
from constants import (
    EXPENSE_CATEGORIES, BG_DARK, BG_SURFACE, BG_ELEVATED, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_MED, FONT_NORMAL, FONT_SMALL, current_month_str,
)
from ui.scrollable import ScrollableFrame


class BudgetTab(tk.Frame):
    def __init__(self, parent, on_save_callback, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        self._on_save = on_save_callback
        self._entries = {}
        self._build()

    def _build(self):
        # Scrollable wrapper
        self._sf = ScrollableFrame(self, bg=BG_DARK)
        self._sf.pack(fill="both", expand=True)
        inner = self._sf.inner

        # ── Limit inputs ─────────────────────────────────────────────
        top = tk.Frame(inner, bg=BG_SURFACE, padx=16, pady=12)
        top.pack(fill="x", padx=12, pady=(12, 6))

        tk.Label(top, text="MONTHLY BUDGET LIMITS", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").pack(fill="x", pady=(0, 10))

        grid = tk.Frame(top, bg=BG_SURFACE)
        grid.pack(fill="x")

        COLS = 4
        for i, cat in enumerate(EXPENSE_CATEGORIES):
            r, c = divmod(i, COLS)
            cell = tk.Frame(grid, bg=BG_SURFACE, padx=8)
            cell.grid(row=r, column=c, sticky="w", pady=4)

            tk.Label(cell, text=cat.upper(), font=("Helvetica", 8),
                     bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").pack(fill="x")

            entry = tk.Entry(cell, width=10, bg=BG_ELEVATED, fg=TEXT_PRIMARY,
                             insertbackground=TEXT_PRIMARY, relief="flat",
                             font=("Helvetica", 10), highlightthickness=1,
                             highlightbackground=BORDER_COLOR,
                             highlightcolor=ACCENT_GREEN)
            entry.pack()
            self._entries[cat] = entry

        tk.Button(top, text="SAVE BUDGETS",
                  font=("Helvetica", 10, "bold"),
                  bg=ACCENT_BLUE, fg="#0d1117",
                  activebackground="#3b82f6", activeforeground="#0d1117",
                  relief="flat", bd=0, padx=16, pady=7,
                  cursor="hand2", command=self._save,
                  ).pack(anchor="w", pady=(12, 0))

        # ── Progress section ──────────────────────────────────────────
        prog_label_frame = tk.Frame(inner, bg=BG_DARK)
        prog_label_frame.pack(fill="x", padx=12, pady=(8, 0))
        tk.Label(prog_label_frame, text="THIS MONTH'S SPENDING VS BUDGET",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_DARK, fg=TEXT_MUTED, anchor="w", pady=6).pack(fill="x")

        self._bars_frame = tk.Frame(inner, bg=BG_DARK)
        self._bars_frame.pack(fill="x", padx=12, pady=(0, 20))

        # Re-bind mousewheel after populating
        self._sf.rebind_children()

    def load_budgets(self, budgets):
        for cat, entry in self._entries.items():
            entry.delete(0, tk.END)
            if budgets.get(cat):
                entry.insert(0, str(budgets[cat]))

    def refresh(self, transactions, budgets):
        self._render_bars(transactions, budgets)
        self._sf.rebind_children()

    def _save(self):
        budgets = {}
        for cat, entry in self._entries.items():
            v = entry.get().strip()
            if v:
                try:
                    val = float(v)
                    if val <= 0:
                        raise ValueError
                    budgets[cat] = val
                except ValueError:
                    messagebox.showerror("Budget Error",
                        f"Invalid budget for {cat}. Enter a positive number or leave blank.")
                    return
            else:
                budgets[cat] = None
        self._on_save(budgets)

    def _render_bars(self, transactions, budgets):
        for w in self._bars_frame.winfo_children():
            w.destroy()

        active = {c: l for c, l in budgets.items() if l}
        if not active:
            tk.Label(self._bars_frame,
                     text="Set budget limits above to see progress.",
                     font=("Helvetica", 11), bg=BG_DARK, fg=TEXT_MUTED,
                     ).pack(pady=30)
            return

        cur = current_month_str()
        spent = {}
        for t in transactions:
            if t["type"] == "Expense" and t["date"].startswith(cur):
                spent[t["cat"]] = spent.get(t["cat"], 0) + t["amt"]

        BAR_W = 380
        for cat, limit in active.items():
            s   = spent.get(cat, 0)
            pct = min(s / limit * 100, 100)
            color = ACCENT_RED if pct >= 100 else ("#fbbf24" if pct >= 80 else ACCENT_GREEN)

            row = tk.Frame(self._bars_frame, bg=BG_DARK, pady=5)
            row.pack(fill="x", padx=4)

            tk.Label(row, text=cat, font=("Helvetica", 10),
                     bg=BG_DARK, fg=TEXT_PRIMARY, width=14, anchor="w").pack(side="left")

            track = tk.Canvas(row, height=12, width=BAR_W,
                               bg=BG_ELEVATED, highlightthickness=0)
            fill_w = max(4, int(BAR_W * pct / 100))
            track.create_rectangle(0, 0, fill_w, 12, fill=color, outline="")
            track.pack(side="left", padx=(6, 10))

            pct_fg = ACCENT_RED if pct >= 100 else TEXT_SECONDARY
            tk.Label(row, text=f"{pct:.0f}%", font=("Helvetica", 9, "bold"),
                     bg=BG_DARK, fg=pct_fg, width=5, anchor="e").pack(side="left")

            tk.Label(row, text=f"  ${s:,.2f} / ${limit:,.2f}",
                     font=("Helvetica", 9), bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")
