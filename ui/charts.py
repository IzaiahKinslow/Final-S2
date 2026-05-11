"""Charts tab — dark matplotlib charts, scrollable, with Tkinter legends."""

import tkinter as tk
from collections import defaultdict
from constants import (
    CATEGORY_COLORS, CATEGORIES,
    BG_DARK, BG_SURFACE, BG_ELEVATED, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_MED,
)
from ui.scrollable import ScrollableFrame

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.ticker as mticker
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

MPL_BG    = "#161b22"
MPL_AXES  = "#1c2128"
MPL_GRID  = "#30363d"
MPL_TEXT  = "#8b949e"
MPL_SPINE = "#30363d"


def _style_ax(ax):
    ax.set_facecolor(MPL_AXES)
    ax.tick_params(colors=MPL_TEXT, labelsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(MPL_SPINE)
    ax.spines["bottom"].set_color(MPL_SPINE)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=MPL_GRID, linestyle="-", linewidth=0.6)


def _month_label(m):
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    y, mo = m.split("-")
    return f"{months[int(mo)-1]} '{y[2:]}"


def _legend_strip(parent, items, bg=BG_SURFACE):
    """
    Build a compact horizontal legend row inside `parent`.
    `items` is a list of (label, color, shape) where shape is "circle" or "rect".
    """
    frame = tk.Frame(parent, bg=bg)
    frame.pack(fill="x", padx=10, pady=(2, 8))

    for label, color, shape in items:
        item = tk.Frame(frame, bg=bg)
        item.pack(side="left", padx=(0, 14))

        dot = tk.Canvas(item, width=12, height=12, bg=bg, highlightthickness=0)
        if shape == "rect":
            dot.create_rectangle(1, 3, 11, 9, fill=color, outline=color)
        else:
            dot.create_oval(1, 1, 11, 11, fill=color, outline=color)
        dot.pack(side="left", padx=(0, 4))

        tk.Label(item, text=label, font=("Helvetica", 8),
                 bg=bg, fg=TEXT_SECONDARY).pack(side="left")

    return frame


class ChartsTab(tk.Frame):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        if not HAS_MPL:
            tk.Label(self, text="pip install matplotlib", bg=BG_DARK,
                     fg=ACCENT_RED, font=FONT_MED).pack(expand=True)
            return
        self._build()

    def _build(self):
        self._sf = ScrollableFrame(self, bg=BG_DARK)
        self._sf.pack(fill="both", expand=True)
        inner = self._sf.inner

        # ── Bar chart — Income vs Expense ─────────────────────────────
        bar_wrap = tk.Frame(inner, bg=BG_SURFACE)
        bar_wrap.pack(fill="x", padx=12, pady=(12, 6))

        tk.Label(bar_wrap, text="INCOME VS EXPENSE BY MONTH",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED,
                 pady=6, padx=10, anchor="w").pack(fill="x")

        self._bar_fig = Figure(figsize=(8, 2.6), dpi=90, facecolor=MPL_BG)
        self._bar_ax  = self._bar_fig.add_subplot(111)
        self._bar_fig.subplots_adjust(left=0.07, right=0.97, top=0.92, bottom=0.22)
        self._bar_canvas = FigureCanvasTkAgg(self._bar_fig, master=bar_wrap)
        self._bar_canvas.get_tk_widget().pack(fill="x")

        # Bar chart legend
        _legend_strip(bar_wrap, [
            ("Income",  ACCENT_GREEN, "rect"),
            ("Expense", ACCENT_RED,   "rect"),
        ])

        # ── Bottom row — pie + line ────────────────────────────────────
        bot = tk.Frame(inner, bg=BG_DARK)
        bot.pack(fill="x", padx=12, pady=(0, 12))
        bot.columnconfigure(0, weight=1)
        bot.columnconfigure(1, weight=1)

        # ── Pie chart ─────────────────────────────────────────────────
        pie_wrap = tk.Frame(bot, bg=BG_SURFACE)
        pie_wrap.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 6))

        tk.Label(pie_wrap, text="EXPENSE BY CATEGORY",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED,
                 pady=6, padx=10, anchor="w").pack(fill="x")

        self._pie_fig = Figure(figsize=(3.6, 2.5), dpi=90, facecolor=MPL_BG)
        self._pie_ax  = self._pie_fig.add_subplot(111)
        self._pie_fig.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
        self._pie_canvas = FigureCanvasTkAgg(self._pie_fig, master=pie_wrap)
        self._pie_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Category legend for pie — shows all categories with dots
        self._pie_legend_frame = tk.Frame(pie_wrap, bg=BG_SURFACE)
        self._pie_legend_frame.pack(fill="x", padx=8, pady=(2, 8))
        self._build_category_legend(self._pie_legend_frame)

        # ── Line chart ────────────────────────────────────────────────
        line_wrap = tk.Frame(bot, bg=BG_SURFACE)
        line_wrap.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 6))

        tk.Label(line_wrap, text="RUNNING BALANCE",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED,
                 pady=6, padx=10, anchor="w").pack(fill="x")

        self._line_fig = Figure(figsize=(3.6, 2.5), dpi=90, facecolor=MPL_BG)
        self._line_ax  = self._line_fig.add_subplot(111)
        self._line_fig.subplots_adjust(left=0.12, right=0.97, top=0.92, bottom=0.15)
        self._line_canvas = FigureCanvasTkAgg(self._line_fig, master=line_wrap)
        self._line_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Running balance legend
        _legend_strip(line_wrap, [
            ("Balance line",      ACCENT_BLUE,  "rect"),
            ("Positive (income)", ACCENT_GREEN, "rect"),
            ("Negative (expense)",ACCENT_RED,   "rect"),
        ])

    # ── Category legend (all categories, wrapping rows) ───────────────

    def _build_category_legend(self, parent):
        """Render all categories as dot + label, wrapping into multiple rows."""
        for w in parent.winfo_children():
            w.destroy()

        # Split categories into two rows of ~5
        row1 = tk.Frame(parent, bg=BG_SURFACE)
        row1.pack(fill="x", pady=(2, 0))
        row2 = tk.Frame(parent, bg=BG_SURFACE)
        row2.pack(fill="x", pady=(2, 0))

        for i, cat in enumerate(CATEGORIES):
            color  = CATEGORY_COLORS.get(cat, "#888888")
            target = row1 if i < 5 else row2

            item = tk.Frame(target, bg=BG_SURFACE)
            item.pack(side="left", padx=(0, 10), pady=1)

            dot = tk.Canvas(item, width=10, height=10,
                            bg=BG_SURFACE, highlightthickness=0)
            dot.create_oval(1, 1, 9, 9, fill=color, outline=color)
            dot.pack(side="left", padx=(0, 3))

            tk.Label(item, text=cat, font=("Helvetica", 7),
                     bg=BG_SURFACE, fg=TEXT_SECONDARY).pack(side="left")

    # ── Public ────────────────────────────────────────────────────────

    def refresh(self, transactions):
        if not HAS_MPL:
            return
        self._draw_bar(transactions)
        self._draw_pie(transactions)
        self._draw_line(transactions)
        self._sf.rebind_children()

    # ── Chart draw methods ────────────────────────────────────────────

    def _draw_bar(self, transactions):
        ax = self._bar_ax
        ax.clear()
        _style_ax(ax)

        months = sorted({t["date"][:7] for t in transactions})
        if not months:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                    transform=ax.transAxes, color=TEXT_MUTED, fontsize=11)
            self._bar_canvas.draw()
            return

        inc_vals = [sum(t["amt"] for t in transactions
                        if t["date"].startswith(m) and t["type"] == "Income")
                    for m in months]
        exp_vals = [sum(t["amt"] for t in transactions
                        if t["date"].startswith(m) and t["type"] == "Expense")
                    for m in months]
        x = list(range(len(months)))
        w = 0.35

        ax.bar([i - w/2 for i in x], inc_vals, width=w,
               color=ACCENT_GREEN, alpha=0.85)
        ax.bar([i + w/2 for i in x], exp_vals, width=w,
               color=ACCENT_RED, alpha=0.85)
        ax.set_xticks(x)
        ax.set_xticklabels([_month_label(m) for m in months], fontsize=8,
                           rotation=30 if len(months) > 4 else 0,
                           ha="right", color=MPL_TEXT)
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
        self._bar_canvas.draw()

    def _draw_pie(self, transactions):
        ax = self._pie_ax
        ax.clear()
        ax.set_facecolor(MPL_BG)

        expenses = [t for t in transactions if t["type"] == "Expense"]
        if not expenses:
            ax.text(0.5, 0.5, "No expense data", ha="center", va="center",
                    transform=ax.transAxes, color=TEXT_MUTED, fontsize=10)
            self._pie_canvas.draw()
            return

        totals = defaultdict(float)
        for t in expenses:
            totals[t["cat"]] += t["amt"]

        cats   = list(totals.keys())
        values = list(totals.values())
        colors = [CATEGORY_COLORS.get(c, "#888") for c in cats]
        grand  = sum(values)

        # Draw doughnut with percentage labels inside wedges
        wedges, texts, autotexts = ax.pie(
            values,
            colors=colors,
            startangle=90,
            autopct=lambda p: f"{p:.0f}%" if p >= 5 else "",
            pctdistance=0.75,
            wedgeprops={"width": 0.55, "edgecolor": MPL_BG, "linewidth": 2},
        )
        for at in autotexts:
            at.set_color("#0d1117")
            at.set_fontsize(7)
            at.set_fontweight("bold")

        ax.set_aspect("equal")
        # No matplotlib legend — we use the Tkinter one below the chart
        self._pie_canvas.draw()

    def _draw_line(self, transactions):
        ax = self._line_ax
        ax.clear()
        _style_ax(ax)

        if not transactions:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                    transform=ax.transAxes, color=TEXT_MUTED, fontsize=10)
            self._line_canvas.draw()
            return

        sorted_tx = sorted(transactions, key=lambda t: t["date"])
        running = 0.0
        values  = []
        for t in sorted_tx:
            running += t["amt"] if t["type"] == "Income" else -t["amt"]
            values.append(round(running, 2))

        x   = list(range(len(values)))
        pos = [v if v >= 0 else 0 for v in values]
        neg = [v if v < 0  else 0 for v in values]

        ax.fill_between(x, pos, alpha=0.18, color=ACCENT_GREEN)
        ax.fill_between(x, neg, alpha=0.18, color=ACCENT_RED)
        ax.plot(x, values, color=ACCENT_BLUE, linewidth=1.8)
        ax.axhline(0, color=MPL_GRID, linewidth=0.8)
        ax.set_xticks([])
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
        self._line_canvas.draw()
