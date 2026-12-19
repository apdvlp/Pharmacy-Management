import os
import pymysql

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root")  # Change if needed
DB_PORT = int(os.getenv("DB_PORT", 3306))

def init_database():
    print(f"Connecting to MySQL at {DB_HOST}:{DB_PORT} as '{DB_USER}'...")
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            autocommit=True
        )
    except pymysql.MySQLError as e:
        print(f"\n[!] Connection failed: {e}")
        print("\nTip: If your MySQL root password is not 'root', set DB_PASSWORD environment variable or update DB_PASSWORD in init_db.py / main.py.")
        return False

    try:
        with connection.cursor() as cursor:
            with open("schema.sql", "r", encoding="utf-8") as f:
                sql_content = f.read()

            statements = sql_content.split(";")
            for stmt in statements:
                stmt_clean = stmt.strip()
                if stmt_clean:
                    cursor.execute(stmt_clean)
        print("\n[✓] Successfully initialized 'pharmacy_db' and 'medicines' table with sample data!")
        return True
    finally:
        connection.close()

if __name__ == "__main__":
    init_database()
