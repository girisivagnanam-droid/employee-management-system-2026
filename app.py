

import math

from flask import Flask, render_template, request, redirect, url_for

from database import (
    create_table,
    get_employee_report,
    insert_employee,
    fetch_all_employees,
    search_employee_db,
    update_employee_salary,
    delete_employee_db
)

app = Flask(__name__)

DB_READY = create_table()


@app.route("/")
def home():

    if not DB_READY:
        return "Database connection failed!"

    report, department_report = get_employee_report()

    if report is None:
        return "Unable to generate employee report!"

    return render_template(
        "index.html",
        report=report,
        department_report=department_report
    )


@app.route("/add-employee", methods=["GET", "POST"])
def add_employee():

    if not DB_READY:
        return "Database connection failed!"

    if request.method == "POST":

        try:
            emp_id = int(request.form["emp_id"])
            name = request.form["name"].strip()
            age = int(request.form["age"])
            department = request.form["department"].strip()
            emp_type = request.form["emp_type"]
            salary = float(request.form["salary"])

            if emp_id <= 0:
                raise ValueError("Employee ID must be positive.")

            if not name or not name.replace(" ", "").isalpha():
                raise ValueError("Enter a valid employee name.")

            if not 18 <= age <= 100:
                raise ValueError("Age must be between 18 and 100.")

            if not department or not department.replace(" ", "").isalpha():
                raise ValueError("Enter a valid department.")

            if not math.isfinite(salary) or salary <= 0:
                raise ValueError("Salary must be a positive amount.")

            if emp_type == "Permanent":

                bonus = float(request.form["bonus"])
                deduction = 0

                if not math.isfinite(bonus) or bonus < 0:
                    raise ValueError("Bonus cannot be negative.")

            elif emp_type == "Contract":

                deduction = float(request.form["deduction"])
                bonus = 0

                if not math.isfinite(deduction) or deduction < 0:
                    raise ValueError("Deduction cannot be negative.")

            else:
                raise ValueError("Select a valid employee type.")

            result = insert_employee(
                emp_id, name, age, department,
                emp_type, salary, bonus, deduction
            )

            if result:
                return redirect(url_for("home"))

            message = "Employee ID already exists or database error occurred!"

        except ValueError as e:
            message = str(e)

        except (KeyError, TypeError):
            message = "Please enter all required details."

        return render_template(
            "add_employee.html",
            message=message
        )

    return render_template("add_employee.html")

@app.route("/view-employees")
def view_employees():

    if not DB_READY:
        return "Database connection failed!"

    success, employees = fetch_all_employees()

    if not success:
        return "Unable to fetch employee records!"

    return render_template(
        "view_employees.html",
        employees=employees
    )

@app.route("/search-employee", methods=["GET", "POST"])
def search_employee():

    employee = None
    message = None

    if request.method == "POST":

        try:
            emp_id = int(request.form["emp_id"])

            if emp_id <= 0:
                raise ValueError

            success, employee = search_employee_db(emp_id)

            if not success:
                message = "Database error occurred!"

            elif employee is None:
                message = "Employee not found!"

        except (ValueError, KeyError):
            message = "Enter a valid positive Employee ID!"

    return render_template(
        "search_employee.html",
        employee=employee,
        message=message
    )

@app.route("/update-salary", methods=["GET", "POST"])
def update_salary():

    employee = None
    message = None

    if request.method == "POST":

        try:
            emp_id = int(request.form["emp_id"])
            new_salary = float(request.form["new_salary"])

            if emp_id <= 0:
                raise ValueError("Enter a valid Employee ID.")

            if not math.isfinite(new_salary) or new_salary <= 0:
                raise ValueError("Salary must be greater than zero.")

            success, employee = search_employee_db(emp_id)

            if not success:
                message = "Database error occurred!"

            elif employee is None:
                message = "Employee not found!"

            else:
                result = update_employee_salary(emp_id, new_salary)

                if result == 1:
                    message = "Employee salary updated successfully!"
                    success, employee = search_employee_db(emp_id)

                else:
                    message = "Unable to update employee salary!"

        except (ValueError, KeyError, TypeError):
            message = "Enter valid Employee ID and Salary!"

    return render_template(
        "update_salary.html",
        employee=employee,
        message=message
    )

@app.route("/delete-employee", methods=["GET", "POST"])
def delete_employee():

    employee = None
    message = None

    if request.method == "POST":

        try:
            emp_id = int(request.form["emp_id"])

            if emp_id <= 0:
                raise ValueError

            # Check whether user confirmed deletion
            if request.form.get("confirm") == "yes":

                result = delete_employee_db(emp_id)

                if result == 1:
                    message = "Employee deleted successfully!"
                else:
                    message = "Unable to delete employee!"

            else:

                success, employee = search_employee_db(emp_id)

                if not success:
                    message = "Database error occurred!"

                elif employee is None:
                    message = "Employee not found!"

                else:
                    message = "Please confirm employee deletion!"

        except (ValueError, KeyError, TypeError):
            message = "Enter a valid positive Employee ID!"

    return render_template(
        "delete_employee.html",
        employee=employee,
        message=message
    )

@app.route("/employee-report")
def employee_report():

    if not DB_READY:
        return "Database connection failed!"

    report, department_report = get_employee_report()

    if report is None:
        return "Unable to generate employee report!"

    return render_template(
        "employee_report.html",
        report=report,
        department_report=department_report
    )


if __name__ == "__main__":
    app.run(debug=True)



