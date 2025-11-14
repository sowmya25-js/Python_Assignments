# -------------------------------------------
# Employee Performance Analytics System
# -------------------------------------------

def read_file(filename):
    """Reads all lines from the file."""
    try:
        with open(filename, "r") as f:
            return f.readlines()
    except FileNotFoundError:
        print("Error: Input file not found!")
        return []


def log_error(line, message):
    """Logs invalid rows into error_log.txt."""
    with open("error_log.txt", "a") as log:
        log.write(f'Invalid row: "{line.strip()}" -> {message}\n')


def validate_record(line):
    """Validates a single record and returns (valid, data/reason)."""
    parts = [p.strip() for p in line.split(",")]

    # Must have exactly 4 values
    if len(parts) != 4:
        return False, "Incorrect number of fields"

    emp_id, name, dept, rating = parts

    # Validate ID
    if not emp_id.isnumeric():
        return False, "EmployeeID is not numeric"

    # Validate Name
    if name == "":
        return False, "EmployeeName is empty"

    # Validate Department
    if dept == "":
        return False, "Department is empty"

    # Validate Rating
    try:
        rating = float(rating)
        if not (1.0 <= rating <= 5.0):
            return False, "Rating out of valid range (1.0–5.0)"
    except ValueError:
        return False, "Rating is not a valid float"

    return True, {
        "id": int(emp_id),
        "name": name,
        "dept": dept,
        "rating": rating
    }


def process_records(records):
    """Processes valid records and returns summary data."""
    dept_ratings = {}
    top_employee = None

    for r in records:
        dept = r["dept"]

        # Collect ratings department-wise
        if dept not in dept_ratings:
            dept_ratings[dept] = []
        dept_ratings[dept].append(r["rating"])

        # Find top performer
        if top_employee is None or r["rating"] > top_employee["rating"]:
            top_employee = r

    return dept_ratings, top_employee


def write_summary(valid_count, dept_ratings, top_employee):
    """Writes final report to performance_summary.txt"""
    with open("performance_summary.txt", "w") as f:
        f.write(f"Total Valid Employees: {valid_count}\n")
        f.write("Average Ratings by Department:\n")

        for dept, ratings in dept_ratings.items():
            avg = sum(ratings) / len(ratings)
            f.write(f"{dept}: {avg:.2f}\n")

        f.write("\nTop Performer:\n")
        f.write(f"Employee Name: {top_employee['name']}\n")
        f.write(f"Department: {top_employee['dept']}\n")
        f.write(f"Rating: {top_employee['rating']}\n")


# -------------------------------------------
# MAIN PROGRAM
# -------------------------------------------
def main():
    lines = read_file("employee_performance.txt")
    valid_records = []

    # Clear previous logs
    open("error_log.txt", "w").close()

    for line in lines:
        if line.strip() == "":
            continue

        valid, result = validate_record(line)

        if valid:
            valid_records.append(result)
        else:
            log_error(line, result)

    # If no valid employees
    if not valid_records:
        print("No valid employee records found.")
        return

    dept_ratings, top_employee = process_records(valid_records)
    write_summary(len(valid_records), dept_ratings, top_employee)

    print("Processing completed successfully!")
    print("Generated files: performance_summary.txt, error_log.txt")


if __name__ == "__main__":
    main()
