"""storage.py - saves and loads expenses from a JSON file (file handling + exceptions)."""

import json  # standard library module to read/write JSON text
from pathlib import Path  # modern, OS-independent way to handle file paths

# Path(__file__) is this file's location; .parent is its folder; "/" joins path parts
DATA_FILE = Path(__file__).parent / "expenses.json"


def load_expenses(path=DATA_FILE):  # function with a default argument value
    """Return a list of dictionaries read from disk (empty list if nothing saved yet)."""
    if not path.exists():  # first run: file does not exist yet
        return []  # nothing to load, so return an empty list
    try:  # try/except catches errors instead of crashing the program
        with open(path, "r", encoding="utf-8") as f:  # 'with' closes the file automatically
            return json.load(f)  # parse JSON text into Python lists/dicts
    except json.JSONDecodeError:  # raised when the file content is not valid JSON
        print("Warning: data file is corrupted. Starting with an empty list.")  # tell the user
        return []  # recover gracefully


BUDGET_FILE = Path(__file__).parent / "budget.json"  # separate small file for the budget setting


def load_budget(path=BUDGET_FILE):
    """Return the monthly budget as a number, or None if not set."""
    if not path.exists():  # never set
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f).get("monthly_budget")  # .get returns None if the key is missing
    except json.JSONDecodeError:  # corrupted file -> treat as not set
        return None


def save_budget(amount, path=BUDGET_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"monthly_budget": amount}, f)  # store as {"monthly_budget": 1500.0}


def save_expenses(expenses, path=DATA_FILE):
    """Write a list of dictionaries to disk."""
    with open(path, "w", encoding="utf-8") as f:  # "w" = write mode (overwrites the file)
        json.dump(expenses, f, indent=2)  # convert to JSON text; indent=2 makes it readable
