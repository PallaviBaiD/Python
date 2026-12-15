"""main.py - the command-line menu (user input, loops, conditionals, error handling)."""

from datetime import date, datetime  # date.today() for budget status; datetime to parse typed dates
from manager import ExpenseManager  # our logic class
from models import CATEGORIES  # the allowed categories
import analysis  # our pandas module

MENU = """
===== Smart Expense Tracker =====
1. Add expense
2. View all expenses
3. Delete expense
4. Search by description
5. Summary by category
6. Analysis report (pandas)
7. Export AI-ready CSV
8. Monthly budget
0. Exit
"""  # triple quotes allow a multi-line string


def ask_float(prompt):  # keep asking until the user types a valid number
    while True:  # infinite loop, left only by 'return'
        try:
            return float(input(prompt))  # input() returns text; float() converts it
        except ValueError:  # typed something like "abc"
            print("Please enter a number.")  # explain and loop again


def ask_category():
    for i, c in enumerate(CATEGORIES, start=1):  # enumerate gives (number, item) pairs
        print(f"  {i}. {c}")  # show numbered options
    while True:
        choice = input("Choose category number: ").strip()  # strip() removes spaces around text
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):  # chained comparison
            return CATEGORIES[int(choice) - 1]  # lists start at 0, so subtract 1
        print("Invalid choice.")


def ask_date():
    text = input("Date (YYYY-MM-DD, Enter for today): ").strip()
    if not text:  # empty string -> use today
        return None  # Expense treats None as "today"
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()  # parse text into a date
    except ValueError:
        print("Bad date format, using today.")
        return None


def add_expense(mgr):
    amount = ask_float("Amount: ")  # get a valid number
    category = ask_category()  # get a valid category
    description = input("Description: ").strip()  # free text
    try:
        e = mgr.add(amount, category, description, ask_date())  # ask manager to create + save
        print("Added:", e)  # uses Expense.__str__
        show_budget(mgr, e.date.year, e.date.month, warn_only=True)  # warn if this pushed us over
    except ValueError as err:  # model raised an error (e.g. amount <= 0)
        print("Error:", err)  # show the message


def show_budget(mgr, year, month, warn_only=False):
    budget, spent, remaining = mgr.budget_status(year, month)  # unpack the 3 returned values
    if budget is None:  # no budget set
        if not warn_only:  # only mention it when the user asked for the status
            print("No budget set. Use option 8 to set one.")
        return
    if remaining < 0:  # over budget
        print(f"WARNING: over budget for {year}-{month:02d} by {-remaining:.2f} "
              f"(spent {spent:.2f} of {budget:.2f})")  # :02d pads month to 2 digits
    elif not warn_only:  # fine, and the user asked to see it
        print(f"{year}-{month:02d}: spent {spent:.2f} of {budget:.2f}, {remaining:.2f} left")
    elif spent >= 0.8 * budget:  # early warning at 80%
        print(f"Heads up: {spent / budget:.0%} of the {year}-{month:02d} budget used.")  # :.0% -> "85%"


def budget_menu(mgr):
    text = input("Monthly budget (Enter to just view status): ").strip()
    if text:  # user typed a value -> set it
        try:
            mgr.set_budget(float(text))
        except ValueError as err:  # covers both "abc" and "-5"
            print("Error:", err)
            return
    today = date.today()  # use the current month for the status
    show_budget(mgr, today.year, today.month)


def view_all(mgr):
    if not mgr.expenses:  # empty list is falsy
        print("No expenses yet.")
        return  # leave the function early
    for e in sorted(mgr.expenses, key=lambda x: x.date):  # oldest first (lambda = tiny function)
        print(e)
    print(f"TOTAL: {mgr.total():.2f}")  # .2f = two decimal places


def delete_expense(mgr):
    try:
        eid = int(input("ID to delete: "))  # convert typed text to integer
    except ValueError:
        print("ID must be a whole number.")
        return
    print("Deleted." if mgr.delete(eid) else "ID not found.")  # conditional expression


def search(mgr):
    results = mgr.search(input("Keyword: "))  # ask manager for matches
    for e in results:
        print(e)
    print(f"{len(results)} match(es).")  # len() = how many items


def summary(mgr):
    for cat, amt in mgr.totals_by_category().items():  # unpack each (key, value) pair
        print(f"{cat:<14} {amt:>10.2f}")


def report(mgr):
    df = analysis.to_dataframe(mgr.expenses)  # build the table
    if df.empty:
        print("No data to analyse.")
        return
    print("\n--- Monthly totals ---\n", analysis.monthly_summary(df))
    print("\n--- Category totals ---\n", analysis.category_summary(df))
    print("\n--- Weekend vs weekday spending ---\n", df.groupby("is_weekend")["amount"].sum())
    outliers = analysis.find_outliers(df)
    print("\n--- Unusually large expenses ---")
    print(outliers[["id", "date", "category", "amount"]] if not outliers.empty else "None found.")


def export(mgr):
    df = analysis.to_dataframe(mgr.expenses)
    if df.empty:
        print("Nothing to export.")
        return
    print("Saved to", analysis.export_csv(df))


def main():
    mgr = ExpenseManager()  # create the manager (loads saved data)
    actions = {  # dictionary mapping menu choice -> function (cleaner than many if/elif)
        "1": add_expense, "2": view_all, "3": delete_expense, "4": search,
        "5": summary, "6": report, "7": export, "8": budget_menu,
    }
    while True:  # main loop: keep showing the menu
        print(MENU)
        choice = input("Select: ").strip()
        if choice == "0":  # exit option
            print("Goodbye!")
            break  # leave the while loop
        action = actions.get(choice)  # .get returns None if the key is missing (no crash)
        if action:
            action(mgr)  # call the chosen function, passing the manager
        else:
            print("Invalid option.")


if __name__ == "__main__":  # True only when run directly (python main.py), not when imported
    main()
