import sqlite3

def initialize_db():
    db = sqlite3.connect("staff_records.db")

    db.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            emp_no INTEGER PRIMARY KEY,
            emp_name TEXT NOT NULL,
            dept TEXT NOT NULL,
            pay REAL NOT NULL
        )
    """)

    db.commit()
    return db

def insert_employee(db):
    try:
        emp_no = int(input("Employee Number: "))
        emp_name = input("Employee Name: ")
        dept = input("Department: ")
        pay = float(input("Salary Amount: "))

        query = """
            INSERT INTO staff(emp_no, emp_name, dept, pay)
            VALUES (?, ?, ?, ?)
        """

        db.execute(query, (emp_no, emp_name, dept, pay))
        db.commit()
        print("Record saved successfully.")

    except ValueError:
        print("Invalid data entered.")

    except sqlite3.IntegrityError:
        print("Employee number already exists.")

def display_employees(db):
    records = db.execute("SELECT * FROM staff").fetchall()

    if not records:
        print("No records available.")
        return

    print("\n========== EMPLOYEE LIST ==========")
    for row in records:
        print(f"""
Employee No : {row[0]}
Name        : {row[1]}
Department  : {row[2]}
Salary      : {row[3]}
-----------------------------------
""")

def update_employee(db):
    try:
        emp_no = int(input("Enter Employee Number to modify: "))
        check = db.execute(
            "SELECT * FROM staff WHERE emp_no = ?",
            (emp_no,)
        ).fetchone()

        if not check:
            print("Employee not found.")
            return

        new_name = input("New Name: ")
        new_dept = input("New Department: ")
        new_pay = float(input("New Salary: "))

        db.execute(
            """
            UPDATE staff
            SET emp_name=?, dept=?, pay=?
            WHERE emp_no=?
            """,
            (new_name, new_dept, new_pay, emp_no)
        )

        db.commit()
        print("Record updated successfully.")

    except ValueError:
        print("Please enter valid values.")

def delete_employee(db):
    try:
        emp_no = int(input("Employee Number to remove: "))
        result = db.execute(
            "DELETE FROM staff WHERE emp_no=?",
            (emp_no,)
        )
        db.commit()

        if result.rowcount:
            print("Employee deleted successfully.")
        else:
            print("Employee not found.")

    except ValueError:
        print("Invalid Employee Number.")

def menu():
    db = initialize_db()

    while True:
        print("\n====== STAFF MANAGEMENT SYSTEM ======")
        print("1. Add Employee")
        print("2. Show Employees")
        print("3. Update Employee")
        print("4. Remove Employee")
        print("5. Quit")
        option = input("Select Option: ")
        if option == "1":
            insert_employee(db)

        elif option == "2":
            display_employees(db)

        elif option == "3":
            update_employee(db)

        elif option == "4":
            delete_employee(db)

        elif option == "5":
            db.close()
            print("Program Closed.")
            break

        else:
            print("Please choose a valid option.")

menu()