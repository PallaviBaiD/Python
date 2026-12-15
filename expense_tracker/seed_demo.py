"""seed_demo.py - fills expenses.json with sample data so you can try every menu option."""

from datetime import date  # build dates for the sample rows
from manager import ExpenseManager  # reuse our own logic instead of writing JSON by hand

# Each tuple is (amount, category, description, date). A list of tuples = simple table of data.
DEMO = [
    (1200, "Rent", "December rent", date(2026, 12, 1)),
    (45.50, "Food", "Groceries", date(2026, 12, 2)),
    (12.00, "Transport", "Metro card top-up", date(2026, 12, 2)),
    (18.75, "Food", "Lunch with team", date(2026, 12, 3)),
    (60.00, "Entertainment", "Concert tickets", date(2026, 12, 5)),
    (32.40, "Food", "Weekend brunch", date(2026, 12, 6)),
    (25.00, "Health", "Pharmacy", date(2026, 12, 8)),
    (15.00, "Transport", "Taxi to airport", date(2026, 12, 9)),
    (89.99, "Shopping", "Running shoes", date(2026, 12, 10)),
    (38.20, "Food", "Groceries", date(2026, 12, 12)),
    (14.50, "Entertainment", "Movie night", date(2026, 12, 13)),
    (22.00, "Food", "Dinner out", date(2026, 12, 14)),
    (950.00, "Shopping", "New laptop", date(2026, 12, 14)),
]

mgr = ExpenseManager()  # loads whatever is already saved
if mgr.expenses:  # don't duplicate if data already exists
    print(f"Data already has {len(mgr.expenses)} expenses - not seeding.")
else:
    for amount, category, desc, d in DEMO:  # unpack each tuple into 4 variables
        mgr.add(amount, category, desc, d)  # add + save
    print(f"Seeded {len(DEMO)} demo expenses.")
