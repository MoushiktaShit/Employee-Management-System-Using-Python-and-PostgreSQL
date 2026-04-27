from db import connect_db

conn = connect_db()
cur = conn.cursor()

emp_id = int(input("Enter employee id:"))

cur.execute("SELECT photo FROM employee WHERE emp_id = %s", (emp_id,))
result = cur.fetchone()

if result and result[0]:
    with open("output.jpg", "wb") as file:
        file.write(result[0])
    print("✅ Image fetched successfully")
else:
    print("❌ No image found")

cur.close()
conn.close()