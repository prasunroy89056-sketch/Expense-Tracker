import csv
import os
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

FILE_NAME = "expenses.csv"
FIELDS = ["Date", "Category", "Amount", "Description"]

DATE_FORMATS = {
    "dddyyyymm (e.g. Sun202612)": "%a%Y%m",
    "YYYY-MM-DD HH:MM:SS": "%Y-%m-%d %H:%M:%S",
    "DD-MM-YYYY": "%d-%m-%Y",
}


def init_file():
    """Create the CSV file with a header row if it does not exist."""
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(FIELDS)


def save_expense(date_str, category, amount, description, date_fmt="%a%Y%m"):
    """Validate the input and append one expense to the CSV file."""
    date_str = date_str.strip()
    category = category.strip().title()
    if not date_str or not category or not amount.strip():
        raise KeyError("Date, category, and amount are required.")

    # Validate date against the selected format
    try:
        datetime.strptime(date_str, date_fmt)
    except ValueError:
        raise ValueError("Invalid date format.")

    value = float(amount)
    if not 0 < value < float("inf"):
        raise ValueError("Amount must be a positive number.")

    with open(FILE_NAME, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([date_str, category, f"{value:.2f}",
                                description.strip()])


def load_expenses():
    """Return all saved expenses as a list of dictionaries."""
    init_file()
    with open(FILE_NAME, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def category_totals():
    """Return the total amount spent in each category."""
    totals = {}
    for row in load_expenses():
        key = row["Category"]
        totals[key] = totals.get(key, 0) + float(row["Amount"])
    return totals


class ExpenseTracker:
    def __init__(self, root):
        root.title("Expense Tracker")
        root.geometry("800x520")

        form = tk.Frame(root, padx=10, pady=10)
        form.pack(fill="x")

        tk.Label(form, text="Category:").grid(row=0, column=0, sticky="w")
        self.category = tk.Entry(form)
        self.category.grid(row=0, column=1, padx=5, pady=3)

        tk.Label(form, text="Amount (₹):").grid(row=0, column=2, sticky="w")
        self.amount = tk.Entry(form)
        self.amount.grid(row=0, column=3, padx=5, pady=3)

        tk.Label(form, text="Description:").grid(row=1, column=0, sticky="w")
        self.description = tk.Entry(form, width=50)
        self.description.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=3)

        tk.Label(form, text="Date Format:").grid(row=2, column=0, sticky="w")
        self.date_format = ttk.Combobox(
            form,
            values=list(DATE_FORMATS.keys()),
            state="readonly",
            width=26,
        )
        self.date_format.current(0)
        self.date_format.grid(row=2, column=1, sticky="w", padx=5, pady=3)
        self.date_format.bind("<<ComboboxSelected>>", self.fill_current_date)

        tk.Label(form, text="Date:").grid(row=2, column=2, sticky="w")
        self.date_entry = tk.Entry(form)
        self.date_entry.grid(row=2, column=3, padx=5, pady=3)
        self.fill_current_date()

        buttons = tk.Frame(root, padx=10)
        buttons.pack(fill="x")
        tk.Button(buttons, text="Add Expense", bg="green", fg="white",
                  command=self.add_expense).pack(side="left")
        tk.Button(buttons, text="Summary by Category", bg="#1976d2",
                  fg="white", command=self.show_summary).pack(side="left", padx=8)
        tk.Button(buttons, text="Exit", bg="red", fg="white",
                  command=root.destroy).pack(side="right")

        box = tk.LabelFrame(root, text="All Expenses", padx=5, pady=5)
        box.pack(fill="both", expand=True, padx=10, pady=10)
        self.table = ttk.Treeview(box, columns=FIELDS, show="headings")
        for name in FIELDS:
            self.table.heading(name, text=name)
            self.table.column(name, width=150)
        self.table.pack(fill="both", expand=True)
        self.view_expenses()

    def fill_current_date(self, event=None):
        """Fill the Date entry with today's date in the selected format."""
        selected_fmt = DATE_FORMATS[self.date_format.get()]
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime(selected_fmt))

    def add_expense(self):
        selected_fmt = DATE_FORMATS[self.date_format.get()]
        try:
            save_expense(
                self.date_entry.get(),
                self.category.get(),
                self.amount.get(),
                self.description.get(),
                selected_fmt,
            )
        except KeyError:
            messagebox.showwarning("Warning", "Please enter date, category, and amount.")
            return
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        for entry in (self.category, self.amount, self.description):
            entry.delete(0, tk.END)
        self.fill_current_date()
        self.view_expenses()
        messagebox.showinfo("Success", "Expense added successfully!")

    def view_expenses(self):
        self.table.delete(*self.table.get_children())
        for row in load_expenses():
            self.table.insert("", tk.END, values=[row[k] for k in FIELDS])

    def show_summary(self):
        totals = category_totals()
        if not totals:
            messagebox.showinfo("Summary", "No expenses recorded yet.")
            return
        lines = [f"{name}: ₹{total:,.2f}" for name, total in totals.items()]
        lines.append(f"\nGrand Total: ₹{sum(totals.values()):,.2f}")
        messagebox.showinfo("Summary by Category", "\n".join(lines))


if __name__ == "__main__":
    init_file()
    window = tk.Tk()
    ExpenseTracker(window)
    window.mainloop()
