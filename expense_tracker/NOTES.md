# Smart Expense Tracker - Study Notes

A beginner Python project that grew in layers: text menu -> desktop window -> browser app -> AI helpers.
Every code line has a comment explaining it, so read the code with these notes beside you.

---

## 1. How to run

Open a terminal in the `expense_tracker` folder first.

| What | Command | Notes |
|---|---|---|
| Text menu | `python main.py` | Type a menu number, press Enter |
| Desktop window | `python gui.py` | tkinter (built into Python) |
| Browser app | `python web.py` | Open http://127.0.0.1:5000 |
| Load sample data | `python seed_demo.py` | Only seeds if data file is empty |
| Run tests | `python test_manager.py` | Prints PASS per test |

Turn on real Claude AI (optional): `$env:ANTHROPIC_API_KEY="your-key"` then `python web.py`.
Without a key the AI features use built-in keyword rules.

**Reset everything:** delete `expenses.json` and `budget.json`.

---

## 2. Project map

```
expense_tracker/
  models.py        WHAT an expense is            (class, validation)
  storage.py       Save/load JSON files          (files, exceptions)
  manager.py       Add, delete, search, totals   (logic, collections)
  analysis.py      pandas table + outliers + CSV (data analysis)
  ai.py            Category suggestion, insights (API, fallback)
  main.py          Text menu                     (input, loops)
  gui.py           Desktop window                (tkinter, inheritance)
  web.py           Browser app                   (Flask, JSON API)
  seed_demo.py     Sample data
  test_manager.py  Automated tests
  expenses.json    Your data (created automatically)
  budget.json      Your budget (created automatically)
```

**Rule of the design:** each file depends only on files above it. `main.py`, `gui.py` and `web.py` are
three different "faces" on the same logic, so data added in one shows up in all.

---

## 3. Data flow

```
 You type / click
       |
  main.py / gui.py / web.py     <- user interface (3 versions)
       |
   manager.py  ExpenseManager   <- the rules: validate, add, delete, totals
     |        |
 models.py  storage.py          <- Expense object  <->  JSON file on disk
     |
 analysis.py (pandas)           <- table, month/weekday features, outliers, CSV
 ai.py                          <- category guess, spending insights
```

Saving round trip: `Expense` object -> `to_dict()` -> dict -> `json.dump` -> file.
Loading is the reverse: file -> `json.load` -> dict -> `Expense.from_dict()`.

---

## 4. Python concepts and where to find them

| Concept | Example in the project | File |
|---|---|---|
| Variables, types | `amount = float(...)` | everywhere |
| Constants / tuple | `CATEGORIES = (...)` | models.py |
| Classes, `__init__`, `self` | `class Expense` | models.py |
| `@classmethod` | `Expense.from_dict(...)` | models.py |
| `__str__` | how `print(expense)` looks | models.py |
| Inheritance | `class App(tk.Tk)` | gui.py |
| Raising errors | `raise ValueError(...)` | models.py |
| try / except | bad JSON, bad number input | storage.py, main.py |
| `with open(...)` | auto-closing files | storage.py |
| JSON | `json.load` / `json.dump` | storage.py |
| `pathlib.Path` | `Path(__file__).parent / "x.json"` | storage.py |
| Modules / imports | `import storage`, `from models import Expense` | manager.py |
| Lists, dicts, sets | expense list, `{category: total}`, `outlier_ids` | manager.py, gui.py |
| List comprehension | `[e for e in ... if keyword in ...]` | manager.py |
| Generator expression | `max((e.id for e in ...), default=0)` | manager.py |
| `defaultdict` | totals start at 0.0 automatically | manager.py |
| `sorted` + `lambda` | sort by amount / date | manager.py, main.py |
| `enumerate`, `zip` | numbered menu, column widths | main.py, gui.py |
| f-strings and formats | `{amt:>10.2f}`, `{pct:.0%}` | main.py |
| `datetime` | parse and format dates | models.py, main.py |
| Dict as dispatch table | `actions = {"1": add_expense, ...}` | main.py |
| `if __name__ == "__main__"` | run only when executed directly | main.py, gui.py, web.py |
| pandas | `groupby`, `to_datetime`, `.dt` | analysis.py |
| GUI events | `command=self.add_expense` | gui.py |
| Web routes | `@app.get("/api/state")` | web.py |
| Environment variables | `os.environ.get(...)` | ai.py |
| Graceful fallback | Claude -> rules if it fails | ai.py |
| Testing | `assert`, temp files | test_manager.py |

---

## 5. Key ideas explained simply

**Why a class for an expense?**
An `Expense` bundles amount, category, description and date together, and refuses bad data
(negative amount, unknown category) at the moment it is created.

**Why `to_dict` / `from_dict`?**
JSON can only store basic types (text, numbers, lists, dicts). It cannot store a Python object or a
date, so we convert to simple values to save and rebuild the object when loading.

**Why a manager class?**
Menu, window and web page all need the same operations. Putting them in one place means the logic is
written once and fixed once.

**Why save after every change?**
`_save()` runs after each add/delete, so closing the program never loses data.

**"AI-ready" data (analysis.py)**
Machine-learning models need clean tables with useful columns. We turn the list into a DataFrame, make
dates real dates, and add features: `month`, `weekday`, `is_weekend`. Export to CSV and any ML tool can use it.

**Outlier detection (median + MAD)**
Average and standard deviation get dragged around by huge values, so two big purchases hid each other.
The median ignores extremes. Score = `0.6745 * (amount - median) / MAD`, and above 3.5 means "unusually large".

**Budget warnings**
Spent this month = sum of expenses whose date has this year and month. Heads-up at 80%, warning above 100%.

**AI with a safety net (ai.py)**
1. If an API key exists, ask Claude.
2. Validate the answer (the category must be in our list) because model output is not trusted blindly.
3. If anything fails or there is no key, use local keyword rules.
The app never breaks because of the AI part.

**Web security detail**
In `web.py` the page escapes text (`esc()`) before showing descriptions, so someone typing
`<script>` as a description cannot run code in your browser.

---

## 6. Common mistakes and gotchas

- Run commands from inside the `expense_tracker` folder, or imports like `from models import ...` fail.
- Scripted menu input must match the prompt order. An extra number gets read as the answer to the *next* prompt
  (this once set the budget to 6 by accident).
- Empty list is falsy: `if not mgr.expenses:` means "no expenses".
- `list.remove()` inside a loop is only safe here because we `return` immediately afterwards.
- Dates: JSON stores `"2026-12-15"` as text; `strptime` converts text -> date, `isoformat` goes back.
- The outlier rule needs at least 3 expenses to say anything.

---

## 7. Practice ideas (easy -> hard)

1. Add an **Edit expense** option to the menu.
2. Add a **per-category budget** (for example Food 300 per month).
3. Show a **weekly** summary next to the monthly one.
4. Write tests for `budget_status` and `find_outliers` (only the manager is tested so far).
5. Add a **`@timer` decorator** that prints how long `to_dataframe` takes (decorators).
6. Write a **generator** that yields CSV rows one at a time (generators).
7. Import expenses from a bank CSV file.
8. Predict next month's spending with scikit-learn `LinearRegression`.
9. Replace JSON with **SQLite** (`sqlite3`) and keep the same `ExpenseManager` methods.
10. Add recurring expenses (rent every month).

---

## 8. Quick vocabulary

- **Dict:** key -> value pairs, `{"food": 50}`
- **Tuple:** fixed list, cannot be changed
- **Comprehension:** a one-line loop that builds a list
- **Lambda:** a tiny unnamed function, `lambda x: x.date`
- **DataFrame:** a pandas table
- **API:** a set of URLs/functions a program offers (`/api/state`)
- **JSON:** text format for structured data
- **Fallback:** the plan B used when plan A fails
- **Outlier:** a value far from the normal range
