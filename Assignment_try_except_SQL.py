from employee_db import EmployeeDB

def main():
    with EmployeeDB("employee.db") as db:
        # Create table
        db.create_employee_table()

        # Insert some records
        emp1 = db.insert_employee("Suresh", 28, "Engineering")
        emp2 = db.insert_employee("Ramesh", 32, "Accounts")

        # Fetch and show rows
        print("\n--- Employees List ---")
        employees = db.fetch_employees()
        for row in employees:
            print(row)

        # Update demo
        db.update_employee(emp1, age=29)

        # Delete demo
        db.delete_employee(emp2)

        # Show final data
        print("\n--- After Update/Delete ---")
        print(db.fetch_employees())


if __name__ == "__main__":
    main()
