import sqlite3

DB_NAME = "students.db"


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            grade TEXT NOT NULL,
            email TEXT,
            phone TEXT
        )
    """)

    conn.commit()
    conn.close()


def input_required(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        print("This field is required.")


def input_age(message):
    while True:
        try:
            age = int(input(message))
            if age > 0:
                return age
            print("Age must be greater than 0.")
        except ValueError:
            print("Please enter a valid number.")


def add_student():
    print("\n--- Add Student ---")

    roll_no = input_required("Enter Roll No: ")
    name = input_required("Enter Name: ")
    age = input_age("Enter Age: ")
    grade = input_required("Enter Grade/Class: ")
    email = input("Enter Email: ").strip()
    phone = input("Enter Phone: ").strip()

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students (roll_no, name, age, grade, email, phone)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (roll_no, name, age, grade, email, phone))

        conn.commit()
        print("Student added successfully.")

    except sqlite3.IntegrityError:
        print("Error: Roll number already exists.")

    finally:
        conn.close()


def view_students():
    print("\n--- Student List ---")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY id")
    students = cursor.fetchall()

    conn.close()

    if not students:
        print("No student records found.")
        return

    print_table(students)


def search_student():
    print("\n--- Search Student ---")

    keyword = input_required("Enter Roll No, Name, or Grade to search: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE roll_no LIKE ? OR name LIKE ? OR grade LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

    students = cursor.fetchall()
    conn.close()

    if students:
        print_table(students)
    else:
        print("No matching student found.")


def update_student():
    print("\n--- Update Student ---")

    roll_no = input_required("Enter Roll No of student to update: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
    student = cursor.fetchone()

    if not student:
        print("Student not found.")
        conn.close()
        return

    print("\nLeave blank to keep existing value.")

    name = input(f"Enter New Name [{student['name']}]: ").strip()
    age_input = input(f"Enter New Age [{student['age']}]: ").strip()
    grade = input(f"Enter New Grade/Class [{student['grade']}]: ").strip()
    email = input(f"Enter New Email [{student['email']}]: ").strip()
    phone = input(f"Enter New Phone [{student['phone']}]: ").strip()

    name = name if name else student["name"]
    grade = grade if grade else student["grade"]
    email = email if email else student["email"]
    phone = phone if phone else student["phone"]

    if age_input:
        try:
            age = int(age_input)
            if age <= 0:
                print("Age must be greater than 0.")
                conn.close()
                return
        except ValueError:
            print("Invalid age.")
            conn.close()
            return
    else:
        age = student["age"]

    cursor.execute("""
        UPDATE students
        SET name = ?, age = ?, grade = ?, email = ?, phone = ?
        WHERE roll_no = ?
    """, (name, age, grade, email, phone, roll_no))

    conn.commit()
    conn.close()

    print("Student updated successfully.")


def delete_student():
    print("\n--- Delete Student ---")

    roll_no = input_required("Enter Roll No of student to delete: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
    student = cursor.fetchone()

    if not student:
        print("Student not found.")
        conn.close()
        return

    confirm = input(f"Are you sure you want to delete {student['name']}? (y/n): ").lower()

    if confirm == "y":
        cursor.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))
        conn.commit()
        print("Student deleted successfully.")
    else:
        print("Delete cancelled.")

    conn.close()


def print_table(students):
    headers = ["ID", "Roll No", "Name", "Age", "Grade", "Email", "Phone"]

    rows = []
    for student in students:
        rows.append([
            str(student["id"]),
            student["roll_no"],
            student["name"],
            str(student["age"]),
            student["grade"],
            student["email"] or "",
            student["phone"] or ""
        ])

    widths = []
    for i, header in enumerate(headers):
        max_width = len(header)
        for row in rows:
            max_width = max(max_width, len(row[i]))
        widths.append(max_width)

    row_format = " | ".join(f"{{:<{w}}}" for w in widths)
    separator = "-+-".join("-" * w for w in widths)

    print(row_format.format(*headers))
    print(separator)

    for row in rows:
        print(row_format.format(*row))


def main_menu():
    create_table()

    while True:
        print("\n========== Student Management System ==========")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            print("Thank you for using Student Management System.")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main_menu()
