from db import connect_db
import psycopg2
import os

conn = connect_db()
cur = conn.cursor()

emp_id = int(input("Enter employee id:"))
image_path = input("Enter image path:")

print("File exists:", os.path.exists(image_path))

with open(image_path, "rb") as file:
    binary_data = file.read()

cur.execute(
    "UPDATE employee SET photo = %s WHERE emp_id = %s",
    (psycopg2.Binary(binary_data), emp_id)
)

conn.commit()

print("Rows updated:", cur.rowcount)

cur.close()
conn.close()