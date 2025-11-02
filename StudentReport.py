def read_marks(filename):
    """Reads marks.txt and returns a dictionary of student data."""
    students = {}
    try:
        with open(filename, 'r') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                try:
                    student_id, name, subject, marks = line.split(',')
                    student_id = int(student_id)
                    marks = int(marks)

                    if student_id not in students:
                        students[student_id] = {'name': name, 'subjects': {}}
                    students[student_id]['subjects'][subject] = marks

                except ValueError:
                    print(f"Skipping malformed line: {line}")
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
    return students


def generate_report(students):
    """Generates report data for each student."""
    report = []
    for student_id, data in students.items():
        subjects = data['subjects']
        total = sum(subjects.values())
        avg = total / len(subjects)
        highest_subject = max(subjects, key=subjects.get)
        lowest_subject = min(subjects, key=subjects.get)

        report.append({
            'id': student_id,
            'name': data['name'],
            'total': total,
            'average': avg,
            'highest': (highest_subject, subjects[highest_subject]),
            'lowest': (lowest_subject, subjects[lowest_subject])
        })

    # Sort by average marks (descending)
    report.sort(key=lambda x: x['average'], reverse=True)
    return report


def write_summary(report, output_file):
    """Writes the summary report to report.txt."""
    with open(output_file, 'w') as file:
        for r in report:
            file.write(f"Student ID: {r['id']}\n")
            file.write(f"Name: {r['name']}\n")
            file.write(f"Total Marks: {r['total']}\n")
            file.write(f"Average Marks: {r['average']:.2f}\n")
            file.write(f"Highest Scored Subject: {r['highest'][0]} ({r['highest'][1]})\n")
            file.write(f"Lowest Scored Subject: {r['lowest'][0]} ({r['lowest'][1]})\n")
            file.write("--------------------------------------\n")


# Main Program
if __name__ == "__main__":
    students_data = read_marks("marks.txt")
    if students_data:
        report_data = generate_report(students_data)
        write_summary(report_data, "report.txt")
        print("Report generated successfully as report.txt")
