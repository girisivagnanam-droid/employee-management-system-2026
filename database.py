
# import sqlite3


# def connect_db():

#     conn = sqlite3.connect("employee.db")

#     return conn


# def create_table():

#     conn = connect_db()

#     cursor = conn.cursor()

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS employees (
#             emp_id INTEGER PRIMARY KEY,
#             name TEXT NOT NULL,
#             age INTEGER,
#             department TEXT,
#             emp_type TEXT,
#             salary REAL,
#             bonus REAL DEFAULT 0,
#             deduction REAL DEFAULT 0
#         )
#     """)

#     conn.commit()

#     conn.close()

#     print("Employee table created successfully!")


# create_table()


# def insert_employee(emp):

#     conn = connect_db()
#     cursor = conn.cursor()

#     if isinstance(emp, PermanentEmployee):
#         emp_type = "Permanent"
#         bonus = emp.bonus
#         deduction = 0

#     else:
#         emp_type = "Contract"
#         bonus = 0
#         deduction = emp.deduction

#     cursor.execute("""
#         INSERT INTO employees
#         (emp_id, name, age, department, emp_type,
#          salary, bonus, deduction)
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?)
#     """, (
#         emp.get_emp_id(),
#         emp.name,
#         emp.age,
#         emp.department,
#         emp_type,
#         emp.get_salary(),
#         bonus,
#         deduction
#     ))

#     conn.commit()
#     conn.close()

#     print("Employee saved to database!")


import os
import sqlite3


def connect_db():
    try:
        db_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "employee.db"
        )

        conn = sqlite3.connect(db_path,timeout=10)
        return conn

    except sqlite3.Error as e:
        print("Database connection error:", e)
        return None

   


def create_table():
    conn = connect_db()

    if conn is None:
        return False

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                emp_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                department TEXT,
                emp_type TEXT,
                salary REAL,
                bonus REAL DEFAULT 0,
                deduction REAL DEFAULT 0
            )
        """)

        conn.commit()
        return True

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)
        return False

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()

def insert_employee(emp_id, name, age, department,
                    emp_type, salary, bonus=0, deduction=0):
    conn = connect_db()
    if conn is None:
        return False
    cursor = None
    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO employees
            (emp_id, name, age, department, emp_type,
             salary, bonus, deduction)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            emp_id, name, age, department,
            emp_type, salary, bonus, deduction
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError as e:
        conn.rollback()
        print("Database error: Employee ID may already exist.")
        return False

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)
        return False
    
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()


def fetch_all_employees():
    conn = connect_db()

    if conn is None:
        return False, []

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM employees")

        records = cursor.fetchall()

        return True, records

    except sqlite3.Error as e:
        print("Database error:", e)
        return False, []

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()

def search_employee_db(emp_id):

    conn = connect_db()

    if conn is None:
        return False, None

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM employees WHERE emp_id = ?",
            (emp_id,)
        )

        record = cursor.fetchone()

        return True, record

    except sqlite3.Error as e:
        print("Database error:", e)
        return False, None

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()

def update_employee_salary(emp_id, new_salary):
    conn = connect_db()

    if conn is None:
        return 0

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE employees
            SET salary = ?
            WHERE emp_id = ?
        """, (new_salary, emp_id))

        updated = cursor.rowcount

        conn.commit()

        return updated

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)
        return 0

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()

def delete_employee_db(emp_id):
    conn = connect_db()

    if conn is None:
        return 0

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM employees WHERE emp_id = ?",
            (emp_id,)
        )

        deleted = cursor.rowcount

        conn.commit()

        return deleted

    except sqlite3.Error as e:
        conn.rollback()
        print("Database error:", e)
        return 0

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()   

def get_employee_report():
    conn = connect_db()

    if conn is None:
        return None, []

    cursor = None

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN emp_type = 'Permanent' THEN 1 ELSE 0 END),
                SUM(CASE WHEN emp_type = 'Contract' THEN 1 ELSE 0 END),
                AVG(salary),
                MAX(salary),
                MIN(salary),
                SUM(salary + bonus - deduction)
            FROM employees
        """)

        report = cursor.fetchone()

        cursor.execute("""
            SELECT
                department,
                COUNT(*),
                AVG(salary)
            FROM employees
            GROUP BY department
        """)

        department_report = cursor.fetchall()

        return report, department_report

    except sqlite3.Error as e:
        print("Database error:", e)
        return None, []

    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()


   

