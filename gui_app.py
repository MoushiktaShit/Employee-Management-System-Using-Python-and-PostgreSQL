import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import psycopg2
import os
from db import connect_db

from employee_operations import (
    add_employee,
    get_all_employees,
    count_by_department,
    search_employee_by_id,
    update_employee,
    delete_employee
)

from birthday_mailer import (
    get_today_birthdays,
    send_today_birthday_emails,
    get_mail_logs
)

selected_image_path = ""


def is_valid_mobile(mobile):
    return mobile.isdigit() and len(mobile) == 10


def clear_fields():
    entry_first_name.delete(0, tk.END)
    entry_last_name.delete(0, tk.END)
    entry_dob.delete(0, tk.END)
    entry_email.delete(0, tk.END)
    entry_dept.delete(0, tk.END)
    entry_salary.delete(0, tk.END)
    entry_hire_date.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)


def choose_image():
    global selected_image_path

    selected_image_path = filedialog.askopenfilename(
        title="Select Employee Photo",
        filetypes=[
            ("Image files", "*.jpg *.jpeg *.png"),
            ("All files", "*.*")
        ]
    )

    if selected_image_path:
        photo_path_label.config(text=selected_image_path)

def save_employee_photo_gui():
    emp_id = entry_photo_emp_id.get().strip()

    if not emp_id.isdigit():
        messagebox.showerror("Input Error", "Enter a valid employee ID.")
        return

    if not selected_image_path:
        messagebox.showerror("Input Error", "Please choose an image.")
        return

    if not os.path.exists(selected_image_path):
        messagebox.showerror("Error", "Image file not found.")
        return

    try:
        conn = connect_db()
        cur = conn.cursor()

        with open(selected_image_path, "rb") as file:
            binary_data = file.read()

        photo_binary = psycopg2.Binary(binary_data)

        cur.execute(
            """
            SELECT emp_id
            FROM employee
            WHERE photo = %s AND emp_id <> %s
            """,
            (photo_binary, int(emp_id))
        )

        existing = cur.fetchone()

        if existing:
            messagebox.showerror(
                "Duplicate Photo",
                f"This picture already exists for emp_id: {existing[0]}"
            )
            cur.close()
            conn.close()
            return

        cur.execute(
            "UPDATE employee SET photo = %s WHERE emp_id = %s",
            (photo_binary, int(emp_id))
        )

        conn.commit()

        if cur.rowcount == 1:
            messagebox.showinfo("Success", "Employee photo saved successfully.")
            entry_photo_emp_id.delete(0, tk.END)
            photo_path_label.config(text="No image selected")
        else:
            messagebox.showerror("Error", "Employee ID not found.")

        cur.close()
        conn.close()

    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def add_employee_gui():
    first_name = entry_first_name.get().strip()
    last_name = entry_last_name.get().strip()
    dob = entry_dob.get().strip()
    email = entry_email.get().strip()
    dept = entry_dept.get().strip()
    salary = entry_salary.get().strip()
    hire_date = entry_hire_date.get().strip()
    mobile = entry_mobile.get().strip()

    if not first_name or not last_name or not email:
        messagebox.showerror("Input Error", "First name, last name, and email are required.")
        return

    if mobile and not is_valid_mobile(mobile):
        messagebox.showerror("Input Error", "Mobile must be exactly 10 digits.")
        return

    try:
        salary_value = float(salary) if salary else None
    except ValueError:
        messagebox.showerror("Input Error", "Salary must be numeric.")
        return

    success, msg = add_employee(first_name, last_name, dob, email, dept, salary_value, hire_date, mobile)

    if success:
        messagebox.showinfo("Success", msg)
        clear_fields()
    else:
        messagebox.showerror("Error", msg)


def view_all_employees_gui():
    rows = get_all_employees()

    win = tk.Toplevel(root)
    win.title("All Employees")
    win.geometry("1250x450")

    tree = ttk.Treeview(
        win,
        columns=("ID", "First Name", "Last Name", "DOB", "Email", "Dept", "Salary", "Hire Date", "Mobile", "Mobile Status"),
        show="headings"
    )

    headers = ["ID", "First Name", "Last Name", "DOB", "Email", "Dept", "Salary", "Hire Date", "Mobile", "Mobile Status"]

    for h in headers:
        tree.heading(h, text=h)
        tree.column(h, width=120)

    for row in rows:
        tree.insert("", tk.END, values=row)

    tree.pack(fill=tk.BOTH, expand=True)


def count_by_department_gui():
    rows = count_by_department()

    win = tk.Toplevel(root)
    win.title("Department-wise Count")
    win.geometry("500x300")

    tree = ttk.Treeview(win, columns=("Department", "Count"), show="headings")
    tree.heading("Department", text="Department")
    tree.heading("Count", text="Employee Count")

    for row in rows:
        tree.insert("", tk.END, values=row)

    tree.pack(fill=tk.BOTH, expand=True)


def search_employee_gui():
    emp_id = entry_search_id.get().strip()

    if not emp_id.isdigit():
        messagebox.showerror("Input Error", "Enter a valid employee ID.")
        return

    row = search_employee_by_id(int(emp_id))

    if row:
        messagebox.showinfo("Employee Found", str(row))
    else:
        messagebox.showinfo("Search Result", "Employee not found.")


def update_employee_gui():
    emp_id = entry_update_id.get().strip()
    new_dept = entry_update_dept.get().strip()
    new_salary = entry_update_salary.get().strip()

    if not emp_id.isdigit():
        messagebox.showerror("Input Error", "Enter a valid employee ID.")
        return

    try:
        salary_value = float(new_salary)
    except ValueError:
        messagebox.showerror("Input Error", "Salary must be numeric.")
        return

    success, msg = update_employee(int(emp_id), new_dept, salary_value)

    if success:
        messagebox.showinfo("Success", msg)
        entry_update_id.delete(0, tk.END)
        entry_update_dept.delete(0, tk.END)
        entry_update_salary.delete(0, tk.END)
    else:
        messagebox.showerror("Error", msg)


def delete_employee_gui():
    emp_id = entry_delete_id.get().strip()

    if not emp_id.isdigit():
        messagebox.showerror("Input Error", "Enter a valid employee ID.")
        return

    confirm = messagebox.askyesno("Confirm Delete", f"Delete employee ID {emp_id}?")
    if not confirm:
        return

    success, msg = delete_employee(int(emp_id))

    if success:
        messagebox.showinfo("Success", msg)
        entry_delete_id.delete(0, tk.END)
    else:
        messagebox.showerror("Error", msg)


def show_today_birthdays_gui():
    rows = get_today_birthdays()

    if rows:
        text = "\n".join([f"{r[1]} {r[2]} - {r[3]}" for r in rows])
        messagebox.showinfo("Today's Birthdays", text)
    else:
        messagebox.showinfo("Today's Birthdays", "No birthdays today.")


def send_birthday_emails_gui():
    msg = send_today_birthday_emails()
    messagebox.showinfo("Birthday Mail", msg)


def view_mail_logs_gui():
    rows = get_mail_logs()

    win = tk.Toplevel(root)
    win.title("Birthday Mail Logs")
    win.geometry("850x350")

    tree = ttk.Treeview(
        win,
        columns=("Log ID", "Emp ID", "Email", "Sent Date", "Status"),
        show="headings"
    )

    headers = ["Log ID", "Emp ID", "Email", "Sent Date", "Status"]

    for h in headers:
        tree.heading(h, text=h)
        tree.column(h, width=150)

    for row in rows:
        tree.insert("", tk.END, values=row)

    tree.pack(fill=tk.BOTH, expand=True)

root = tk.Tk()
root.title("Employee Management and Birthday Mail System")
root.geometry("700x750")

canvas = tk.Canvas(root)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
scroll_frame = tk.Frame(canvas)

scroll_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((350, 0), window=scroll_frame, anchor="n")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


def mouse_scroll(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


canvas.bind_all("<MouseWheel>", mouse_scroll)


tk.Label(
    scroll_frame,
    text="Employee Management and Birthday Mail System",
    font=("Arial", 16, "bold")
).pack(pady=10)

tk.Label(scroll_frame, text="First Name").pack()
entry_first_name = tk.Entry(scroll_frame, width=25)
entry_first_name.pack()

tk.Label(scroll_frame, text="Last Name").pack()
entry_last_name = tk.Entry(scroll_frame, width=25)
entry_last_name.pack()

tk.Label(scroll_frame, text="Date of Birth (YYYY-MM-DD)").pack()
entry_dob = tk.Entry(scroll_frame, width=25)
entry_dob.pack()

tk.Label(scroll_frame, text="Email").pack()
entry_email = tk.Entry(scroll_frame, width=25)
entry_email.pack()

tk.Label(scroll_frame, text="Department").pack()
entry_dept = tk.Entry(scroll_frame, width=25)
entry_dept.pack()

tk.Label(scroll_frame, text="Salary").pack()
entry_salary = tk.Entry(scroll_frame, width=25)
entry_salary.pack()

tk.Label(scroll_frame, text="Hire Date (YYYY-MM-DD)").pack()
entry_hire_date = tk.Entry(scroll_frame, width=25)
entry_hire_date.pack()

tk.Label(scroll_frame, text="Mobile").pack()
entry_mobile = tk.Entry(scroll_frame, width=25)
entry_mobile.pack()

tk.Button(scroll_frame, text="Add Employee", width=25, command=add_employee_gui).pack(pady=5)
tk.Button(scroll_frame, text="Clear Fields", width=25, command=clear_fields).pack(pady=5)

tk.Label(scroll_frame, text="-----------------------------------------").pack(pady=8)

tk.Button(scroll_frame, text="View All Employees", width=25, command=view_all_employees_gui).pack(pady=5)
tk.Button(scroll_frame, text="Department-wise Count", width=25, command=count_by_department_gui).pack(pady=5)

tk.Label(scroll_frame, text="Search Employee by ID").pack(pady=5)
entry_search_id = tk.Entry(scroll_frame, width=25)
entry_search_id.pack()
tk.Button(scroll_frame, text="Search Employee", width=25, command=search_employee_gui).pack(pady=5)

tk.Label(scroll_frame, text="Update Employee Department and Salary").pack(pady=5)

tk.Label(scroll_frame, text="Employee ID").pack()
entry_update_id = tk.Entry(scroll_frame, width=25)
entry_update_id.pack()

tk.Label(scroll_frame, text="New Department").pack()
entry_update_dept = tk.Entry(scroll_frame, width=25)
entry_update_dept.pack()

tk.Label(scroll_frame, text="New Salary").pack()
entry_update_salary = tk.Entry(scroll_frame, width=25)
entry_update_salary.pack()

tk.Button(scroll_frame, text="Update Employee", width=25, command=update_employee_gui).pack(pady=5)

tk.Label(scroll_frame, text="Delete Employee by ID").pack(pady=5)
entry_delete_id = tk.Entry(scroll_frame, width=25)
entry_delete_id.pack()

tk.Button(scroll_frame, text="Delete Employee", width=25, command=delete_employee_gui).pack(pady=5)

tk.Label(scroll_frame, text="-----------------------------------------").pack(pady=8)

tk.Label(scroll_frame, text="Upload Employee Photo", font=("Arial", 12, "bold")).pack(pady=5)

tk.Label(scroll_frame, text="Employee ID").pack()
entry_photo_emp_id = tk.Entry(scroll_frame, width=25)
entry_photo_emp_id.pack()

tk.Button(scroll_frame, text="Choose Photo", width=25, command=choose_image).pack(pady=5)

photo_path_label = tk.Label(scroll_frame, text="No image selected", wraplength=500)
photo_path_label.pack(pady=5)

tk.Button(scroll_frame, text="Save Photo to Database", width=25, command=save_employee_photo_gui).pack(pady=5)

tk.Label(scroll_frame, text="-----------------------------------------").pack(pady=8)

tk.Button(scroll_frame, text="Show Today's Birthdays", width=25, command=show_today_birthdays_gui).pack(pady=5)
tk.Button(scroll_frame, text="Send Birthday Emails Now", width=25, command=send_birthday_emails_gui).pack(pady=5)
tk.Button(scroll_frame, text="View Birthday Mail Logs", width=25, command=view_mail_logs_gui).pack(pady=5)

tk.Button(scroll_frame, text="Exit", width=25, command=root.destroy).pack(pady=15)

root.mainloop()