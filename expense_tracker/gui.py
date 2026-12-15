"""gui.py - desktop window for the expense tracker (tkinter = Python's built-in GUI library)."""

import tkinter as tk  # core GUI toolkit: windows, labels, buttons
from tkinter import ttk, messagebox  # ttk = modern-looking widgets; messagebox = pop-up dialogs
from datetime import date, datetime  # today's date and date parsing
from manager import ExpenseManager  # same logic the text menu uses
from models import CATEGORIES  # allowed categories for the dropdown
import analysis  # pandas helpers (used for outliers and CSV export)

# One colour per category so the bar chart is easy to read. A dict maps name -> colour code.
COLORS = {"Food": "#4C9F70", "Transport": "#3A7CA5", "Rent": "#8E6BBF", "Shopping": "#E08E45",
          "Health": "#D1495B", "Entertainment": "#EDAE49", "Other": "#7A8793"}


class App(tk.Tk):  # our window IS a Tk window (inheritance, an OOP concept)
    def __init__(self):
        super().__init__()  # run the parent class setup first
        self.title("Smart Expense Tracker")  # text in the window's title bar
        self.geometry("1000x640")  # width x height in pixels
        self.minsize(900, 600)  # smallest size the user can shrink to
        self.mgr = ExpenseManager()  # load saved expenses
        self.build_form()  # create the left panel
        self.build_table()  # create the table on the right
        self.build_chart()  # create the chart at the bottom
        self.refresh()  # fill everything with current data

    # ---------- layout ----------
    def build_form(self):
        side = ttk.LabelFrame(self, text="Add expense", padding=10)  # a titled box
        side.grid(row=0, column=0, sticky="ns", padx=10, pady=10)  # place in grid; stretch top-to-bottom

        self.amount = tk.StringVar()  # StringVar = variable linked to an input box
        self.category = tk.StringVar(value=CATEGORIES[0])  # default to first category
        self.desc = tk.StringVar()
        self.date = tk.StringVar(value=date.today().isoformat())  # default to today
        # loop to avoid repeating the same label+entry code four times
        for label, widget in (
            ("Amount", ttk.Entry(side, textvariable=self.amount)),
            ("Category", ttk.Combobox(side, textvariable=self.category, values=CATEGORIES, state="readonly")),
            ("Description", ttk.Entry(side, textvariable=self.desc)),
            ("Date (YYYY-MM-DD)", ttk.Entry(side, textvariable=self.date)),
        ):
            ttk.Label(side, text=label).pack(anchor="w", pady=(6, 0))  # label above its input
            widget.pack(fill="x")  # input stretches to the box width
        ttk.Button(side, text="Add expense", command=self.add_expense).pack(fill="x", pady=10)  # click -> method

        box = ttk.LabelFrame(side, text="Monthly budget", padding=8)  # budget section
        box.pack(fill="x", pady=10)
        self.budget_var = tk.StringVar()
        ttk.Entry(box, textvariable=self.budget_var).pack(fill="x")
        ttk.Button(box, text="Set budget", command=self.set_budget).pack(fill="x", pady=4)
        self.bar = ttk.Progressbar(box, maximum=100)  # visual meter, 0-100
        self.bar.pack(fill="x", pady=4)
        self.budget_label = ttk.Label(box, text="", wraplength=200)  # status text, wraps if long
        self.budget_label.pack(anchor="w")

        ttk.Button(side, text="Export AI-ready CSV", command=self.export).pack(fill="x", pady=(10, 0))

    def build_table(self):
        main = ttk.Frame(self)  # container for search + table
        main.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        top = ttk.Frame(main)
        top.pack(fill="x")
        ttk.Label(top, text="Search:").pack(side="left")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.refresh())  # re-filter on every keystroke
        ttk.Entry(top, textvariable=self.search).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(top, text="Delete selected", command=self.delete_selected).pack(side="right")

        cols = ("id", "date", "category", "amount", "description")  # column keys
        self.tree = ttk.Treeview(main, columns=cols, show="headings", height=14)  # the table widget
        for c, w in zip(cols, (50, 100, 120, 90, 250)):  # zip pairs each column with its width
            self.tree.heading(c, text=c.title())  # header text, e.g. "Date"
            self.tree.column(c, width=w, anchor="e" if c == "amount" else "w")  # numbers right-aligned
        self.tree.tag_configure("outlier", background="#FFE3E3")  # pink row style for big expenses
        self.tree.pack(fill="both", expand=True, pady=6)
        self.total_label = ttk.Label(main, font=("Segoe UI", 12, "bold"))  # big total under the table
        self.total_label.pack(anchor="e")

    def build_chart(self):
        box = ttk.LabelFrame(self, text="Spending by category", padding=6)
        box.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
        self.canvas = tk.Canvas(box, height=210, bg="white", highlightthickness=0)  # drawing surface
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", lambda e: self.draw_chart())  # redraw when window is resized
        self.columnconfigure(1, weight=1)  # right column takes extra width
        self.rowconfigure(0, weight=1)  # top row takes extra height

    # ---------- actions ----------
    def add_expense(self):
        try:
            d = datetime.strptime(self.date.get().strip(), "%Y-%m-%d").date()  # text -> date
            e = self.mgr.add(float(self.amount.get()), self.category.get(), self.desc.get().strip(), d)
        except ValueError as err:  # bad number, bad date, or model validation error
            messagebox.showerror("Invalid input", f"{err}\n\nCheck amount (number) and date (YYYY-MM-DD).")
            return  # stop; don't clear the form
        self.amount.set("")  # clear the inputs for the next entry
        self.desc.set("")
        self.refresh()
        budget, spent, remaining = self.mgr.budget_status(e.date.year, e.date.month)  # check budget
        if budget is not None and remaining < 0:  # went over -> pop-up warning
            messagebox.showwarning("Over budget", f"You are over budget by {-remaining:.2f}")

    def delete_selected(self):
        sel = self.tree.selection()  # tuple of selected row ids
        if not sel:
            messagebox.showinfo("Delete", "Select a row first.")
            return
        expense_id = int(self.tree.item(sel[0])["values"][0])  # first column is the expense id
        if messagebox.askyesno("Confirm", f"Delete expense #{expense_id}?"):  # Yes/No dialog
            self.mgr.delete(expense_id)
            self.refresh()

    def set_budget(self):
        try:
            self.mgr.set_budget(float(self.budget_var.get()))
        except ValueError as err:
            messagebox.showerror("Invalid budget", str(err))
            return
        self.refresh()

    def export(self):
        df = analysis.to_dataframe(self.mgr.expenses)  # pandas table
        if df.empty:
            messagebox.showinfo("Export", "Nothing to export.")
            return
        messagebox.showinfo("Export", f"Saved to {analysis.export_csv(df)}")

    # ---------- drawing ----------
    def refresh(self):
        """Re-read data and update table, totals, budget meter and chart."""
        self.tree.delete(*self.tree.get_children())  # clear all existing rows
        shown = self.mgr.search(self.search.get()) if self.search.get() else self.mgr.expenses  # filter
        df = analysis.to_dataframe(self.mgr.expenses)  # table used for outlier detection
        outlier_ids = set(analysis.find_outliers(df)["id"]) if not df.empty else set()  # set = fast lookup
        for e in sorted(shown, key=lambda x: x.date, reverse=True):  # newest first
            self.tree.insert("", "end", values=(e.id, e.date, e.category, f"{e.amount:.2f}", e.description),
                             tags=("outlier",) if e.id in outlier_ids else ())  # tag big expenses
        self.total_label.config(text=f"Total: {self.mgr.total(shown):.2f}")

        today = date.today()  # budget is shown for the current month
        budget, spent, remaining = self.mgr.budget_status(today.year, today.month)
        if budget is None:
            self.bar["value"] = 0
            self.budget_label.config(text="No budget set.")
        else:
            self.bar["value"] = min(100, spent / budget * 100)  # cap the meter at 100%
            state = "OVER by " + f"{-remaining:.2f}" if remaining < 0 else f"{remaining:.2f} left"
            self.budget_label.config(text=f"{today:%B %Y}: {spent:.2f} / {budget:.2f}\n{state}")
        self.draw_chart()

    def draw_chart(self):
        c = self.canvas
        c.delete("all")  # wipe the old drawing
        data = self.mgr.totals_by_category()  # {category: total}, biggest first
        if not data:
            c.create_text(20, 20, anchor="w", text="No data yet.", fill="#888")
            return
        width = c.winfo_width()  # current canvas width in pixels
        label_w, right_pad, row_h = 110, 90, 26  # layout numbers
        biggest = max(data.values())  # longest bar corresponds to this value
        for i, (cat, amt) in enumerate(data.items()):  # one horizontal bar per category
            y = 10 + i * row_h  # vertical position of this row
            length = (width - label_w - right_pad) * amt / biggest  # bar length scaled to the biggest
            c.create_text(label_w - 8, y + 9, anchor="e", text=cat)  # category name
            c.create_rectangle(label_w, y, label_w + length, y + 18, fill=COLORS.get(cat, "#999"), width=0)  # bar
            c.create_text(label_w + length + 6, y + 9, anchor="w", text=f"{amt:.2f}")  # value


if __name__ == "__main__":  # run only when executed directly
    App().mainloop()  # create the window and keep it open, waiting for clicks
