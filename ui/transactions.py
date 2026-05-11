"""Transactions tab — with edit dialog, recategorization, and refresh button."""

import tkinter as tk
from tkinter import ttk, messagebox
from constants import (
    CATEGORIES, CATEGORY_COLORS,
    BG_DARK, BG_SURFACE, BG_ELEVATED, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_NORMAL, FONT_MED, FONT_SMALL,
    current_month_str,
)


def _apply_tree_style():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Dark.Treeview",
        background=BG_SURFACE,
        foreground=TEXT_PRIMARY,
        fieldbackground=BG_SURFACE,
        borderwidth=0,
        rowheight=32,
        font=("Helvetica", 10),
    )
    style.configure("Dark.Treeview.Heading",
        background=BG_ELEVATED,
        foreground=TEXT_SECONDARY,
        borderwidth=0,
        font=("Helvetica", 9, "bold"),
        relief="flat",
    )
    style.map("Dark.Treeview",
        background=[("selected", ACCENT_BLUE)],
        foreground=[("selected", "#0d1117")],
    )
    style.map("Dark.Treeview.Heading",
        background=[("active", BG_ELEVATED)],
    )


# ─────────────────────────────────────────────────────────────────────────────
#  Edit dialog
# ─────────────────────────────────────────────────────────────────────────────

class EditDialog(tk.Toplevel):
    """
    Modal dialog to edit all fields of an existing transaction.
    Returns the updated transaction dict via .result, or None if cancelled.
    """

    def __init__(self, parent, transaction: dict):
        super().__init__(parent)
        self.title("Edit Transaction")
        self.configure(bg=BG_SURFACE)
        self.resizable(False, False)
        self.grab_set()          # modal
        self.result = None
        self._tx = dict(transaction)   # work on a copy

        self._build()
        self._populate()

        # Center over parent
        self.update_idletasks()
        px = parent.winfo_rootx() + parent.winfo_width()  // 2 - self.winfo_width()  // 2
        py = parent.winfo_rooty() + parent.winfo_height() // 2 - self.winfo_height() // 2
        self.geometry(f"+{px}+{py}")

        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.wait_window(self)

    # ── Build ─────────────────────────────────────────────────────────────

    def _build(self):
        pad = dict(padx=16, pady=6)

        # Title bar
        title_bar = tk.Frame(self, bg=BG_ELEVATED, pady=12)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text="✏  EDIT TRANSACTION",
                 font=("Helvetica", 11, "bold"),
                 bg=BG_ELEVATED, fg=TEXT_PRIMARY,
                 padx=16).pack(side="left")

        body = tk.Frame(self, bg=BG_SURFACE, padx=20, pady=14)
        body.pack(fill="both", expand=True)

        # ── Type toggle ───────────────────────────────────────────────
        tk.Label(body, text="TYPE", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=0, column=0, sticky="w", pady=(0, 2))

        type_frame = tk.Frame(body, bg=BG_SURFACE)
        type_frame.grid(row=0, column=1, sticky="w", pady=(0, 8))

        self._type_var = tk.StringVar()
        for label, color in [("Income", ACCENT_GREEN), ("Expense", ACCENT_RED)]:
            rb = tk.Radiobutton(
                type_frame, text=label, variable=self._type_var, value=label,
                font=("Helvetica", 10, "bold"),
                bg=BG_SURFACE, fg=color,
                selectcolor=BG_ELEVATED,
                activebackground=BG_SURFACE, activeforeground=color,
            )
            rb.pack(side="left", padx=(0, 16))

        # ── Description ───────────────────────────────────────────────
        tk.Label(body, text="DESCRIPTION", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=1, column=0, sticky="w", pady=(0, 2))
        self._desc_var = tk.StringVar()
        self._desc_entry = self._entry(body, self._desc_var, width=28)
        self._desc_entry.grid(row=1, column=1, sticky="ew", pady=(0, 8))

        # ── Amount ────────────────────────────────────────────────────
        tk.Label(body, text="AMOUNT ($)", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=2, column=0, sticky="w", pady=(0, 2))
        self._amt_var = tk.StringVar()
        self._amt_entry = self._entry(body, self._amt_var, width=14)
        self._amt_entry.grid(row=2, column=1, sticky="w", pady=(0, 8))

        # ── Category ──────────────────────────────────────────────────
        tk.Label(body, text="CATEGORY", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=3, column=0, sticky="w", pady=(0, 2))

        self._cat_var = tk.StringVar()
        style = ttk.Style()
        style.configure("Edit.TCombobox",
            fieldbackground=BG_ELEVATED, background=BG_ELEVATED,
            foreground=TEXT_PRIMARY, bordercolor=BORDER_COLOR,
            arrowcolor=TEXT_SECONDARY, selectbackground=BG_ELEVATED,
            selectforeground=TEXT_PRIMARY,
        )
        style.map("Edit.TCombobox",
            fieldbackground=[("readonly", BG_ELEVATED)],
            foreground=[("readonly", TEXT_PRIMARY)],
        )
        self._cat_combo = ttk.Combobox(
            body, textvariable=self._cat_var,
            values=CATEGORIES, state="readonly",
            width=16, style="Edit.TCombobox",
            font=("Helvetica", 10),
        )
        self._cat_combo.grid(row=3, column=1, sticky="w", pady=(0, 8))

        # Category colour preview dot — updates when selection changes
        self._dot_canvas = tk.Canvas(body, width=14, height=14,
                                     bg=BG_SURFACE, highlightthickness=0)
        self._dot_canvas.grid(row=3, column=2, padx=(8, 0))
        self._cat_combo.bind("<<ComboboxSelected>>", self._update_dot)

        # ── Date ──────────────────────────────────────────────────────
        tk.Label(body, text="DATE", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=4, column=0, sticky="w", pady=(0, 2))
        self._date_var = tk.StringVar()
        self._date_entry = self._entry(body, self._date_var, width=14)
        self._date_entry.grid(row=4, column=1, sticky="w", pady=(0, 8))
        tk.Label(body, text="YYYY-MM-DD", font=("Helvetica", 7),
                 bg=BG_SURFACE, fg=TEXT_MUTED).grid(row=4, column=2, padx=(8, 0))

        # ── Note ──────────────────────────────────────────────────────
        tk.Label(body, text="NOTE", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, anchor="w").grid(
                 row=5, column=0, sticky="w", pady=(0, 2))
        self._note_var = tk.StringVar()
        self._note_entry = self._entry(body, self._note_var, width=28)
        self._note_entry.grid(row=5, column=1, sticky="ew", pady=(0, 4))

        body.columnconfigure(1, weight=1)

        # ── Buttons ───────────────────────────────────────────────────
        btn_bar = tk.Frame(self, bg=BG_ELEVATED, pady=10, padx=16)
        btn_bar.pack(fill="x")

        tk.Button(
            btn_bar, text="✓  Save Changes",
            font=("Helvetica", 10, "bold"),
            bg=ACCENT_BLUE, fg="#0d1117",
            activebackground="#3b82f6", activeforeground="#0d1117",
            relief="flat", bd=0, padx=18, pady=7,
            cursor="hand2", command=self._save,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_bar, text="Cancel",
            font=("Helvetica", 10),
            bg=BG_ELEVATED, fg=TEXT_SECONDARY,
            activebackground=BORDER_COLOR, activeforeground=TEXT_PRIMARY,
            relief="flat", bd=0, padx=14, pady=7,
            cursor="hand2", command=self._cancel,
        ).pack(side="left")

    def _entry(self, parent, textvariable, width=20):
        return tk.Entry(
            parent, textvariable=textvariable, width=width,
            bg=BG_ELEVATED, fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief="flat", font=("Helvetica", 10),
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=ACCENT_BLUE,
        )

    # ── Populate & validate ───────────────────────────────────────────

    def _populate(self):
        self._type_var.set(self._tx["type"])
        self._desc_var.set(self._tx["desc"])
        self._amt_var.set(f"{self._tx['amt']:.2f}")
        self._cat_var.set(self._tx["cat"])
        self._date_var.set(self._tx["date"])
        self._note_var.set(self._tx.get("note", ""))
        self._update_dot()

    def _update_dot(self, _event=None):
        cat   = self._cat_var.get()
        color = CATEGORY_COLORS.get(cat, "#888888")
        self._dot_canvas.delete("all")
        self._dot_canvas.create_oval(2, 2, 12, 12, fill=color, outline=color)

    def _save(self):
        desc     = self._desc_var.get().strip()
        amt_str  = self._amt_var.get().strip()
        cat      = self._cat_var.get()
        date_str = self._date_var.get().strip()
        tx_type  = self._type_var.get()
        note     = self._note_var.get().strip()

        if not desc:
            messagebox.showwarning("Edit Error", "Description cannot be empty.", parent=self)
            return
        if not tx_type:
            messagebox.showwarning("Edit Error", "Please select Income or Expense.", parent=self)
            return
        try:
            amt = float(amt_str)
            if amt <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Edit Error", "Please enter a valid positive amount.", parent=self)
            return
        if len(date_str) != 10 or date_str[4] != "-" or date_str[7] != "-":
            messagebox.showerror("Edit Error", "Date must be in YYYY-MM-DD format.", parent=self)
            return

        self.result = {
            **self._tx,
            "type": tx_type,
            "desc": desc,
            "amt":  amt,
            "cat":  cat,
            "date": date_str,
            "note": note,
        }
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()


# ─────────────────────────────────────────────────────────────────────────────
#  Transactions Tab
# ─────────────────────────────────────────────────────────────────────────────

class TransactionsTab(tk.Frame):
    def __init__(self, parent, on_delete_callback, on_edit_callback=None, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        self._on_delete = on_delete_callback
        self._on_edit   = on_edit_callback   # called with updated transaction dict
        self._transactions = []
        self._budgets = {}
        _apply_tree_style()
        self._build()

    def _build(self):
        # ── Alert banner ──────────────────────────────────────────────
        self._alert_var = tk.StringVar()
        self._alert_label = tk.Label(
            self, textvariable=self._alert_var,
            bg="#3b0f0f", fg="#fca5a5",
            font=("Helvetica", 9, "bold"),
            anchor="w", padx=12, pady=6,
        )

        # ── Filter bar ────────────────────────────────────────────────
        fbar = tk.Frame(self, bg=BG_SURFACE, pady=8)
        fbar.pack(fill="x")

        tk.Label(fbar, text="FILTER:", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(12, 6))

        self._f_type = self._combo(fbar, ["All Types", "Income", "Expense"], 10)
        self._f_type.set("All Types")
        self._f_type.pack(side="left", padx=(0, 8))
        self._f_type.bind("<<ComboboxSelected>>", lambda _: self._apply())

        self._f_cat = self._combo(fbar, ["All Categories"] + CATEGORIES, 14)
        self._f_cat.set("All Categories")
        self._f_cat.pack(side="left", padx=(0, 8))
        self._f_cat.bind("<<ComboboxSelected>>", lambda _: self._apply())

        tk.Label(fbar, text="Month:", font=("Helvetica", 9),
                 bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(0, 4))
        self._f_month = tk.Entry(fbar, width=8, bg=BG_ELEVATED, fg=TEXT_PRIMARY,
                                 insertbackground=TEXT_PRIMARY, relief="flat",
                                 font=("Helvetica", 10), highlightthickness=1,
                                 highlightbackground=BORDER_COLOR)
        self._f_month.pack(side="left", padx=(0, 8))
        self._f_month.bind("<KeyRelease>", lambda _: self._apply())

        tk.Label(fbar, text="Search:", font=("Helvetica", 9),
                 bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(0, 4))
        self._f_search = tk.Entry(fbar, width=14, bg=BG_ELEVATED, fg=TEXT_PRIMARY,
                                  insertbackground=TEXT_PRIMARY, relief="flat",
                                  font=("Helvetica", 10), highlightthickness=1,
                                  highlightbackground=BORDER_COLOR)
        self._f_search.pack(side="left", padx=(0, 8))
        self._f_search.bind("<KeyRelease>", lambda _: self._apply())

        tk.Button(fbar, text="✕ Clear", font=("Helvetica", 9),
                  bg=BG_ELEVATED, fg=TEXT_SECONDARY, relief="flat", bd=0,
                  activebackground=BORDER_COLOR, activeforeground=TEXT_PRIMARY,
                  cursor="hand2", padx=8, pady=2,
                  command=self._clear_filters).pack(side="left", padx=(0, 8))

        # ── Refresh button ────────────────────────────────────────────
        self._refresh_btn = tk.Button(
            fbar, text="⟳ Refresh",
            font=("Helvetica", 9, "bold"),
            bg=ACCENT_BLUE, fg="#0d1117",
            activebackground="#3b82f6", activeforeground="#0d1117",
            relief="flat", bd=0, padx=10, pady=2,
            cursor="hand2",
            command=self._do_refresh,
        )
        self._refresh_btn.pack(side="left")

        # Flash indicator label (hidden by default)
        self._refresh_flash = tk.Label(
            fbar, text="✓ Updated",
            font=("Helvetica", 8, "bold"),
            bg=BG_SURFACE, fg=ACCENT_GREEN,
        )

        # Edit hint on far right
        tk.Label(fbar, text="Double-click a row to edit",
                 font=("Helvetica", 8), bg=BG_SURFACE,
                 fg=TEXT_MUTED).pack(side="right", padx=12)

        # ── Category colour legend ─────────────────────────────────────
        self._legend_frame = tk.Frame(self, bg=BG_SURFACE)
        self._legend_frame.pack(fill="x")
        self._build_legend()

        tk.Frame(self, bg=BORDER_COLOR, height=1).pack(fill="x")

        # ── Treeview ──────────────────────────────────────────────────
        tree_frame = tk.Frame(self, bg=BG_DARK)
        tree_frame.pack(fill="both", expand=True, padx=12, pady=(8, 12))

        # Added "edit" column before delete
        cols = ("date", "type", "desc", "cat", "amt", "edit", "del")
        self._tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                  style="Dark.Treeview", selectmode="browse")

        for col, label, width, anchor in [
            ("date", "Date",         88,  "center"),
            ("type", "Type",         76,  "center"),
            ("desc", "Description", 240,  "w"),
            ("cat",  "Category",    110,  "w"),
            ("amt",  "Amount",      100,  "e"),
            ("edit", "✏",            32,  "center"),
            ("del",  "✕",            32,  "center"),
        ]:
            self._tree.heading(col, text=label)
            self._tree.column(col, width=width, anchor=anchor,
                              stretch=(col == "desc"))

        self._tree.tag_configure("income",  foreground=ACCENT_GREEN)
        self._tree.tag_configure("expense", foreground=ACCENT_RED)
        self._tree.tag_configure("alt",     background=BG_ELEVATED)

        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Single click for delete column; double-click anywhere to edit
        self._tree.bind("<ButtonRelease-1>",  self._on_click)
        self._tree.bind("<Double-1>",         self._on_double_click)

        self._empty = tk.Label(self, text="No transactions yet.",
                               font=("Helvetica", 12), bg=BG_DARK, fg=TEXT_MUTED)

    # ── Category legend ───────────────────────────────────────────────

    def _build_legend(self):
        for w in self._legend_frame.winfo_children():
            w.destroy()

        tk.Label(self._legend_frame, text="CATEGORIES:",
                 font=("Helvetica", 7, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED,
                 padx=12, pady=5).pack(side="left")

        for cat in CATEGORIES:
            color = CATEGORY_COLORS.get(cat, "#888888")
            item_frame = tk.Frame(self._legend_frame, bg=BG_SURFACE)
            item_frame.pack(side="left", padx=(0, 10), pady=4)

            dot = tk.Canvas(item_frame, width=10, height=10,
                            bg=BG_SURFACE, highlightthickness=0)
            dot.create_oval(1, 1, 9, 9, fill=color, outline=color)
            dot.pack(side="left", padx=(0, 4))

            tk.Label(item_frame, text=cat,
                     font=("Helvetica", 8),
                     bg=BG_SURFACE, fg=TEXT_SECONDARY).pack(side="left")

    # ── Public ────────────────────────────────────────────────────────

    def refresh(self, transactions, budgets):
        self._transactions = transactions
        self._budgets = budgets
        self._update_alert()
        self._apply()

    # ── Private — refresh button ──────────────────────────────────────

    def _do_refresh(self):
        """Re-apply filters and flash a brief confirmation."""
        self._update_alert()
        self._apply()
        # Animate the button briefly
        self._refresh_btn.config(bg="#22c55e")
        self._refresh_flash.pack(side="left", padx=(6, 0))
        self.after(800, self._refresh_flash.pack_forget)
        self.after(800, lambda: self._refresh_btn.config(bg=ACCENT_BLUE))

    # ── Private — edit ────────────────────────────────────────────────

    def _on_double_click(self, event):
        """Open edit dialog when user double-clicks any row."""
        region = self._tree.identify_region(event.x, event.y)
        item   = self._tree.identify_row(event.y)
        if region != "cell" or not item:
            return

        tx_id = int(item)
        tx    = next((t for t in self._transactions if t["id"] == tx_id), None)
        if tx is None:
            return

        dialog = EditDialog(self.winfo_toplevel(), tx)
        if dialog.result and self._on_edit:
            self._on_edit(dialog.result)

    # ── Private — single click (delete / edit icon columns) ───────────

    def _on_click(self, event):
        col  = self._tree.identify_column(event.x)
        item = self._tree.identify_row(event.y)
        if not item:
            return

        tx_id = int(item)

        if col == "#7":   # ✕ delete column
            self._on_delete(tx_id)

        elif col == "#6":  # ✏ edit column — single click also opens dialog
            tx = next((t for t in self._transactions if t["id"] == tx_id), None)
            if tx and self._on_edit:
                dialog = EditDialog(self.winfo_toplevel(), tx)
                if dialog.result:
                    self._on_edit(dialog.result)

    # ── Private — filters ─────────────────────────────────────────────

    def _combo(self, parent, values, width):
        style = ttk.Style()
        style.configure("F.TCombobox",
            fieldbackground=BG_ELEVATED, background=BG_ELEVATED,
            foreground=TEXT_PRIMARY, bordercolor=BORDER_COLOR,
            arrowcolor=TEXT_SECONDARY, selectbackground=BG_ELEVATED,
            selectforeground=TEXT_PRIMARY,
        )
        style.map("F.TCombobox",
            fieldbackground=[("readonly", BG_ELEVATED)],
            foreground=[("readonly", TEXT_PRIMARY)],
        )
        return ttk.Combobox(parent, values=values, state="readonly",
                            width=width, style="F.TCombobox",
                            font=("Helvetica", 10))

    def _apply(self):
        ft = self._f_type.get()
        fc = self._f_cat.get()
        fm = self._f_month.get().strip()
        fs = self._f_search.get().strip().lower()

        rows = [
            t for t in self._transactions
            if (ft in ("All Types", "") or t["type"] == ft)
            and (fc in ("All Categories", "") or t["cat"] == fc)
            and (not fm or t["date"].startswith(fm))
            and (not fs or fs in t["desc"].lower() or fs in t["note"].lower())
        ]
        self._render(rows)

    def _render(self, rows):
        for item in self._tree.get_children():
            self._tree.delete(item)

        if not rows:
            self._empty.place(relx=0.5, rely=0.6, anchor="center")
            self._empty.config(
                text="No transactions yet. Add one above."
                if not self._transactions
                else "No transactions match your filters."
            )
            return

        self._empty.place_forget()

        for i, t in enumerate(rows):
            sign = "+" if t["type"] == "Income" else "-"
            desc = t["desc"] + (f"  ·  {t['note']}" if t["note"] else "")
            tag  = "income" if t["type"] == "Income" else "expense"
            tags = (tag, "alt") if i % 2 else (tag,)
            self._tree.insert("", "end", iid=str(t["id"]),
                values=(t["date"], t["type"], desc, t["cat"],
                        f"{sign}${t['amt']:,.2f}", "✏", "✕"),
                tags=tags)

    def _clear_filters(self):
        self._f_type.set("All Types")
        self._f_cat.set("All Categories")
        self._f_month.delete(0, tk.END)
        self._f_search.delete(0, tk.END)
        self._apply()

    def _update_alert(self):
        if not self._budgets:
            self._alert_label.pack_forget()
            return
        cur   = current_month_str()
        spent = {}
        for t in self._transactions:
            if t["type"] == "Expense" and t["date"].startswith(cur):
                spent[t["cat"]] = spent.get(t["cat"], 0) + t["amt"]
        over = [
            f"{c}  (${spent[c] - l:,.2f} over)"
            for c, l in self._budgets.items()
            if l and spent.get(c, 0) > l
        ]
        if over:
            self._alert_var.set("⚠  Over budget this month:  " + "   ·   ".join(over))
            self._alert_label.pack_forget()
            self._alert_label.pack(fill="x")
            self._alert_label.lift()
        else:
            self._alert_label.pack_forget()
