import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from db import connect_db


SENDER_EMAIL = "arpitakundu726@gmail.com"
SENDER_APP_PASSWORD = "bpjw qqis glki uiir"


def get_today_birthdays():
    conn = connect_db()
    if conn is None:
        return []

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT emp_id, first_name, last_name, email
            FROM employee
            WHERE date_of_birth IS NOT NULL
              AND email IS NOT NULL
              AND EXTRACT(MONTH FROM date_of_birth) = EXTRACT(MONTH FROM CURRENT_DATE)
              AND EXTRACT(DAY FROM date_of_birth) = EXTRACT(DAY FROM CURRENT_DATE)
            ORDER BY emp_id;
        """)
        return cur.fetchall()

    except Exception as e:
        print("Birthday fetch error:", e)
        return []

    finally:
        if cur:
            cur.close()
        conn.close()


def already_sent_today(emp_id):
    conn = connect_db()
    if conn is None:
        return False

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT 1
            FROM birthday_mail_log
            WHERE emp_id = %s AND sent_date = CURRENT_DATE;
        """, (emp_id,))
        return cur.fetchone() is not None

    except Exception as e:
        print("Error:", e)
        return False

    finally:
        if cur:
            cur.close()
        conn.close()


def save_mail_log(emp_id, email, status):
    conn = connect_db()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO birthday_mail_log (emp_id, email, sent_date, status)
            VALUES (%s, %s, CURRENT_DATE, %s);
        """, (emp_id, email, status))
        conn.commit()

    except Exception as e:
        print("Log save error:", e)

    finally:
        if cur:
            cur.close()
        conn.close()


def send_birthday_email(to_email, full_name):
    subject = "Happy Birthday!"
    body = f"""Dear {full_name},

Wishing you a very Happy Birthday!
May your day be filled with happiness, joy, and success.

Best wishes,
HR Team
"""

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.set_debuglevel(1) 
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()
        return True, "SENT"
    except smtplib.SMTPAuthenticationError:
        return False, "Authentication Failed: Check App Password"
    except Exception as e:
        return False, str(e)

def send_today_birthday_emails():
    employees = get_today_birthdays()
    print(f"DEBUG: Found {len(employees)} birthdays in DB") 

    if not employees:
        return "No birthdays today."

    sent_count = 0

    for emp_id, first_name, last_name, email in employees:
        full_name = f"{first_name} {last_name}"

        #
           #

        success, status = send_birthday_email(email, full_name)

        if success:
            save_mail_log(emp_id, email, "SENT")
            sent_count += 1
        else:
            print(f"FAILED to send to {email}: {status}") 
            save_mail_log(emp_id, email, f"FAILED: {status[:80]}")

    return f"Birthday mail process completed. Total sent: {sent_count}"


def get_mail_logs():
    conn = connect_db()
    if conn is None:
        return []

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT log_id, emp_id, email, sent_date, status
            FROM birthday_mail_log
            ORDER BY log_id DESC;
        """)
        return cur.fetchall()

    except Exception as e:
        
        print("Error:", e)
        return []

    finally:
        if cur:
            cur.close()
        conn.close()