import psycopg2


DB_HOST = "localhost"
DB_NAME = "employee1"
DB_USER = "postgres"
DB_PASSWORD = "moushikta@123"
DB_PORT = "5432"


def connect_db():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print("Database connection error:", e)
        return None