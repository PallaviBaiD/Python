"""models.py - defines WHAT an expense is (the data), using a class (OOP concept)."""

from datetime import date, datetime  # import tools for working with dates from Python's standard library

# Fixed list of allowed categories. A tuple is immutable (cannot be changed) - good for constants.
CATEGORIES = ("Food", "Transport", "Rent", "Shopping", "Health", "Entertainment", "Other")


class Expense:  # 'class' creates a blueprint; each Expense object is one spending record
    """One spending record."""

    def __init__(self, amount, category, description, expense_date=None, expense_id=None):
        # __init__ runs automatically when you write Expense(...); 'self' is the new object itself
        if amount <= 0:  # validation: money spent must be positive
            raise ValueError("Amount must be greater than 0")  # raise an error to stop bad data
        if category not in CATEGORIES:  # 'in' checks membership in the tuple
            raise ValueError(f"Category must be one of {CATEGORIES}")  # f-string inserts the variable
        self.amount = float(amount)  # store the amount as a decimal number on the object
        self.category = category  # store the category
        self.description = description  # store the text note
        self.date = expense_date or date.today()  # use given date, or (if None) today's date
        self.id = expense_id  # id is assigned later by the manager (None for now)

    def to_dict(self):  # convert object -> dictionary so it can be saved as JSON
        return {  # a dict holds key: value pairs
            "id": self.id,  # the unique number
            "amount": self.amount,  # money value
            "category": self.category,  # category text
            "description": self.description,  # note text
            "date": self.date.isoformat(),  # date -> string like "2026-12-15" (JSON can't store dates)
        }

    @classmethod  # a classmethod belongs to the class, not to one object; used as an alternative constructor
    def from_dict(cls, data):  # 'cls' is the class itself (Expense); data is a dictionary
        return cls(  # build and return a new Expense using the saved values
            amount=data["amount"],  # read amount from the dict
            category=data["category"],  # read category
            description=data["description"],  # read description
            expense_date=datetime.strptime(data["date"], "%Y-%m-%d").date(),  # string -> date object
            expense_id=data["id"],  # read id
        )

    def __str__(self):  # defines how print(expense) looks
        # :<4 left-aligns in 4 chars, :>9.2f right-aligns a float with 2 decimals in 9 chars
        return f"#{self.id:<4} {self.date}  {self.category:<14} {self.amount:>9.2f}  {self.description}"
