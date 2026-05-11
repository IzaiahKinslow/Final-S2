"""Entry point for Finance Tracker."""

import tkinter as tk
from tracker import FinanceTracker

if __name__ == "__main__":
    root = tk.Tk()
    app  = FinanceTracker(root)

    # Global keyboard shortcut: H = toggle input panel
    root.bind("<h>", lambda e: app._toggle_header())
    root.bind("<H>", lambda e: app._toggle_header())

    root.mainloop()
