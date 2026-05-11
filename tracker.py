"""Main FinanceTracker — dark minimalist UI with sidebar, ticker, scroll, and local persistence."""

import tkinter as tk
from tkinter import messagebox
import datetime

from constants import (
    BG_DARK, BG_SURFACE, BG_ELEVATED, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_TITLE, FONT_LARGE, FONT_MED, FONT_NORMAL, FONT_SMALL,
)
from ui.ticker       import TickerBar
from ui.input_panel  import InputPanel
from ui.transactions import TransactionsTab
from ui.charts       import ChartsTab
from ui.budget       import BudgetTab
from ui.trends       import TrendsTab
from utils.export    import export_to_csv
from utils.storage   import save as storage_save, load as storage_load, data_file_path


NAV_ITEMS = [
    ("trends",       "📈  Trends"),
    ("transactions", "📋  Transactions"),
    ("charts",       "🥧  Charts"),
    ("budget",       "🎯  Budget"),
]

SIDEBAR_W = 160


class FinanceTracker:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Finance Tracker")

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        win_w = min(1060, int(sw * 0.92))
        win_h = min(740,  int(sh * 0.88))
        self.root.geometry(f"{win_w}x{win_h}")
        self.root.minsize(720, 480)
        self.root.configure(bg=BG_DARK)

        self._transactions: list = []
        self._budgets: dict      = {}
        self._active_page        = "trends"
        self._header_collapsed   = False
        self._last_saved         = None   # ISO string or None

        # ── Load saved data before building UI ────────────────────────
        self._load_data()

        self._build()
        self._switch_page("trends")
        self._refresh_all()

        # Save on window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Persistence ────────────────────────────────────────────────────────

    def _load_data(self):
        """Load transactions and budgets from disk (silently on first run)."""
        try:
            self._transactions, self._budgets = storage_load()
            self._transactions.sort(key=lambda t: t["date"], reverse=True)
        except Exception as exc:
            messagebox.showerror(
                "Load Error",
                f"Could not load saved data:\n{exc}\n\nStarting with empty data.",
            )
            self._transactions, self._budgets = [], {}

    def _save_data(self):
        """Persist everything to disk and update the sidebar timestamp."""
        try:
            self._last_saved = storage_save(self._transactions, self._budgets)
            self._update_save_indicator()
        except Exception as exc:
            messagebox.showerror("Save Error",
                                 f"Could not save data:\n{exc}")

    def _on_close(self):
        """Save before quitting."""
        self._save_data()
        self.root.destroy()

    # ── Build ──────────────────────────────────────────────────────────────

    def _build(self):
        # Ticker
        self._ticker = TickerBar(self.root)
        self._ticker.pack(fill="x", side="top")

        # Collapsible header
        self._header_frame = tk.Frame(self.root, bg=BG_DARK)
        self._header_frame.pack(fill="x", side="top")

        self._input_panel = InputPanel(self._header_frame,
                                       on_add_callback=self._on_add)
        self._input_panel.pack(fill="x")

        tk.Frame(self._header_frame, bg=BORDER_COLOR, height=1).pack(fill="x")

        self._metrics_bar = tk.Frame(self._header_frame, bg=BG_SURFACE, pady=8)
        self._metrics_bar.pack(fill="x")
        self._build_metrics(self._metrics_bar)

        tk.Frame(self._header_frame, bg=BORDER_COLOR, height=1).pack(fill="x")

        # Collapse toggle
        toggle_strip = tk.Frame(self.root, bg=BG_ELEVATED, cursor="hand2")
        toggle_strip.pack(fill="x", side="top")
        self._toggle_lbl = tk.Label(
            toggle_strip, text="▲  Hide input panel",
            font=("Helvetica", 8),
            bg=BG_ELEVATED, fg=TEXT_MUTED,
            pady=3, cursor="hand2",
        )
        self._toggle_lbl.pack()
        toggle_strip.bind("<Button-1>", lambda e: self._toggle_header())
        self._toggle_lbl.bind("<Button-1>", lambda e: self._toggle_header())

        tk.Frame(self.root, bg=BORDER_COLOR, height=1).pack(fill="x", side="top")

        # Body
        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(fill="both", expand=True, side="top")

        self._sidebar = self._build_sidebar(body)
        self._sidebar.pack(side="left", fill="y")

        tk.Frame(body, bg=BORDER_COLOR, width=1).pack(side="left", fill="y")

        self._content = tk.Frame(body, bg=BG_DARK)
        self._content.pack(side="left", fill="both", expand=True)

        self._trends_tab = TrendsTab(self._content, bg=BG_DARK)
        self._tx_tab     = TransactionsTab(
            self._content,
            on_delete_callback=self._on_delete,
            on_edit_callback=self._on_edit_transaction,
            bg=BG_DARK,
        )
        self._charts_tab = ChartsTab(self._content, bg=BG_DARK)
        self._budget_tab = BudgetTab(self._content,
                                     on_save_callback=self._on_save_budgets,
                                     bg=BG_DARK)

        self._pages = {
            "trends":       self._trends_tab,
            "transactions": self._tx_tab,
            "charts":       self._charts_tab,
            "budget":       self._budget_tab,
        }

    def _build_metrics(self, parent):
        self._m_balance = tk.StringVar(value="$0.00")
        self._m_income  = tk.StringVar(value="$0.00")
        self._m_expense = tk.StringVar(value="$0.00")
        self._m_count   = tk.StringVar(value="0")

        cards = [
            ("NET BALANCE",    self._m_balance, "balance"),
            ("TOTAL INCOME",   self._m_income,  "income"),
            ("TOTAL EXPENSES", self._m_expense, "expense"),
            ("TRANSACTIONS",   self._m_count,   "count"),
        ]

        self._balance_lbl = None

        for i, (title, var, kind) in enumerate(cards):
            card = tk.Frame(parent, bg=BG_ELEVATED, padx=16, pady=6)
            card.pack(side="left", padx=(10 if i == 0 else 0, 6))

            tk.Label(card, text=title, font=("Helvetica", 7, "bold"),
                     bg=BG_ELEVATED, fg=TEXT_MUTED).pack(anchor="w")
            fg = (ACCENT_GREEN if kind == "income"
                  else ACCENT_RED if kind == "expense"
                  else TEXT_PRIMARY)
            lbl = tk.Label(card, textvariable=var,
                           font=("Helvetica", 14, "bold"),
                           bg=BG_ELEVATED, fg=fg)
            lbl.pack(anchor="w")
            if kind == "balance":
                self._balance_lbl = lbl

        tk.Button(parent, text="⬇  EXPORT CSV",
                  font=("Helvetica", 8, "bold"),
                  bg=BG_ELEVATED, fg=TEXT_SECONDARY,
                  activebackground=BORDER_COLOR, activeforeground=TEXT_PRIMARY,
                  relief="flat", bd=0, padx=12, pady=6,
                  cursor="hand2",
                  command=lambda: export_to_csv(self._transactions),
                  ).pack(side="right", padx=10)

        # Manual save button next to export
        tk.Button(parent, text="💾  SAVE NOW",
                  font=("Helvetica", 8, "bold"),
                  bg=BG_ELEVATED, fg=ACCENT_BLUE,
                  activebackground=BORDER_COLOR, activeforeground=TEXT_PRIMARY,
                  relief="flat", bd=0, padx=12, pady=6,
                  cursor="hand2",
                  command=self._manual_save,
                  ).pack(side="right", padx=(0, 4))

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=BG_DARK, width=SIDEBAR_W)
        sb.pack_propagate(False)

        tk.Label(sb, text="NAVIGATE", font=("Helvetica", 7, "bold"),
                 bg=BG_DARK, fg=TEXT_MUTED, pady=12).pack(fill="x", padx=14)

        self._nav_btns: dict[str, tk.Label] = {}

        for key, label in NAV_ITEMS:
            btn = tk.Label(sb, text=label,
                           font=("Helvetica", 10),
                           bg=BG_DARK, fg=TEXT_SECONDARY,
                           anchor="w", padx=16, pady=9,
                           cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>",    lambda e, b=btn: b.config(fg=TEXT_PRIMARY))
            btn.bind("<Leave>",    lambda e, b=btn, k=key: b.config(
                fg=TEXT_PRIMARY if k == self._active_page else TEXT_SECONDARY))
            btn.bind("<Button-1>", lambda e, k=key: self._switch_page(k))
            self._nav_btns[key] = btn

        # ── Save status block at bottom of sidebar ────────────────────
        tk.Frame(sb, bg=BORDER_COLOR, height=1).pack(fill="x", side="bottom", pady=(0, 0))

        save_block = tk.Frame(sb, bg=BG_ELEVATED, padx=10, pady=8)
        save_block.pack(side="bottom", fill="x")

        tk.Label(save_block, text="AUTO-SAVE",
                 font=("Helvetica", 7, "bold"),
                 bg=BG_ELEVATED, fg=TEXT_MUTED,
                 anchor="w").pack(fill="x")

        self._save_status_var = tk.StringVar(value="Not saved yet")
        self._save_status_lbl = tk.Label(
            save_block,
            textvariable=self._save_status_var,
            font=("Helvetica", 7),
            bg=BG_ELEVATED, fg=ACCENT_GREEN,
            anchor="w", wraplength=130, justify="left",
        )
        self._save_status_lbl.pack(fill="x", pady=(2, 4))

        # Show where the file lives
        path_str = str(data_file_path())
        short    = (path_str[:18] + "…" + path_str[-14:]
                    if len(path_str) > 34 else path_str)
        tk.Label(save_block, text=short,
                 font=("Helvetica", 6),
                 bg=BG_ELEVATED, fg=TEXT_MUTED,
                 anchor="w", wraplength=140, justify="left",
                 cursor="hand2").pack(fill="x")

        tk.Label(sb, text="Press H to\ntoggle panel",
                 font=("Helvetica", 7), bg=BG_DARK, fg=TEXT_MUTED,
                 justify="center").pack(side="bottom", pady=8)

        # Initialise indicator from disk timestamp if available
        self._update_save_indicator()

        return sb

    # ── Save indicator ─────────────────────────────────────────────────────

    def _update_save_indicator(self):
        if not hasattr(self, "_save_status_var"):
            return
        if self._last_saved:
            # Format nicely: "Today 14:32" or "2026-04-29 09:01"
            try:
                dt  = datetime.datetime.fromisoformat(self._last_saved)
                now = datetime.datetime.now()
                if dt.date() == now.date():
                    label = f"✓ Saved today {dt.strftime('%H:%M:%S')}"
                else:
                    label = f"✓ {dt.strftime('%b %d  %H:%M')}"
            except Exception:
                label = f"✓ {self._last_saved}"
            self._save_status_var.set(label)
            self._save_status_lbl.config(fg=ACCENT_GREEN)
        else:
            self._save_status_var.set("Not saved yet")
            self._save_status_lbl.config(fg=TEXT_MUTED)

    def _manual_save(self):
        """Save triggered by the SAVE NOW button — flash confirmation."""
        self._save_data()
        # Flash the button label briefly
        if hasattr(self, "_save_status_lbl"):
            self._save_status_lbl.config(fg="#ffffff")
            self.root.after(600, lambda: self._save_status_lbl.config(fg=ACCENT_GREEN))

    # ── Collapse / expand ──────────────────────────────────────────────────

    def _toggle_header(self):
        self._header_collapsed = not self._header_collapsed
        if self._header_collapsed:
            self._header_frame.pack_forget()
            self._toggle_lbl.config(text="▼  Show input panel")
        else:
            self._header_frame.pack(fill="x", side="top",
                                    before=self._toggle_lbl.master)
            self._toggle_lbl.config(text="▲  Hide input panel")

    # ── Navigation ─────────────────────────────────────────────────────────

    def _switch_page(self, key: str):
        self._active_page = key

        for k, btn in self._nav_btns.items():
            if k == key:
                btn.config(bg=BG_ELEVATED, fg=ACCENT_BLUE,
                           font=("Helvetica", 10, "bold"))
            else:
                btn.config(bg=BG_DARK, fg=TEXT_SECONDARY,
                           font=("Helvetica", 10))

        for frame in self._pages.values():
            frame.pack_forget()
        self._pages[key].pack(fill="both", expand=True)

        if key == "trends":
            self._trends_tab.refresh(self._transactions)
        elif key == "charts":
            self._charts_tab.refresh(self._transactions)

    # ── Callbacks ──────────────────────────────────────────────────────────

    def _on_add(self, tx: dict):
        self._transactions.append(tx)
        self._transactions.sort(key=lambda t: t["date"], reverse=True)
        self._refresh_all()
        self._save_data()         # auto-save on every add

    def _on_delete(self, tx_id: int):
        self._transactions = [t for t in self._transactions if t["id"] != tx_id]
        self._refresh_all()
        self._save_data()         # auto-save on every delete

    def _on_edit_transaction(self, updated_tx: dict):
        for i, t in enumerate(self._transactions):
            if t["id"] == updated_tx["id"]:
                self._transactions[i] = updated_tx
                break
        self._transactions.sort(key=lambda t: t["date"], reverse=True)
        self._refresh_all()
        self._save_data()         # auto-save on every edit

    def _on_save_budgets(self, budgets: dict):
        self._budgets = budgets
        self._refresh_all()
        self._save_data()         # auto-save budget changes

    # ── Refresh ────────────────────────────────────────────────────────────

    def _refresh_all(self):
        self._update_metrics()
        self._ticker.update_data(self._transactions, self._budgets)
        self._tx_tab.refresh(self._transactions, self._budgets)
        self._budget_tab.refresh(self._transactions, self._budgets)

        if self._active_page == "trends":
            self._trends_tab.refresh(self._transactions)
        elif self._active_page == "charts":
            self._charts_tab.refresh(self._transactions)

    def _update_metrics(self):
        inc = sum(t["amt"] for t in self._transactions if t["type"] == "Income")
        exp = sum(t["amt"] for t in self._transactions if t["type"] == "Expense")
        bal = inc - exp

        self._m_income.set(f"${inc:,.2f}")
        self._m_expense.set(f"${exp:,.2f}")
        self._m_count.set(str(len(self._transactions)))

        sign = "-" if bal < 0 else ""
        self._m_balance.set(f"{sign}${abs(bal):,.2f}")
        if self._balance_lbl:
            self._balance_lbl.config(fg=ACCENT_RED if bal < 0 else ACCENT_GREEN)
