"""Transaction input panel — dark theme."""

import tkinter as tk
from tkinter import ttk
from constants import (
    CATEGORIES, BG_DARK, BG_SURFACE, BG_ELEVATED, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_NORMAL, FONT_MED, FONT_SMALL, today_str,
)
from utils.validation import validate_transaction


def _styled_entry(parent, width=18):
    e = tk.Entry(
        parent, width=width,
        bg=BG_ELEVATED, fg=TEXT_PRIMARY,
        insertbackground=TEXT_PRIMARY,
        relief="flat", bd=0,
        font=("Helvetica", 10),
        highlightthickness=1,
        highlightbackground=BORDER_COLOR,
        highlightcolor=ACCENT_GREEN,
    )
    return e


def _styled_combo(parent, values, width=14):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Dark.TCombobox",
        fieldbackground=BG_ELEVATED,
        background=BG_ELEVATED,
        foreground=TEXT_PRIMARY,
        bordercolor=BORDER_COLOR,
        arrowcolor=TEXT_SECONDARY,
        selectbackground=BG_ELEVATED,
        selectforeground=TEXT_PRIMARY,
    )
    style.map("Dark.TCombobox",
        fieldbackground=[("readonly", BG_ELEVATED)],
        foreground=[("readonly", TEXT_PRIMARY)],
    )
    cb = ttk.Combobox(parent, values=values, state="readonly",
                      width=width, style="Dark.TCombobox",
                      font=("Helvetica", 10))
    return cb


class InputPanel(tk.Frame):
    def __init__(self, parent, on_add_callback, **kwargs):
        kwargs.setdefault("bg", BG_SURFACE)
        super().__init__(parent, **kwargs)
        self._on_add = on_add_callback
        self._build()

    def _build(self):
        self.configure(bg=BG_SURFACE, padx=16, pady=12)

        # ── Section label ──────────────────────────────────────────────
        header = tk.Frame(self, bg=BG_SURFACE)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="NEW TRANSACTION", font=("Helvetica", 9, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").pack(side="left")

        # ── Fields row ────────────────────────────────────────────────
        row = tk.Frame(self, bg=BG_SURFACE)
        row.pack(fill="x")

        fields = [
            ("Description", 22),
            ("Amount ($)", 12),
            ("Date", 12),
            ("Note (optional)", 18),
        ]

        self._desc  = self._field(row, "Description", 22)
        self._amt   = self._field(row, "Amount ($)", 11)
        self._date  = self._field(row, "Date", 11)
        self._date.insert(0, today_str())
        self._note  = self._field(row, "Note (optional)", 18)

        # Category
        cat_wrap = tk.Frame(row, bg=BG_SURFACE)
        cat_wrap.pack(side="left", padx=(0, 16))
        tk.Label(cat_wrap, text="Category", font=("Helvetica", 8),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self._cat_var = tk.StringVar(value=CATEGORIES[0])
        self._cat = _styled_combo(cat_wrap, CATEGORIES, width=13)
        self._cat.set(CATEGORIES[0])
        self._cat.pack()

        # ── Buttons ───────────────────────────────────────────────────
        btn_frame = tk.Frame(self, bg=BG_SURFACE)
        btn_frame.pack(fill="x", pady=(12, 0))

        inc_btn = tk.Button(
            btn_frame, text="▲  ADD INCOME",
            font=("Helvetica", 10, "bold"),
            bg=ACCENT_GREEN, fg="#0d1117",
            activebackground="#22c55e", activeforeground="#0d1117",
            relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
            command=lambda: self._submit("Income"),
        )
        inc_btn.pack(side="left", padx=(0, 10))

        exp_btn = tk.Button(
            btn_frame, text="▼  ADD EXPENSE",
            font=("Helvetica", 10, "bold"),
            bg=ACCENT_RED, fg="#0d1117",
            activebackground="#ef4444", activeforeground="#0d1117",
            relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
            command=lambda: self._submit("Expense"),
        )
        exp_btn.pack(side="left")

    def _field(self, parent, label, width):
        wrap = tk.Frame(parent, bg=BG_SURFACE)
        wrap.pack(side="left", padx=(0, 16))
        tk.Label(wrap, text=label.upper(), font=("Helvetica", 8),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").pack(fill="x")
        e = _styled_entry(wrap, width)
        e.pack()
        return e

    def _submit(self, tx_type):
        desc    = self._desc.get()
        amt_str = self._amt.get()
        date    = self._date.get().strip()
        note    = self._note.get().strip()
        cat     = self._cat.get()

        amt = validate_transaction(desc, amt_str, date)
        if amt is None:
            return

        tx = {
            "id":   id(object()),
            "type": tx_type,
            "desc": desc.strip(),
            "amt":  amt,
            "cat":  cat,
            "date": date,
            "note": note,
        }
        self._on_add(tx)
        self._clear()

    def _clear(self):
        for e in (self._desc, self._amt, self._note):
            e.delete(0, tk.END)
        self._date.delete(0, tk.END)
        self._date.insert(0, today_str())
