"""
Local persistence — saves all transactions and budgets to a JSON file
in the same directory as the application so data survives between sessions.

File: finance_data.json  (sits next to main.py)

Schema:
{
  "version": 1,
  "transactions": [ { id, type, desc, amt, cat, date, note }, ... ],
  "budgets":      { "Food": 200.0, "Housing": null, ... }
}
"""

import json
import os
import datetime
from pathlib import Path


# Always save next to main.py, wherever the app lives
_DATA_FILE = Path(__file__).resolve().parent.parent / "finance_data.json"

_SCHEMA_VERSION = 1


# ── Public API ────────────────────────────────────────────────────────────────

def save(transactions: list, budgets: dict) -> str:
    """
    Persist transactions and budgets to disk.
    Returns the ISO timestamp string of when the save happened.
    Raises IOError on failure (caller should catch and show a dialog).
    """
    payload = {
        "version":      _SCHEMA_VERSION,
        "saved_at":     datetime.datetime.now().isoformat(timespec="seconds"),
        "transactions": [_serialise_tx(t) for t in transactions],
        "budgets":      budgets,
    }
    with open(_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return payload["saved_at"]


def load() -> tuple[list, dict]:
    """
    Load transactions and budgets from disk.
    Returns (transactions, budgets).
    Returns ([], {}) if the file doesn't exist yet (first run).
    Raises ValueError if the file is present but malformed.
    """
    if not _DATA_FILE.exists():
        return [], {}

    with open(_DATA_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    if not isinstance(raw, dict):
        raise ValueError("Corrupt data file — not a JSON object.")

    transactions = [_deserialise_tx(t) for t in raw.get("transactions", [])]
    budgets      = raw.get("budgets", {})

    # Convert any string-keyed budget values back correctly
    budgets = {k: (float(v) if v is not None else None)
               for k, v in budgets.items()}

    return transactions, budgets


def data_file_path() -> Path:
    return _DATA_FILE


def last_saved_at() -> str | None:
    """
    Read only the saved_at timestamp without loading everything.
    Returns None if the file doesn't exist.
    """
    if not _DATA_FILE.exists():
        return None
    try:
        with open(_DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return raw.get("saved_at")
    except Exception:
        return None


# ── Helpers ───────────────────────────────────────────────────────────────────

def _serialise_tx(t: dict) -> dict:
    """Ensure all fields are JSON-safe primitives."""
    return {
        "id":   int(t["id"]),
        "type": str(t["type"]),
        "desc": str(t["desc"]),
        "amt":  float(t["amt"]),
        "cat":  str(t["cat"]),
        "date": str(t["date"]),
        "note": str(t.get("note", "")),
    }


def _deserialise_tx(raw: dict) -> dict:
    """Rebuild a transaction dict from raw JSON, with safe defaults."""
    return {
        "id":   int(raw.get("id", id(object()))),
        "type": str(raw.get("type", "Expense")),
        "desc": str(raw.get("desc", "")),
        "amt":  float(raw.get("amt", 0.0)),
        "cat":  str(raw.get("cat", "Other")),
        "date": str(raw.get("date", datetime.date.today().isoformat())),
        "note": str(raw.get("note", "")),
    }
