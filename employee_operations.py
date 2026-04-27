from db import connect_db


def add_employee(first_name, last_name, date_of_birth, email, dept, salary, hire_date, mobile):
    conn = connect_db()
    if conn is None:
        return False, "Database connection failed."

    cur = None
    try:
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO employee
            (first_name, last_name, date_of_birth, email, dept, salary, hire_date, mobile)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            first_name,
            last_name,
            date_of_birth if date_of_birth else None,
            email,
            dept if dept else None,
            salary if salary != "" else None,
            hire_date if hire_date else None,
            mobile if mobile else None
        ))

        conn.commit()
        return True, "Employee added successfully."

    except Exception as e:
        return False, str(e)

    finally:
        if cur:
            cur.close()
        conn.close()


def get_all_employees():
    conn = connect_db()
    if conn is None:
        return []

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT emp_id, first_name, last_name, date_of_birth, email, dept, salary, hire_date, mobile,
            CASE
                WHEN mobile IS NOT NULL AND mobile ~ '^[0-9]{10}$' THEN 'Valid'
                ELSE 'Invalid'
            END AS mobile_status
            FROM employee
            ORDER BY emp_id;
        """)
        return cur.fetchall()

    except Exception as e:
        print("Error:", e)
        return []

    finally:
        if cur:
            cur.close()
        conn.close()


def count_by_department():
    conn = connect_db()
    if conn is None:
        return []

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT dept, COUNT(*)
            FROM employee
            WHERE dept IS NOT NULL
            GROUP BY dept
            ORDER BY COUNT(*) DESC;
        """)
        return cur.fetchall()

    except Exception as e:
        print("Error:", e)
        return []

    finally:
        if cur:
            cur.close()
        conn.close()


def search_employee_by_id(emp_id):
    conn = connect_db()
    if conn is None:
        return None

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM employee WHERE emp_id = %s;", (emp_id,))
        return cur.fetchone()

    except Exception as e:
        print("Error:", e)
        return None

    finally:
        if cur:
            cur.close()
        conn.close()


def update_employee(emp_id, new_dept, new_salary):
    conn = connect_db()
    if conn is None:
        return False, "Database connection failed."

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            UPDATE employee
            SET dept = %s, salary = %s
            WHERE emp_id = %s
        """, (new_dept, new_salary, emp_id))

        conn.commit()

        if cur.rowcount > 0:
            return True, "Employee updated successfully."
        return False, "Employee ID not found."

    except Exception as e:
        return False, str(e)

    finally:
        if cur:
            cur.close()
        conn.close()


def delete_employee(emp_id):
    conn = connect_db()
    if conn is None:
        return False, "Database connection failed."

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM employee WHERE emp_id = %s;", (emp_id,))
        conn.commit()

        if cur.rowcount > 0:
            return True, "Employee deleted successfully."
        return False, "Employee ID not found."

    except Exception as e:
        return False, str(e)

    finally:
        if cur:
            cur.close()
        conn.close()