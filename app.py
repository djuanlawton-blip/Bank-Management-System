from flask import Flask, render_template, request, redirect
from db import get_db_connection
from decimal import Decimal, InvalidOperation
from mysql.connector import IntegrityError

app = Flask(__name__)

# Landing page
@app.route("/")
def home():
    return render_template("index.html")


# Customer interface
@app.route("/customer", methods=["GET", "POST"])
def customer():

    if request.method == "POST":

        account_num = request.form.get("accountNumber")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT customer.*, branch.hours_open
            FROM customer
            JOIN branch
                ON customer.branch_id = branch.branch_id
            WHERE customer.account_num = %s
        """, (account_num,))

        customer_data = cursor.fetchone()

        cursor.close()
        connection.close()

        if customer_data:
            return render_template(
                "customer_dashboard.html",
                customer=customer_data
    )

        else:
            return render_template(
                "customer.html",
                error="Account number not found."
            )

    return render_template("customer.html")


# Bank owner interface
@app.route("/owner")
def owner():
    return render_template("owner.html")


# Handle deposits and withdrawals
@app.route("/transaction", methods=["POST"])
def transaction():

    account_num = request.form.get("accountNumber")
    operation = request.form.get("operation")

    try:
        amount = Decimal(request.form.get("amount", ""))

        if (not amount.is_finite()
                or amount <= 0
                or amount > Decimal("999999999999.99")
                or amount != amount.quantize(Decimal("0.01"))):
            return "Please enter a valid positive amount.", 400

    except InvalidOperation:
        return "Invalid amount.", 400

    if operation not in ("deposit", "withdraw"):
        return "Invalid operation.", 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Deposit money
        if operation == "deposit":

            cursor.execute("""
                UPDATE customer
                SET balance = balance + %s
                WHERE account_num = %s
                AND balance + %s <= 999999999999.99
            """, (amount, account_num, amount))

            if cursor.rowcount == 1:
                message = "Deposit successful!"
            else:
                message = "Deposit could not be completed."

        # Withdraw money
        elif operation == "withdraw":

            cursor.execute("""
                UPDATE customer
                SET balance = balance - %s
                WHERE account_num = %s
                AND balance >= %s
            """, (amount, account_num, amount))

            if cursor.rowcount == 1:
                message = "Withdrawal successful!"
            else:
                message = "Insufficient funds or invalid account."

        # Save changes to MySQL
        connection.commit()

        # Retrieve updated customer information
        cursor.execute("""
            SELECT customer.*, branch.hours_open
            FROM customer
            JOIN branch
                ON customer.branch_id = branch.branch_id
            WHERE customer.account_num = %s
        """, (account_num,))

        customer_data = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not customer_data:
        return "Account not found.", 404

    return render_template(
        "customer_dashboard.html",
        customer=customer_data,
        message=message
    )

@app.route("/owner/dashboard")
def owner_dashboard():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            (SELECT COUNT(*) FROM customer)
                AS total_customers,

            (SELECT COUNT(*) FROM employee)
                AS total_employees,

            (SELECT COUNT(*) FROM branch)
                AS total_branches,

            (SELECT COUNT(*) FROM wealth_manager)
                AS total_wealth_managers,

            (SELECT COUNT(*) FROM supervisor)
                AS total_supervisors,

            (SELECT COALESCE(SUM(balance), 0) FROM customer)
                AS total_balance
    """)

    stats = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        "owner_dashboard.html",
        stats=stats
    )

@app.route("/owner/customers")
def manage_customers():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT account_num, name, balance,
               length_of_service, branch_id
        FROM customer
        ORDER BY account_num
    """)

    customers = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_customers.html",
        customers=customers
    )

@app.route("/owner/customers/add", methods=["GET", "POST"])
def add_customer():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    error = None

    try:
        if request.method == "POST":

            account_num = int(request.form["accountNumber"])
            name = request.form["customerName"].strip()
            balance = Decimal(request.form["balance"])
            length_of_service = int(request.form["lengthOfService"])
            branch_id = int(request.form["branchId"])

            if (
                not name or len(name) > 60
                or not 1 <= account_num <= 2147483647
                or not 0 <= length_of_service <= 2147483647
                or not balance.is_finite()
                or not 0 <= balance <= Decimal("999999999999.99")
                or balance != balance.quantize(Decimal("0.01"))
            ):
                raise ValueError("Invalid customer information.")

            cursor.execute("""
                INSERT INTO customer
                (account_num, name, balance,
                 length_of_service, branch_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (account_num, name, balance,
                  length_of_service, branch_id))

            # Update the branch customer count
            cursor.execute("""
                UPDATE branch
                SET num_customers = (
                    SELECT COUNT(*)
                    FROM customer
                    WHERE branch_id = %s
                )
                WHERE branch_id = %s
            """, (branch_id, branch_id))

            connection.commit()

            return redirect("/owner/customers")

    except IntegrityError as e:

        connection.rollback()

        if e.errno == 1062:
            error = "This account number already exists."
        else:
            error = "Invalid branch or customer information."

    except (ValueError, InvalidOperation, KeyError):

        connection.rollback()
        error = "Please enter valid customer information."

    finally:

        cursor.close()
        connection.close()

    # Retrieve available branches
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT branch_id
        FROM branch
        ORDER BY branch_id
    """)

    branches = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
    "customer_form.html",
    branches=branches,
    error=error,
    customer=None
)

@app.route("/owner/customers/edit/<int:account_num>",
           methods=["GET", "POST"])
def edit_customer(account_num):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    error = None

    try:
        # Retrieve the selected customer
        cursor.execute("""
            SELECT *
            FROM customer
            WHERE account_num = %s
        """, (account_num,))

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found.", 404

        if request.method == "POST":

            try:
                name = request.form["customerName"].strip()
                balance = Decimal(request.form["balance"])
                length_of_service = int(request.form["lengthOfService"])
                branch_id = int(request.form["branchId"])

                if (
                    not name or len(name) > 60
                    or not balance.is_finite()
                    or not 0 <= balance <= Decimal("999999999999.99")
                    or balance != balance.quantize(Decimal("0.01"))
                    or not 0 <= length_of_service <= 2147483647
                ):
                    raise ValueError("Invalid customer information.")

                # Update customer information
                cursor.execute("""
                    UPDATE customer
                    SET name = %s,
                        balance = %s,
                        length_of_service = %s,
                        branch_id = %s
                    WHERE account_num = %s
                """, (name, balance, length_of_service,
                      branch_id, account_num))

                # Update branch customer counts
                cursor.execute("""
                    UPDATE branch b
                    SET num_customers = (
                        SELECT COUNT(*)
                        FROM customer c
                        WHERE c.branch_id = b.branch_id
                    )
                    WHERE b.branch_id IN (%s, %s)
                """, (customer["branch_id"], branch_id))

                # Update affected wealth manager balances
                cursor.execute("""
                    UPDATE wealth_manager wm
                    SET money_managed = (
                        SELECT COALESCE(SUM(c.balance), 0)
                        FROM manage_wealth mw
                        JOIN customer c
                        ON mw.account_num = c.account_num
                        WHERE mw.wealth_manager_id =
                              wm.wealth_manager_id
                    )
                    WHERE wm.wealth_manager_id IN (
                        SELECT wealth_manager_id
                        FROM manage_wealth
                        WHERE account_num = %s
                    )
                """, (account_num,))

                connection.commit()

                return redirect("/owner/customers")

            except (ValueError, InvalidOperation, KeyError):
                connection.rollback()
                error = "Please enter valid customer information."

            except IntegrityError:
                connection.rollback()
                error = "Invalid branch or customer information."

        # Retrieve available branches
        cursor.execute("""
            SELECT branch_id
            FROM branch
            ORDER BY branch_id
        """)

        branches = cursor.fetchall()

        return render_template(
            "customer_form.html",
            customer=customer,
            branches=branches,
            error=error
        )

    finally:
        cursor.close()
        connection.close()

@app.route("/owner/customers/delete/<int:account_num>",
           methods=["POST"])
def delete_customer(account_num):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Retrieve the customer's branch
        cursor.execute("""
            SELECT branch_id
            FROM customer
            WHERE account_num = %s
        """, (account_num,))

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found.", 404

        branch_id = customer["branch_id"]

        # Delete the customer
        cursor.execute("""
            DELETE FROM customer
            WHERE account_num = %s
        """, (account_num,))

        # Update the branch customer count
        cursor.execute("""
            UPDATE branch
            SET num_customers = (
                SELECT COUNT(*)
                FROM customer
                WHERE branch_id = %s
            )
            WHERE branch_id = %s
        """, (branch_id, branch_id))

        # Update wealth manager statistics
        cursor.execute("""
            UPDATE wealth_manager wm
            SET num_customers = (
                SELECT COUNT(*)
                FROM manage_wealth mw
                WHERE mw.wealth_manager_id =
                      wm.wealth_manager_id
            ),
            money_managed = (
                SELECT COALESCE(SUM(c.balance), 0)
                FROM manage_wealth mw
                JOIN customer c
                    ON mw.account_num = c.account_num
                WHERE mw.wealth_manager_id =
                      wm.wealth_manager_id
            )
        """)

        connection.commit()

        return redirect("/owner/customers")

    except IntegrityError:

        connection.rollback()

        return "Unable to delete this customer.", 400

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/employees")
def manage_employees():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT e.id,
               e.employee_id,
               e.name,
               e.role,
               e.salary,
               e.dob,
               e.branch_id,
               e.sid,
               s.name AS supervisor_name
        FROM employee e
        LEFT JOIN supervisor s
            ON e.sid = s.sid
        ORDER BY e.id
    """)

    employees = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_employees.html",
        employees=employees
    )

@app.route("/owner/employees/add", methods=["GET", "POST"])
def add_employee():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    error = None

    roles = [
        "Teller",
        "Personal Banker",
        "Loan Officer",
        "Customer Service",
        "Branch Operations",
        "Wealth Manager"
    ]

    try:

        if request.method == "POST":

            employee_internal_id = int(request.form["id"])
            employee_id = request.form["employeeId"].strip()
            name = request.form["employeeName"].strip()
            role = request.form["role"]
            salary = Decimal(request.form["salary"])
            dob = request.form["dob"]
            branch_id = int(request.form["branchId"])
            sid = int(request.form["supervisorId"])

            # Validate employee information
            if (
                not 1 <= employee_internal_id <= 2147483647
                or not employee_id
                or len(employee_id) > 10
                or not name
                or len(name) > 60
                or role not in roles
                or not salary.is_finite()
                or not 0 <= salary <= Decimal("99999999.99")
                or salary != salary.quantize(Decimal("0.01"))
                or not dob
            ):
                raise ValueError("Invalid employee information.")

            # Insert new employee
            cursor.execute("""
                INSERT INTO employee
                (id, employee_id, name, role, salary,
                 dob, branch_id, sid)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                employee_internal_id,
                employee_id,
                name,
                role,
                salary,
                dob,
                branch_id,
                sid
            ))

            # Update branch employee count
            cursor.execute("""
                UPDATE branch
                SET num_employees = (
                    SELECT COUNT(*)
                    FROM employee
                    WHERE branch_id = %s
                )
                WHERE branch_id = %s
            """, (branch_id, branch_id))

            connection.commit()

            return redirect("/owner/employees")

    except IntegrityError as e:

        connection.rollback()

        if e.errno == 1062:
            error = "This employee ID already exists."
        else:
            error = "Invalid branch or supervisor."

    except (ValueError, InvalidOperation, KeyError):

        connection.rollback()
        error = "Please enter valid employee information."

    finally:

        cursor.close()
        connection.close()

    # Retrieve dropdown options
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT branch_id
        FROM branch
        ORDER BY branch_id
    """)

    branches = cursor.fetchall()

    cursor.execute("""
        SELECT sid, name
        FROM supervisor
        ORDER BY name
    """)

    supervisors = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "employee_form.html",
        employee=None,
        branches=branches,
        supervisors=supervisors,
        roles=roles,
        error=error
    )

@app.route("/owner/employees/edit/<int:employee_internal_id>",
           methods=["GET", "POST"])
def edit_employee(employee_internal_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    error = None

    roles = [
        "Teller",
        "Personal Banker",
        "Loan Officer",
        "Customer Service",
        "Branch Operations",
        "Wealth Manager"
    ]

    try:

        # Retrieve existing employee information
        cursor.execute("""
            SELECT *
            FROM employee
            WHERE id = %s
        """, (employee_internal_id,))

        employee = cursor.fetchone()

        if not employee:
            return "Employee not found.", 404

        if request.method == "POST":

            try:

                employee_id = request.form["employeeId"].strip()
                name = request.form["employeeName"].strip()
                role = request.form["role"]
                salary = Decimal(request.form["salary"])
                dob = request.form["dob"]
                branch_id = int(request.form["branchId"])
                sid = int(request.form["supervisorId"])

                # Validate employee information
                if (
                    not employee_id
                    or len(employee_id) > 10
                    or not name
                    or len(name) > 60
                    or role not in roles
                    or not salary.is_finite()
                    or not 0 <= salary <= Decimal("99999999.99")
                    or salary != salary.quantize(Decimal("0.01"))
                    or not dob
                ):
                    raise ValueError("Invalid employee information.")

                # Update employee record
                cursor.execute("""
                    UPDATE employee
                    SET employee_id = %s,
                        name = %s,
                        role = %s,
                        salary = %s,
                        dob = %s,
                        branch_id = %s,
                        sid = %s
                    WHERE id = %s
                """, (
                    employee_id,
                    name,
                    role,
                    salary,
                    dob,
                    branch_id,
                    sid,
                    employee_internal_id
                ))

                # Update old and new branch employee counts
                cursor.execute("""
                    UPDATE branch b
                    SET num_employees = (
                        SELECT COUNT(*)
                        FROM employee e
                        WHERE e.branch_id = b.branch_id
                    )
                    WHERE b.branch_id IN (%s, %s)
                """, (employee["branch_id"], branch_id))

                # Synchronize associated wealth manager name
                cursor.execute("""
                    UPDATE wealth_manager
                    SET name = %s
                    WHERE id = %s
                """, (name, employee_internal_id))

                connection.commit()

                return redirect("/owner/employees")

            except IntegrityError as e:

                connection.rollback()

                if e.errno == 1062:
                    error = "This employee ID already exists."
                else:
                    error = "Invalid employee information."

            except (ValueError, InvalidOperation, KeyError):

                connection.rollback()
                error = "Please enter valid employee information."

        # Retrieve branches
        cursor.execute("""
            SELECT branch_id
            FROM branch
            ORDER BY branch_id
        """)

        branches = cursor.fetchall()

        # Retrieve supervisors
        cursor.execute("""
            SELECT sid, name
            FROM supervisor
            ORDER BY name
        """)

        supervisors = cursor.fetchall()

        return render_template(
            "employee_form.html",
            employee=employee,
            branches=branches,
            supervisors=supervisors,
            roles=roles,
            error=error
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/employees/delete/<int:employee_internal_id>",
           methods=["POST"])
def delete_employee(employee_internal_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Retrieve employee's branch
        cursor.execute("""
            SELECT branch_id
            FROM employee
            WHERE id = %s
        """, (employee_internal_id,))

        employee = cursor.fetchone()

        if not employee:
            return "Employee not found.", 404

        branch_id = employee["branch_id"]

        # Check for an associated wealth manager record
        cursor.execute("""
            SELECT wealth_manager_id
            FROM wealth_manager
            WHERE id = %s
        """, (employee_internal_id,))

        wealth_manager = cursor.fetchone()

        if wealth_manager:
            return redirect(
                "/owner/employees?error=wealth_manager"
            )

        # Delete employee
        cursor.execute("""
            DELETE FROM employee
            WHERE id = %s
        """, (employee_internal_id,))

        # Update branch employee count
        cursor.execute("""
            UPDATE branch
            SET num_employees = (
                SELECT COUNT(*)
                FROM employee
                WHERE branch_id = %s
            )
            WHERE branch_id = %s
        """, (branch_id, branch_id))

        connection.commit()

        return redirect("/owner/employees")

    except IntegrityError:

        connection.rollback()

        return redirect(
            "/owner/employees?error=delete_failed"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/branches")
def manage_branches():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.branch_id,
               b.hours_open,
               b.num_employees,
               b.num_customers,
               b.sid,
               s.name AS supervisor_name
        FROM branch b
        LEFT JOIN supervisor s
            ON b.sid = s.sid
        ORDER BY b.branch_id
    """)

    branches = cursor.fetchall()

    cursor.execute("""
        SELECT sid, name
        FROM supervisor
        ORDER BY name
    """)

    supervisors = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_branches.html",
        branches=branches,
        supervisors=supervisors
    )

@app.route("/owner/branches/add", methods=["POST"])
def add_branch():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        branch_id = int(request.form["branchId"])
        hours_open = request.form["hoursOpen"].strip()
        sid = int(request.form["supervisorId"])

        # Validate branch information
        if (
            not 1 <= branch_id <= 2147483647
            or not hours_open
            or len(hours_open) > 30
        ):
            raise ValueError("Invalid branch information.")

        # Insert new branch
        cursor.execute("""
            INSERT INTO branch
            (branch_id, hours_open, num_employees,
             num_customers, sid)
            VALUES (%s, %s, 0, 0, %s)
        """, (branch_id, hours_open, sid))

        connection.commit()

        return redirect("/owner/branches")

    except IntegrityError as e:

        connection.rollback()

        if e.errno == 1062:
            return redirect("/owner/branches?error=duplicate")

        return redirect("/owner/branches?error=invalid")

    except (ValueError, KeyError):

        connection.rollback()

        return redirect("/owner/branches?error=invalid")

    finally:

        cursor.close()
        connection.close()


@app.route("/owner/branches/edit", methods=["POST"])
def edit_branch():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        branch_id = int(request.form["branchId"])
        hours_open = request.form["hoursOpen"].strip()
        sid = int(request.form["supervisorId"])

        # Validate branch information
        if (
            not 1 <= branch_id <= 2147483647
            or not hours_open
            or len(hours_open) > 30
        ):
            raise ValueError("Invalid branch information.")

        # Verify branch exists
        cursor.execute("""
            SELECT branch_id
            FROM branch
            WHERE branch_id = %s
        """, (branch_id,))

        if not cursor.fetchone():
            return redirect("/owner/branches?error=invalid")

        # Update branch information
        cursor.execute("""
            UPDATE branch
            SET hours_open = %s,
                sid = %s
            WHERE branch_id = %s
        """, (hours_open, sid, branch_id))

        connection.commit()

        return redirect("/owner/branches")

    except IntegrityError:

        connection.rollback()

        return redirect("/owner/branches?error=invalid")

    except (ValueError, KeyError):

        connection.rollback()

        return redirect("/owner/branches?error=invalid")

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/branches/delete/<int:branch_id>",
           methods=["POST"])
def delete_branch(branch_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Check if branch exists
        cursor.execute("""
            SELECT branch_id
            FROM branch
            WHERE branch_id = %s
        """, (branch_id,))

        if not cursor.fetchone():
            return redirect("/owner/branches?error=invalid")

        # Check for assigned employees
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM employee
            WHERE branch_id = %s
        """, (branch_id,))

        employee_count = cursor.fetchone()["total"]

        # Check for assigned customers
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM customer
            WHERE branch_id = %s
        """, (branch_id,))

        customer_count = cursor.fetchone()["total"]

        # Prevent deletion if branch is occupied
        if employee_count > 0 or customer_count > 0:

            return redirect(
                "/owner/branches?error=branch_in_use"
            )

        # Delete branch
        cursor.execute("""
            DELETE FROM branch
            WHERE branch_id = %s
        """, (branch_id,))

        connection.commit()

        return redirect("/owner/branches")

    except IntegrityError:

        connection.rollback()

        return redirect(
            "/owner/branches?error=delete_failed"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/supervisors")
def manage_supervisors():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT s.sid,
               s.name,
               s.age,
               (
                   SELECT COUNT(*)
                   FROM employee e
                   WHERE e.sid = s.sid
               ) AS employee_count,
               (
                   SELECT COUNT(*)
                   FROM branch b
                   WHERE b.sid = s.sid
               ) AS branch_count
        FROM supervisor s
        ORDER BY s.sid
    """)

    supervisors = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_supervisors.html",
        supervisors=supervisors
    )

@app.route("/owner/supervisors/add", methods=["POST"])
def add_supervisor():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        sid = int(request.form["supervisorId"])
        name = request.form["supervisorName"].strip()
        age = int(request.form["supervisorAge"])

        # Validate supervisor information
        if (
            not 1 <= sid <= 2147483647
            or not name
            or len(name) > 60
            or not 18 <= age <= 100
        ):
            raise ValueError("Invalid supervisor information.")

        # Insert new supervisor
        cursor.execute("""
            INSERT INTO supervisor
            (sid, name, age)
            VALUES (%s, %s, %s)
        """, (sid, name, age))

        connection.commit()

        return redirect("/owner/supervisors")

    except IntegrityError as e:

        connection.rollback()

        if e.errno == 1062:
            return redirect(
                "/owner/supervisors?error=duplicate"
            )

        return redirect(
            "/owner/supervisors?error=invalid"
        )

    except (ValueError, KeyError):

        connection.rollback()

        return redirect(
            "/owner/supervisors?error=invalid"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/supervisors/edit", methods=["POST"])
def edit_supervisor():

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        sid = int(request.form["supervisorId"])
        name = request.form["supervisorName"].strip()
        age = int(request.form["supervisorAge"])

        # Validate supervisor information
        if (
            not 1 <= sid <= 2147483647
            or not name
            or len(name) > 60
            or not 18 <= age <= 100
        ):
            raise ValueError("Invalid supervisor information.")

        # Check if supervisor exists
        cursor.execute("""
            SELECT sid
            FROM supervisor
            WHERE sid = %s
        """, (sid,))

        if not cursor.fetchone():
            return redirect("/owner/supervisors?error=invalid")

        # Update supervisor information
        cursor.execute("""
            UPDATE supervisor
            SET name = %s,
                age = %s
            WHERE sid = %s
        """, (name, age, sid))

        connection.commit()

        return redirect("/owner/supervisors")

    except IntegrityError:

        connection.rollback()

        return redirect("/owner/supervisors?error=invalid")

    except (ValueError, KeyError):

        connection.rollback()

        return redirect("/owner/supervisors?error=invalid")

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/supervisors/delete/<int:sid>",
           methods=["POST"])
def delete_supervisor(sid):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Check if supervisor exists
        cursor.execute("""
            SELECT sid
            FROM supervisor
            WHERE sid = %s
        """, (sid,))

        if not cursor.fetchone():
            return redirect("/owner/supervisors?error=invalid")

        # Check for assigned employees
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM employee
            WHERE sid = %s
        """, (sid,))

        employee_count = cursor.fetchone()["total"]

        # Check for assigned branches
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM branch
            WHERE sid = %s
        """, (sid,))

        branch_count = cursor.fetchone()["total"]

        # Prevent deletion if supervisor has assignments
        if employee_count > 0 or branch_count > 0:

            return redirect(
                "/owner/supervisors?error=supervisor_in_use"
            )

        # Delete supervisor
        cursor.execute("""
            DELETE FROM supervisor
            WHERE sid = %s
        """, (sid,))

        connection.commit()

        return redirect("/owner/supervisors")

    except IntegrityError:

        connection.rollback()

        return redirect(
            "/owner/supervisors?error=delete_failed"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/wealth-managers")
def manage_wealth_managers():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT w.wealth_manager_id,
               w.name,
               w.id,
               e.employee_id,
               e.branch_id,
               COUNT(c.account_num) AS num_customers,
               COALESCE(SUM(c.balance), 0) AS money_managed

        FROM wealth_manager w

        LEFT JOIN employee e
            ON w.id = e.id

        LEFT JOIN manage_wealth mw
            ON w.wealth_manager_id = mw.wealth_manager_id

        LEFT JOIN customer c
            ON mw.account_num = c.account_num

        GROUP BY w.wealth_manager_id,
                 w.name,
                 w.id,
                 e.employee_id,
                 e.branch_id

        ORDER BY w.wealth_manager_id
    """)

    wealth_managers = cursor.fetchall()

    # Retrieve eligible employees
    cursor.execute("""
        SELECT e.id, e.employee_id, e.name
        FROM employee e
        WHERE e.role = 'Wealth Manager'
        AND NOT EXISTS (
            SELECT 1
            FROM wealth_manager w
            WHERE w.id = e.id
        )
        ORDER BY e.name
    """)

    eligible_employees = cursor.fetchall()

    # Retrieve employees for the Edit Wealth Manager form
    cursor.execute("""
        SELECT id, employee_id, name
        FROM employee
        WHERE role = 'Wealth Manager'
        ORDER BY name
    """)

    manager_employees = cursor.fetchall()

    # Retrieve customers for wealth manager assignments
    cursor.execute("""
        SELECT account_num, name, balance
        FROM customer
        ORDER BY name
    """)

    customers = cursor.fetchall()

    # Retrieve existing wealth manager assignments
    cursor.execute("""
        SELECT mw.wealth_manager_id,
            w.name AS manager_name,
            c.account_num,
            c.name AS customer_name,
            c.balance

        FROM manage_wealth mw

        JOIN wealth_manager w
            ON mw.wealth_manager_id = w.wealth_manager_id

        JOIN customer c
            ON mw.account_num = c.account_num

        ORDER BY w.name, c.name
    """)

    assignments = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_wealth_managers.html",
        wealth_managers=wealth_managers,
        eligible_employees=eligible_employees,
        manager_employees=manager_employees,
        customers=customers,
        assignments=assignments
        )

@app.route("/owner/wealth-managers/add", methods=["POST"])
def add_wealth_manager():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        manager_id = int(request.form["wealthManagerId"])
        employee_id = int(request.form["managerEmployeeId"])

        # Validate IDs
        if (
            not 1 <= manager_id <= 2147483647
            or not 1 <= employee_id <= 2147483647
        ):
            raise ValueError("Invalid ID.")

        # Verify employee eligibility
        cursor.execute("""
            SELECT e.id, e.name
            FROM employee e
            WHERE e.id = %s
            AND e.role = 'Wealth Manager'
            AND NOT EXISTS (
                SELECT 1
                FROM wealth_manager w
                WHERE w.id = e.id
            )
        """, (employee_id,))

        employee = cursor.fetchone()

        if not employee:
            return redirect(
                "/owner/wealth-managers?error=ineligible"
            )

        # Create wealth manager record
        cursor.execute("""
            INSERT INTO wealth_manager
            (wealth_manager_id, name,
             num_customers, money_managed, id)

            VALUES (%s, %s, 0, 0, %s)
        """, (
            manager_id,
            employee["name"],
            employee_id
        ))

        connection.commit()

        return redirect("/owner/wealth-managers")

    except IntegrityError as e:

        connection.rollback()

        if e.errno == 1062:
            return redirect(
                "/owner/wealth-managers?error=duplicate"
            )

        return redirect(
            "/owner/wealth-managers?error=invalid"
        )

    except (ValueError, KeyError):

        connection.rollback()

        return redirect(
            "/owner/wealth-managers?error=invalid"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/wealth-managers/edit", methods=["POST"])
def edit_wealth_manager():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        manager_id = int(request.form["wealthManagerId"])
        employee_id = int(request.form["managerEmployeeId"])

        # Check if the wealth manager exists
        cursor.execute("""
            SELECT wealth_manager_id
            FROM wealth_manager
            WHERE wealth_manager_id = %s
        """, (manager_id,))

        if not cursor.fetchone():
            return redirect(
                "/owner/wealth-managers?error=invalid"
            )

        # Verify employee eligibility
        cursor.execute("""
            SELECT e.id, e.name
            FROM employee e
            WHERE e.id = %s
            AND e.role = 'Wealth Manager'
            AND NOT EXISTS (
                SELECT 1
                FROM wealth_manager w
                WHERE w.id = e.id
                AND w.wealth_manager_id != %s
            )
        """, (employee_id, manager_id))

        employee = cursor.fetchone()

        if not employee:
            return redirect(
                "/owner/wealth-managers?error=ineligible"
            )

        # Update the wealth manager record
        cursor.execute("""
            UPDATE wealth_manager
            SET name = %s,
                id = %s
            WHERE wealth_manager_id = %s
        """, (
            employee["name"],
            employee_id,
            manager_id
        ))

        connection.commit()

        return redirect("/owner/wealth-managers")

    except (ValueError, KeyError, IntegrityError):

        connection.rollback()

        return redirect(
            "/owner/wealth-managers?error=invalid"
        )

    finally:

        cursor.close()
        connection.close()

@app.route("/owner/wealth-managers/delete/<int:manager_id>",
           methods=["POST"])
def delete_wealth_manager(manager_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Check if the wealth manager exists
        cursor.execute("""
            SELECT wealth_manager_id
            FROM wealth_manager
            WHERE wealth_manager_id = %s
        """, (manager_id,))

        if not cursor.fetchone():
            return redirect(
                "/owner/wealth-managers?error=invalid"
            )

        # Check for assigned customers
        cursor.execute("""
            SELECT COUNT(*) AS customer_count
            FROM manage_wealth
            WHERE wealth_manager_id = %s
        """, (manager_id,))

        result = cursor.fetchone()

        # Prevent deletion if customers are assigned
        if result["customer_count"] > 0:
            return redirect(
                "/owner/wealth-managers?error=manager_in_use"
            )

        # Delete wealth manager
        cursor.execute("""
            DELETE FROM wealth_manager
            WHERE wealth_manager_id = %s
        """, (manager_id,))

        connection.commit()

        return redirect("/owner/wealth-managers")

    except IntegrityError:

        connection.rollback()

        return redirect(
            "/owner/wealth-managers?error=delete_failed"
        )

    finally:

        cursor.close()
        connection.close()

# Start the website
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)