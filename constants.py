"""Shared constants — dark minimalist theme."""

import datetime

# ── Categories ────────────────────────────────────────────────────────────────
CATEGORIES = [
    "Food", "Housing", "Transport", "Entertainment",
    "Health", "Shopping", "Utilities", "Salary", "Other",
]
EXPENSE_CATEGORIES = [c for c in CATEGORIES if c != "Salary"]

CATEGORY_COLORS = {
    "Food":          "#4ade80",
    "Housing":       "#60a5fa",
    "Transport":     "#fbbf24",
    "Entertainment": "#f472b6",
    "Health":        "#34d399",
    "Shopping":      "#fb923c",
    "Utilities":     "#a78bfa",
    "Salary":        "#4ade80",
    "Other":         "#94a3b8",
}

# ── Dark palette ──────────────────────────────────────────────────────────────
BG_DARK      = "#0d1117"
BG_SURFACE   = "#161b22"
BG_ELEVATED  = "#1c2128"
BG_SIDEBAR   = "#0d1117"
BORDER_COLOR = "#30363d"

ACCENT_GREEN = "#4ade80"
ACCENT_RED   = "#f87171"
ACCENT_BLUE  = "#60a5fa"
ACCENT_DIM   = "#3d4451"

TEXT_PRIMARY   = "#e6edf3"
TEXT_SECONDARY = "#8b949e"
TEXT_MUTED     = "#484f58"

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_TITLE  = ("Helvetica", 18, "bold")
FONT_LARGE  = ("Helvetica", 14, "bold")
FONT_MED    = ("Helvetica", 11, "bold")
FONT_NORMAL = ("Helvetica", 10)
FONT_SMALL  = ("Helvetica", 9)
FONT_MONO   = ("Courier", 10)
FONT_TICKER = ("Helvetica", 11, "bold")

# Legacy aliases for modules not yet updated
WHITE      = BG_DARK
CARD_BG    = BG_SURFACE
INCOME_FG  = ACCENT_GREEN
EXPENSE_FG = ACCENT_RED
INCOME_BG  = "#1a2e1a"
EXPENSE_BG = "#2e1a1a"
ALERT_BG   = "#2e1a1a"
ALERT_FG   = ACCENT_RED
BORDER     = BORDER_COLOR
FONT_BOLD  = FONT_MED


def today_str() -> str:
    return datetime.date.today().isoformat()

def current_month_str() -> str:
    return datetime.date.today().strftime("%Y-%m")
