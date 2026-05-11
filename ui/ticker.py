"""
Animated ticker — two bars:
  Top:    left-to-right financial stats (existing)
  Bottom: right-to-left budget breach alerts (new, red-toned)
"""

import tkinter as tk
import datetime
from constants import (
    BG_DARK, BG_SURFACE, BORDER_COLOR,
    ACCENT_GREEN, ACCENT_RED, ACCENT_BLUE,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_TICKER, current_month_str, CATEGORY_COLORS,
)

BAR_H    = 34   # height of each individual bar
TOTAL_H  = BAR_H * 2 + 1   # +1 for the divider line between bars
SPEED    = 1
INTERVAL = 16   # ~60 fps
GAP      = 80   # px between ticker items


class TickerBar(tk.Canvas):
    """
    Double ticker canvas.
    Row 0 (top):    stats scroll LEFT  — green/blue palette
    Row 1 (bottom): budget alerts scroll RIGHT — red palette
    """

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            height=TOTAL_H,
            bg=BG_DARK,
            highlightthickness=0,
            **kwargs,
        )
        # Top bar state
        self._top_items: list[dict] = []
        self._top_total = 0
        self._top_offset = 0

        # Bottom bar state
        self._bot_items: list[dict] = []
        self._bot_total = 0
        self._bot_offset = 0

        self._running = False
        self._after_id = None
        self._cw = 900   # canvas width, updated on resize

        self.bind("<Configure>", self._on_resize)

    # ── Public ────────────────────────────────────────────────────────────

    def update_data(self, transactions: list, budgets: dict = None):
        budgets = budgets or {}
        self._build_top(transactions)
        self._build_bot(transactions, budgets)
        self._layout_top()
        self._layout_bot()
        if not self._running:
            self._running = True
            self._tick()

    def stop(self):
        self._running = False
        if self._after_id:
            self.after_cancel(self._after_id)

    # ── Private — data builders ───────────────────────────────────────────

    def _build_top(self, transactions: list):
        now       = datetime.date.today()
        cur_m     = current_month_str()
        prev_m    = (now.replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")

        total_inc = sum(t["amt"] for t in transactions if t["type"] == "Income")
        total_exp = sum(t["amt"] for t in transactions if t["type"] == "Expense")
        balance   = total_inc - total_exp

        m_inc  = sum(t["amt"] for t in transactions if t["type"] == "Income"  and t["date"].startswith(cur_m))
        m_exp  = sum(t["amt"] for t in transactions if t["type"] == "Expense" and t["date"].startswith(cur_m))
        m_net  = m_inc - m_exp

        pm_inc = sum(t["amt"] for t in transactions if t["type"] == "Income"  and t["date"].startswith(prev_m))
        pm_exp = sum(t["amt"] for t in transactions if t["type"] == "Expense" and t["date"].startswith(prev_m))

        cat_totals: dict[str, float] = {}
        for t in transactions:
            if t["type"] == "Expense":
                cat_totals[t["cat"]] = cat_totals.get(t["cat"], 0) + t["amt"]
        top_cat = max(cat_totals, key=cat_totals.get) if cat_totals else None

        tx_count  = len(transactions)
        avg_exp   = (total_exp / tx_count) if tx_count else 0
        sep       = ("  ●  ", TEXT_MUTED)

        if not transactions:
            self._top_items = [{"text": "  ◆ FINANCE TRACKER  —  Add your first transaction to see live stats  ◆  ",
                                 "color": TEXT_SECONDARY, "x": 0}]
            return

        mn = now.strftime("%b %Y")
        bal_col = ACCENT_GREEN if balance >= 0 else ACCENT_RED
        bal_arr = "▲" if balance >= 0 else "▼"
        net_col = ACCENT_GREEN if m_net  >= 0 else ACCENT_RED
        net_arr = "▲" if m_net  >= 0 else "▼"

        raw = [
            ("  ◆ FINANCE TRACKER  ", ACCENT_BLUE), sep,
            (f"NET BALANCE  {bal_arr} ${abs(balance):,.2f}", bal_col), sep,
            (f"TOTAL INCOME  +${total_inc:,.2f}", ACCENT_GREEN), sep,
            (f"TOTAL EXPENSES  -${total_exp:,.2f}", ACCENT_RED), sep,
            (f"{mn} INCOME  +${m_inc:,.2f}", ACCENT_GREEN), sep,
            (f"{mn} EXPENSES  -${m_exp:,.2f}", ACCENT_RED), sep,
            (f"{mn} NET  {net_arr} ${abs(m_net):,.2f}", net_col), sep,
        ]

        if pm_inc > 0:
            pct = ((m_inc - pm_inc) / pm_inc) * 100
            raw += [(f"INCOME MoM  {'▲' if pct>=0 else '▼'} {abs(pct):.1f}%",
                     ACCENT_GREEN if pct >= 0 else ACCENT_RED), sep]
        if pm_exp > 0:
            pct = ((m_exp - pm_exp) / pm_exp) * 100
            raw += [(f"EXPENSES MoM  {'▲' if pct>=0 else '▼'} {abs(pct):.1f}%",
                     ACCENT_RED if pct >= 0 else ACCENT_GREEN), sep]
        if top_cat:
            raw += [(f"TOP CATEGORY  {top_cat.upper()}  ${cat_totals[top_cat]:,.2f}",
                     CATEGORY_COLORS.get(top_cat, ACCENT_BLUE)), sep]
        if avg_exp:
            raw += [(f"AVG TRANSACTION  ${avg_exp:,.2f}", TEXT_SECONDARY), sep]

        raw += [(f"TRANSACTIONS  {tx_count}", ACCENT_BLUE), sep]

        self._top_items = [{"text": t, "color": c, "x": 0} for t, c in raw]

    def _build_bot(self, transactions: list, budgets: dict):
        """Build budget-breach items for the reverse ticker."""
        cur_m = current_month_str()

        # Compute this-month spending per category
        spent: dict[str, float] = {}
        for t in transactions:
            if t["type"] == "Expense" and t["date"].startswith(cur_m):
                spent[t["cat"]] = spent.get(t["cat"], 0) + t["amt"]

        # Find over-budget categories
        breaches = []
        for cat, limit in budgets.items():
            if limit and spent.get(cat, 0) > limit:
                overage = spent[cat] - limit
                pct     = (spent[cat] / limit) * 100
                breaches.append((cat, spent[cat], limit, overage, pct))

        sep = ("  ⬥  ", "#7f1d1d")

        if not breaches:
            if not budgets:
                msg = "  ⚠  Set budgets in the Budget tab to track spending limits here  ⚠  "
            else:
                msg = "  ✓  All categories within budget this month  —  Great work!  ✓  "
            color = TEXT_MUTED if not budgets else "#22543d"
            self._bot_items = [{"text": msg, "color": color, "x": 0}]
            return

        raw = [("  ⚠  BUDGET ALERTS  ", "#ef4444")]
        for cat, s, lim, over, pct in breaches:
            cat_col = CATEGORY_COLORS.get(cat, ACCENT_RED)
            raw.append(sep)
            raw.append((f"{cat.upper()}  ${s:,.2f} spent  /  ${lim:,.2f} limit  "
                         f"▲ ${over:,.2f} OVER  ({pct:.0f}%)", "#fca5a5"))
        raw.append(sep)
        raw.append(("  ⚠  BUDGET ALERTS  ", "#ef4444"))

        self._bot_items = [{"text": t, "color": c, "x": 0} for t, c in raw]

    # ── Private — layout ─────────────────────────────────────────────────

    def _layout_top(self):
        """Items start off right edge, scroll leftward (offset increases)."""
        x = self._cw
        for item in self._top_items:
            item["x"] = x
            x += self._measure(item["text"]) + GAP
        self._top_total = x - self._cw
        self._top_offset = 0

    def _layout_bot(self):
        """Items start off left edge, scroll rightward (offset decreases from negative)."""
        # Place the whole strip starting to the LEFT of the canvas
        # We'll render at position: item["x"] + self._bot_offset
        # where bot_offset starts at 0 and grows, shifting items right
        total_w = sum(self._measure(i["text"]) + GAP for i in self._bot_items)
        # Start strip fully off the left
        x = -total_w
        for item in self._bot_items:
            item["x"] = x
            x += self._measure(item["text"]) + GAP
        self._bot_total = total_w
        self._bot_offset = 0

    def _measure(self, text: str) -> int:
        return len(text) * 8

    # ── Private — animation ───────────────────────────────────────────────

    def _on_resize(self, event):
        self._cw = event.width
        self._layout_top()
        self._layout_bot()

    def _tick(self):
        if not self._running:
            return

        # Top: moves left (offset increases)
        self._top_offset += SPEED
        if self._top_offset > self._top_total + self._cw:
            self._top_offset = 0

        # Bottom: moves right (offset increases, shifts items right)
        self._bot_offset += SPEED
        if self._bot_offset > self._bot_total + self._cw:
            self._bot_offset = 0

        self._redraw()
        self._after_id = self.after(INTERVAL, self._tick)

    def _redraw(self):
        self.delete("all")

        cy_top = BAR_H // 2
        cy_bot = BAR_H + 1 + BAR_H // 2

        # ── Top bar — scrolls LEFT ────────────────────────────────────
        for item in self._top_items:
            x = item["x"] - self._top_offset
            if -400 < x < self._cw + 100:
                self.create_text(x, cy_top,
                    text=item["text"], fill=item["color"],
                    font=FONT_TICKER, anchor="w", tags="t")

        # ── Divider ───────────────────────────────────────────────────
        self.create_line(0, BAR_H, self._cw, BAR_H,
                         fill=BORDER_COLOR, tags="t")

        # Bottom bar background (slightly different shade to distinguish)
        self.create_rectangle(0, BAR_H + 1, self._cw, TOTAL_H,
                              fill="#110a0a", outline="", tags="t")

        # ── Bottom bar — scrolls RIGHT ────────────────────────────────
        for item in self._bot_items:
            x = item["x"] + self._bot_offset
            if -400 < x < self._cw + 100:
                self.create_text(x, cy_bot,
                    text=item["text"], fill=item["color"],
                    font=FONT_TICKER, anchor="w", tags="t")

        # ── Outer borders ─────────────────────────────────────────────
        self.create_line(0, 0, self._cw, 0, fill=BORDER_COLOR, tags="t")
        self.create_line(0, TOTAL_H - 1, self._cw, TOTAL_H - 1,
                         fill=BORDER_COLOR, tags="t")
