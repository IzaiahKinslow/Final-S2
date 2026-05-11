"""Trends tab — dark matplotlib trend charts, scrollable."""

import tkinter as tk
from collections import defaultdict
from constants import (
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

MPL_BG   = "#161b22"
MPL_AXES = "#1c2128"
MPL_GRID = "#30363d"
MPL_TEXT = "#8b949e"
NET_POS  = "#4ade80"
NET_NEG  = "#f87171"


def _style_ax(ax):
    ax.set_facecolor(MPL_AXES)
    ax.tick_params(colors=MPL_TEXT, labelsize=8)
    for sp in ["top","right"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(MPL_GRID)
    ax.spines["bottom"].set_color(MPL_GRID)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=MPL_GRID, linewidth=0.6)


def _month_label(m):
    MN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    y, mo = m.split("-")
    return f"{MN[int(mo)-1]} '{y[2:]}"


class TrendsTab(tk.Frame):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", BG_DARK)
        super().__init__(parent, **kwargs)
        if not HAS_MPL:
            tk.Label(self, text="pip install matplotlib", bg=BG_DARK,
                     fg=ACCENT_RED, font=FONT_MED).pack(expand=True)
            return
        self._transactions = []
        self._build()

    def _build(self):
        self._sf = ScrollableFrame(self, bg=BG_DARK)
        self._sf.pack(fill="both", expand=True)
        inner = self._sf.inner

        # Controls bar
        ctrl = tk.Frame(inner, bg=BG_SURFACE, padx=12, pady=8)
        ctrl.pack(fill="x", padx=12, pady=(12, 6))

        tk.Label(ctrl, text="SHOW:", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(0, 8))

        self._show_income  = tk.BooleanVar(value=True)
        self._show_expense = tk.BooleanVar(value=True)
        self._show_net     = tk.BooleanVar(value=True)

        for label, var, color in [
            ("Income",  self._show_income,  ACCENT_GREEN),
            ("Expense", self._show_expense, ACCENT_RED),
            ("Net",     self._show_net,     ACCENT_BLUE),
        ]:
            tk.Checkbutton(ctrl, text=label, variable=var,
                           font=("Helvetica", 10), bg=BG_SURFACE,
                           fg=color, selectcolor=BG_ELEVATED,
                           activebackground=BG_SURFACE, activeforeground=color,
                           command=self._draw).pack(side="left", padx=6)

        tk.Label(ctrl, text="  |  TYPE:", font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(12, 8))

        self._chart_type = tk.StringVar(value="Bar")
        for label in ("Bar", "Line", "Area"):
            tk.Radiobutton(ctrl, text=label, variable=self._chart_type,
                           value=label, font=("Helvetica", 10),
                           bg=BG_SURFACE, fg=TEXT_SECONDARY,
                           selectcolor=BG_ELEVATED,
                           activebackground=BG_SURFACE,
                           command=self._draw).pack(side="left", padx=4)

        # Main chart
        top = tk.Frame(inner, bg=BG_SURFACE)
        top.pack(fill="x", padx=12, pady=(0, 6))
        tk.Label(top, text="MONTHLY INCOME & EXPENSE TRENDS",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, pady=6, padx=10, anchor="w").pack(fill="x")

        self._main_fig = Figure(figsize=(8, 3.2), dpi=90, facecolor=MPL_BG)
        self._main_ax  = self._main_fig.add_subplot(111)
        self._main_fig.subplots_adjust(left=0.07, right=0.97, top=0.93, bottom=0.2)
        self._main_canvas = FigureCanvasTkAgg(self._main_fig, master=top)
        self._main_canvas.get_tk_widget().pack(fill="x")

        # Net chart
        bot = tk.Frame(inner, bg=BG_SURFACE)
        bot.pack(fill="x", padx=12, pady=(0, 20))
        tk.Label(bot, text="MONTHLY NET SAVINGS",
                 font=("Helvetica", 8, "bold"),
                 bg=BG_SURFACE, fg=TEXT_MUTED, pady=6, padx=10, anchor="w").pack(fill="x")

        self._net_fig = Figure(figsize=(8, 1.9), dpi=90, facecolor=MPL_BG)
        self._net_ax  = self._net_fig.add_subplot(111)
        self._net_fig.subplots_adjust(left=0.07, right=0.97, top=0.90, bottom=0.22)
        self._net_canvas = FigureCanvasTkAgg(self._net_fig, master=bot)
        self._net_canvas.get_tk_widget().pack(fill="x")

    def refresh(self, transactions):
        if not HAS_MPL:
            return
        self._transactions = transactions
        self._draw()
        self._sf.rebind_children()

    def _aggregate(self):
        inc, exp = defaultdict(float), defaultdict(float)
        for t in self._transactions:
            m = t["date"][:7]
            (inc if t["type"] == "Income" else exp)[m] += t["amt"]
        months = sorted(set(list(inc) + list(exp)))
        iv = [inc[m] for m in months]
        ev = [exp[m] for m in months]
        nv = [i - e for i, e in zip(iv, ev)]
        return months, iv, ev, nv

    def _draw(self):
        self._draw_main()
        self._draw_net()

    def _draw_main(self):
        ax = self._main_ax
        ax.clear()
        _style_ax(ax)

        months, iv, ev, nv = self._aggregate()
        if not months:
            ax.text(0.5, 0.5, "Add transactions to see trends",
                    ha="center", va="center", transform=ax.transAxes,
                    color=TEXT_MUTED, fontsize=11)
            self._main_canvas.draw()
            return

        x  = list(range(len(months)))
        lb = [_month_label(m) for m in months]
        ct = self._chart_type.get()
        w  = 0.28

        def offsets(n):
            total = n * w + (n-1) * 0.02
            s = -total/2 + w/2
            return [s + i*(w+0.02) for i in range(n)]

        if ct == "Bar":
            shown = [(iv, ACCENT_GREEN, "Income"),
                     (ev, ACCENT_RED,   "Expense"),
                     (nv, None,         "Net")]
            active = [(v, c, l) for (v, c, l), show in
                      zip(shown, [self._show_income.get(),
                                  self._show_expense.get(),
                                  self._show_net.get()]) if show]
            offs = offsets(len(active))
            from matplotlib.patches import Patch
            legend_h = []
            for i, (vals, col, label) in enumerate(active):
                if label == "Net":
                    colors = [NET_POS if v >= 0 else NET_NEG for v in vals]
                    ax.bar([xi+offs[i] for xi in x], vals, width=w,
                           color=colors, alpha=0.88)
                    legend_h += [Patch(facecolor=NET_POS, label="Net (+)"),
                                 Patch(facecolor=NET_NEG, label="Net (-)")]
                else:
                    ax.bar([xi+offs[i] for xi in x], vals, width=w,
                           color=col, alpha=0.88, label=label)
                    legend_h.append(Patch(facecolor=col, label=label))
            if legend_h:
                ax.legend(handles=legend_h, loc="upper left", fontsize=8,
                          framealpha=0, labelcolor=MPL_TEXT)

        elif ct == "Line":
            if self._show_income.get():
                ax.plot(x, iv, color=ACCENT_GREEN, lw=2.2, marker="o", ms=4, label="Income")
            if self._show_expense.get():
                ax.plot(x, ev, color=ACCENT_RED, lw=2.2, marker="s", ms=4, label="Expense")
            if self._show_net.get():
                for i in range(len(x)-1):
                    c = NET_POS if nv[i] >= 0 else NET_NEG
                    ax.plot(x[i:i+2], nv[i:i+2], color=c, lw=2.0, ls="--")
                dc = [NET_POS if v >= 0 else NET_NEG for v in nv]
                ax.scatter(x, nv, color=dc, s=28, zorder=4)
            ax.legend(loc="upper left", fontsize=8, framealpha=0, labelcolor=MPL_TEXT)

        elif ct == "Area":
            if self._show_income.get():
                ax.fill_between(x, iv, alpha=0.25, color=ACCENT_GREEN)
                ax.plot(x, iv, color=ACCENT_GREEN, lw=2.0, marker="o", ms=3, label="Income")
            if self._show_expense.get():
                ax.fill_between(x, ev, alpha=0.25, color=ACCENT_RED)
                ax.plot(x, ev, color=ACCENT_RED, lw=2.0, marker="s", ms=3, label="Expense")
            if self._show_net.get():
                pos = [max(v,0) for v in nv]
                neg = [min(v,0) for v in nv]
                ax.fill_between(x, pos, alpha=0.15, color=NET_POS)
                ax.fill_between(x, neg, alpha=0.15, color=NET_NEG)
                ax.plot(x, nv, color=ACCENT_BLUE, lw=1.6, ls="--",
                        marker="D", ms=3, label="Net")
            ax.legend(loc="upper left", fontsize=8, framealpha=0, labelcolor=MPL_TEXT)

        ax.axhline(0, color=MPL_GRID, lw=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(lb, fontsize=8,
                           rotation=30 if len(months) > 5 else 0,
                           ha="right", color=MPL_TEXT)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f"${v:,.0f}"))
        self._main_canvas.draw()

    def _draw_net(self):
        ax = self._net_ax
        ax.clear()
        _style_ax(ax)

        months, iv, ev, nv = self._aggregate()
        if not months:
            ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                    transform=ax.transAxes, color=TEXT_MUTED, fontsize=10)
            self._net_canvas.draw()
            return

        x  = list(range(len(months)))
        lb = [_month_label(m) for m in months]
        bc = [NET_POS if v >= 0 else NET_NEG for v in nv]
        bars = ax.bar(x, nv, color=bc, width=0.55, alpha=0.90)

        for bar, val in zip(bars, nv):
            ypos = (val + max(nv) * 0.03) if val >= 0 else (val - (abs(min(nv)) * 0.08 + 1))
            ax.text(bar.get_x() + bar.get_width()/2, ypos,
                    f"${val:,.0f}", ha="center",
                    va="bottom" if val >= 0 else "top",
                    fontsize=7,
                    color=NET_POS if val >= 0 else NET_NEG,
                    fontweight="bold")

        ax.axhline(0, color=MPL_GRID, lw=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(lb, fontsize=8,
                           rotation=30 if len(months) > 5 else 0,
                           ha="right", color=MPL_TEXT)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f"${v:,.0f}"))
        self._net_canvas.draw()
