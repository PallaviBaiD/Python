"""test_manager.py - automated tests. Run with:  python -m pytest   (or python test_manager.py)"""

import tempfile  # create throw-away files so tests never touch real data
from pathlib import Path
from datetime import date
from manager import ExpenseManager


def make_manager():
    path = Path(tempfile.mkdtemp()) / "test.json"  # a fresh empty temp file location
    return ExpenseManager(path)


def test_add_and_total():
    m = make_manager()
    m.add(10, "Food", "lunch", date(2026, 1, 1))
    m.add(5.5, "Food", "coffee", date(2026, 1, 2))
    assert m.total() == 15.5  # assert = "this must be true, otherwise the test fails"


def test_persistence():
    m = make_manager()
    m.add(20, "Rent", "share")
    assert len(ExpenseManager(m.path).expenses) == 1  # a new manager reads the saved file


def test_delete_and_search():
    m = make_manager()
    e = m.add(8, "Transport", "Bus ticket")
    assert len(m.search("bus")) == 1  # search ignores case
    assert m.delete(e.id) and not m.expenses


def test_invalid_amount():
    m = make_manager()
    try:
        m.add(-1, "Food", "bad")
    except ValueError:
        return  # expected: the error was raised
    raise AssertionError("negative amount should fail")


if __name__ == "__main__":  # allow running without pytest
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
