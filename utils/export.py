"""CSV export logic."""

import csv
from tkinter import messagebox, filedialog


def export_to_csv(transactions: list) -> None:
    """Open a save dialog and write all transactions to a CSV file."""
    if not transactions:
        messagebox.showwarning("Export", "No transactions to export.")
        return

    filepath = filedialog.asksaveasfilename(
        defaultextension=".csv",
        initialfile="transactions.csv",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        title="Save Transactions",
    )

    if not filepath:
        return  # User cancelled

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Type", "Category", "Description", "Amount", "Note"])
        for t in transactions:
            amount = t["amt"] if t["type"] == "Income" else -t["amt"]
            writer.writerow([
                t["date"],
                t["type"],
                t["cat"],
                t["desc"],
                f"{amount:.2f}",
                t["note"],
            ])

    messagebox.showinfo("Export", f"Transactions exported to:\n{filepath}")
