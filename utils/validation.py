"""Input validation helpers."""

import datetime
from tkinter import messagebox


def validate_transaction(desc: str, amt_str: str, date_str: str) -> float | None:
    """
    Validate transaction inputs.
    Returns the parsed float amount on success, or None on failure.
    Shows the appropriate dialog on failure.
    """
    if not desc.strip():
        messagebox.showwarning("Input Error", "Please enter a description.")
        return None

    if not amt_str.strip():
        messagebox.showwarning("Input Error", "Please enter a valid amount.")
        return None

    try:
        amt = float(amt_str)
    except ValueError:
        messagebox.showerror("Input Error", "Please enter a valid number.")
        return None

    if amt <= 0:
        messagebox.showwarning("Input Error", "Please enter a valid amount.")
        return None

    try:
        tx_date = datetime.date.fromisoformat(date_str)
    except ValueError:
        messagebox.showerror("Input Error", "Invalid date format.")
        return None

    if tx_date > datetime.date.today():
        messagebox.showwarning("Input Error", "Date cannot be in the future.")
        return None

    return amt
