import json
import os
import time
import calendar
from datetime import datetime

# ===== Decorator for Logging & Timing =====
def log_and_time(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        duration = end_time - start_time

        log_entry = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Function '{func.__name__}' executed in {duration:.4f}s\n"
        with open("app_log.txt", "a") as log_file:
            log_file.write(log_entry)

        print(f"✅ {func.__name__} executed in {duration:.4f}s\n")
        return result
    return wrapper

# ===== Helper: Load & Save JSON =====
def load_expenses():
    if not os.path.exists("expenses.json"):
        return []
    try:
        with open("expenses.json", "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("⚠️ Corrupted data found. Creating new file.")
        return []

def save_expenses(expenses):
    with open("expenses.json", "w") as f:
        json.dump(expenses, f, indent=4)

# ===== 1. Add Expense =====
@log_and_time
def add_expense():
    date_input = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
    if not date_input:
        date_input = datetime.today().strftime("%Y-%m-%d")
    else:
        try:
            datetime.strptime(date_input, "%Y-%m-%d")
        except ValueError:
            print("❌ Invalid date format. Use YYYY-MM-DD.")
            return

    category = input("Enter category (Food, Travel, Shopping, Bills, etc.): ").strip().title()
    try:
        amount = float(input("Enter amount: "))
    except ValueError:
        print("❌ Invalid amount. Please enter a numeric value.")
        return

    description = input("Enter description (optional): ").strip()

    expenses = load_expenses()
    expenses.append({
        "date": date_input,
        "category": category,
        "amount": amount,
        "description": description
    })
    save_expenses(expenses)
    print("✅ Expense added successfully!")

# ===== 2. View All Expenses =====
@log_and_time
def view_expenses():
    expenses = load_expenses()
    if not expenses:
        print("No expenses found.")
        return

    expenses.sort(key=lambda x: datetime.strptime(x["date"], "%Y-%m-%d"))

    print("\n📅 All Expenses:")
    print("-" * 50)
    total = 0
    for e in expenses:
        print(f"{e['date']} | {e['category']:<10} | ₹{e['amount']:<8.2f} | {e['description']}")
        total += e["amount"]
    print("-" * 50)
    print(f"💰 Total Expenditure: ₹{total:.2f}")

# ===== 3. Generate Monthly Summary =====
@log_and_time
def generate_monthly_summary():
    try:
        month, year = map(int, input("Enter month and year (MM YYYY): ").split())
    except ValueError:
        print("❌ Invalid input. Example: 11 2025")
        return

    expenses = load_expenses()
    if not expenses:
        print("No expenses found.")
        return

    summary = {}
    for e in expenses:
        date_obj = datetime.strptime(e["date"], "%Y-%m-%d")
        if date_obj.month == month and date_obj.year == year:
            summary[e["category"]] = summary.get(e["category"], 0) + e["amount"]

    if not summary:
        print("No expenses found for this month.")
        return

    month_name = calendar.month_name[month]
    print(f"\n🧾 Monthly Summary: {month_name} {year}")
    print("-" * 40)
    total = 0
    for cat, amt in summary.items():
        print(f"{cat}: ₹{amt:.2f}")
        total += amt
    print("-" * 40)
    print(f"Total: ₹{total:.2f}")

    filename = f"summary_{month_name}_{year}.json"
    with open(filename, "w") as f:
        json.dump(summary, f, indent=4)
    print(f"📁 Summary exported to '{filename}'")

# ===== Menu =====
def main():
    while True:
        print("\n===== Smart Expense Tracker =====")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Generate Monthly Summary")
        print("4. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            generate_monthly_summary()
        elif choice == "4":
            print("👋 Exiting... Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
