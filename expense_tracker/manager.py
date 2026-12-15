"""manager.py - business logic: add, delete, search, summarize (collections, loops, comprehensions)."""

from collections import defaultdict  # dict that creates missing keys automatically
from models import Expense  # import our class from models.py
import storage  # import our own module; use as storage.function()


class ExpenseManager:  # one object that manages the whole list of expenses
    def __init__(self, path=storage.DATA_FILE):
        self.path = path  # remember which file to use
        # list comprehension: build a list of Expense objects from saved dictionaries
        self.expenses = [Expense.from_dict(d) for d in storage.load_expenses(path)]

    def _next_id(self):  # leading underscore = "private helper, for internal use"
        # max(..., default=0) avoids an error when the list is empty
        return max((e.id for e in self.expenses), default=0) + 1  # generator expression + 1

    def _save(self):
        # convert every Expense object to a dict, then write them all to disk
        storage.save_expenses([e.to_dict() for e in self.expenses], self.path)

    def add(self, amount, category, description, expense_date=None):
        expense = Expense(amount, category, description, expense_date, self._next_id())  # create object
        self.expenses.append(expense)  # add it to the end of the list
        self._save()  # persist immediately so nothing is lost
        return expense  # give it back to the caller

    def delete(self, expense_id):
        for e in self.expenses:  # loop through every expense
            if e.id == expense_id:  # found the one to remove
                self.expenses.remove(e)  # remove it from the list
                self._save()  # persist the change
                return True  # report success
        return False  # loop finished without a match

    def search(self, keyword):
        keyword = keyword.lower()  # lower-case so search ignores capital letters
        # comprehension with a condition: keep only matching expenses
        return [e for e in self.expenses if keyword in e.description.lower()]

    def filter_by_category(self, category):
        return [e for e in self.expenses if e.category == category]  # keep same-category items

    def total(self, items=None):
        items = self.expenses if items is None else items  # default to all expenses
        return sum(e.amount for e in items)  # add up all amounts

    def set_budget(self, amount):
        if amount <= 0:  # a budget must be a positive amount
            raise ValueError("Budget must be greater than 0")
        storage.save_budget(amount)  # persist it

    def budget_status(self, year, month):
        """Return (budget, spent, remaining) for a month; budget is None if not set."""
        budget = storage.load_budget()  # read saved budget
        # sum only expenses whose date falls in the requested year and month
        spent = sum(e.amount for e in self.expenses if e.date.year == year and e.date.month == month)
        remaining = None if budget is None else budget - spent  # negative = over budget
        return budget, spent, remaining

    def totals_by_category(self):
        result = defaultdict(float)  # missing keys start at 0.0 automatically
        for e in self.expenses:  # go through each expense
            result[e.category] += e.amount  # add its amount to its category's total
        # sorted(...) with a lambda: biggest spending first; reverse=True = descending
        return dict(sorted(result.items(), key=lambda kv: kv[1], reverse=True))
