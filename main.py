import os
import sqlite3
from datetime import date
from typing import Optional, List, Dict, Any
import pymysql
import pymysql.cursors
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ==========================================================
# Database Configuration
# ==========================================================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
DB_NAME = os.getenv("DB_NAME", "pharmacy_db")
DB_PORT = int(os.getenv("DB_PORT", 3306))

SQLITE_PATH = os.path.join(os.path.dirname(__file__), "pharmacy_local.db")

SAMPLE_DATA = [
    ('Amoxicillin 500mg', 'Amoxicillin Trihydrate', 'Antibiotics', 'AMX-2024-001', 120, 85.00, '2026-11-30', 'Pfizer Healthcare'),
    ('Paracetamol 650mg', 'Acetaminophen', 'Analgesics', 'PCM-2024-042', 250, 32.50, '2027-04-15', 'GlaxoSmithKline'),
    ('Metformin 850mg', 'Metformin Hydrochloride', 'Antidiabetic', 'MTF-2024-108', 85, 45.00, '2026-08-20', 'Novartis Pharma'),
    ('Atorvastatin 20mg', 'Atorvastatin Calcium', 'Cardiovascular', 'ATV-2024-019', 15, 140.00, '2025-12-10', 'Sun Pharma'),
    ('Cetirizine 10mg', 'Cetirizine Dihydrochloride', 'Antihistamine', 'CTZ-2024-088', 300, 28.00, '2027-09-01', 'Cipla Ltd'),
    ('Omeprazole 20mg', 'Omeprazole', 'Gastrointestinal', 'OMP-2024-055', 8, 65.00, '2025-06-30', 'AstraZeneca'),
    ('Azithromycin 500mg', 'Azithromycin Dihydrate', 'Antibiotics', 'AZM-2025-102', 95, 115.00, '2027-01-15', 'Lupin Ltd'),
    ('Ibuprofen 400mg', 'Ibuprofen', 'Analgesics', 'IBU-2024-311', 180, 22.00, '2026-10-10', 'Abbott India'),
    ('Pantoprazole 40mg', 'Pantoprazole Sodium', 'Gastrointestinal', 'PAN-2025-044', 140, 78.50, '2027-03-22', 'Alkem Laboratories'),
    ('Telmisartan 40mg', 'Telmisartan', 'Cardiovascular', 'TLM-2024-819', 12, 92.00, '2026-07-18', 'Torrent Pharma'),
    ('Glimepiride 2mg', 'Glimepiride', 'Antidiabetic', 'GLM-2025-007', 60, 54.00, '2027-05-30', 'Zydus Lifesciences'),
    ('Montelukast 10mg', 'Montelukast Sodium', 'Antihistamine', 'MLK-2024-633', 110, 135.00, '2026-12-05', 'Mankind Pharma'),
    ('Amlodipine 5mg', 'Amlodipine Besylate', 'Cardiovascular', 'AML-2025-204', 200, 38.00, '2027-08-14', "Dr. Reddy's Labs"),
    ('Ciprofloxacin 500mg', 'Ciprofloxacin Hydrochloride', 'Antibiotics', 'CPR-2024-512', 5, 72.00, '2025-11-20', 'Ranbaxy Ltd'),
    ('Vitamin D3 60K', 'Cholecalciferol', 'Vitamins & Minerals', 'VTD-2025-901', 160, 110.00, '2027-11-11', 'Cadila Healthcare'),
    ('Losartan 50mg', 'Losartan Potassium', 'Cardiovascular', 'LST-2024-118', 75, 68.00, '2026-09-09', 'Sun Pharma'),
    ('Doxycycline 100mg', 'Doxycycline Hyclate', 'Antibiotics', 'DOX-2025-305', 90, 82.00, '2027-02-28', 'Intas Pharmaceuticals'),
    ('Levocetirizine 5mg', 'Levocetirizine Dihydrochloride', 'Antihistamine', 'LCT-2024-772', 14, 42.00, '2026-05-19', 'Glenmark Pharma'),
    ('Ranitidine 150mg', 'Ranitidine Hydrochloride', 'Gastrointestinal', 'RNT-2024-401', 0, 18.00, '2025-04-10', 'JB Chemicals'),
    ('Multivitamin Capsules', 'Essential Minerals & B-Complex', 'Vitamins & Minerals', 'MVT-2025-610', 220, 150.00, '2028-01-01', 'Himalaya Wellness'),
    ('Clopidogrel 75mg', 'Clopidogrel Bisulfate', 'Cardiovascular', 'CPG-2024-888', 50, 125.00, '2026-10-31', 'Sanofi India'),
    ('Budesonide Inhaler', 'Budesonide 200mcg', 'Antihistamine', 'BDS-2025-412', 35, 310.00, '2027-06-15', 'Cipla Ltd')
]

DB_ENGINE = "UNKNOWN"
DB_NOTICE = ""

def init_mysql_if_possible():
    """Attempt to connect to MySQL, create pharmacy_db and medicines table with seed data."""
    global DB_ENGINE, DB_NOTICE
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
        conn.close()

        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS medicines (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    generic_name VARCHAR(150),
                    category VARCHAR(100) NOT NULL,
                    batch_number VARCHAR(50) NOT NULL UNIQUE,
                    quantity INT NOT NULL DEFAULT 0,
                    price DECIMAL(10, 2) NOT NULL,
                    expiry_date DATE NOT NULL,
                    supplier VARCHAR(150),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            cur.execute("SELECT COUNT(*) AS cnt FROM medicines")
            if cur.fetchone()["cnt"] < 20:
                cur.execute("TRUNCATE TABLE medicines")
                cur.executemany("""
                    INSERT INTO medicines (name, generic_name, category, batch_number, quantity, price, expiry_date, supplier)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, SAMPLE_DATA)
        conn.close()
        DB_ENGINE = "MySQL"
        DB_NOTICE = f"Connected to MySQL ({DB_HOST}:{DB_PORT}/{DB_NAME})"
        print(f"[✓] MySQL Connected: {DB_NOTICE}")
        return True
    except pymysql.MySQLError as err:
        DB_ENGINE = "SQLite"
        DB_NOTICE = f"MySQL Auth/Connection: {err.args[1] if len(err.args) > 1 else str(err)}. Using local storage until .env password is updated."
        print(f"[!] {DB_NOTICE}")
        init_sqlite()
        return False

def init_sqlite():
    """Fallback local database for instant zero-config startup."""
    conn = sqlite3.connect(SQLITE_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            generic_name TEXT,
            category TEXT NOT NULL,
            batch_number TEXT NOT NULL UNIQUE,
            quantity INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL,
            expiry_date TEXT NOT NULL,
            supplier TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("SELECT COUNT(*) FROM medicines")
    cnt = cur.fetchone()[0]
    if cnt < 20:
        cur.execute("DELETE FROM medicines")
        cur.executemany("""
            INSERT INTO medicines (name, generic_name, category, batch_number, quantity, price, expiry_date, supplier)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, SAMPLE_DATA)
    conn.commit()
    conn.close()

# Initialize DB on module startup
init_mysql_if_possible()

def get_db():
    """Returns database connection based on active engine."""
    if DB_ENGINE == "MySQL":
        return pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
    else:
        conn = sqlite3.connect(SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        return conn

# ==========================================================
# FastAPI Application & CORS
# ==========================================================
app = FastAPI(
    title="Pharmacy Data Management System API",
    version="1.0.0",
    description="Professional Pharmacy DBMS Backend"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# Models
# ==========================================================
class MedicineBase(BaseModel):
    name: str = Field(...)
    generic_name: Optional[str] = Field(None)
    category: str = Field(...)
    batch_number: str = Field(...)
    quantity: int = Field(..., ge=0)
    price: float = Field(..., ge=0.0)
    expiry_date: date = Field(...)
    supplier: Optional[str] = Field(None)

# ==========================================================
# Routes
# ==========================================================
@app.get("/", include_in_schema=False)
def serve_index():
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Pharmacy Management System is active."}

@app.get("/api/status")
def get_system_status():
    """Operational health telemetry for client UI."""
    return {
        "status": "healthy",
        "service": "MedPulse Pharmacy Operations Core",
        "version": "2.4.0",
        "engine": DB_ENGINE,
        "notice": DB_NOTICE,
        "timestamp": date.today().isoformat()
    }

@app.get("/api/medicines")
def get_medicines(search: Optional[str] = None):
    """Retrieve all medicines ordered chronologically (oldest to newest) so new registrations appear at the end."""
    conn = get_db()
    try:
        cur = conn.cursor()
        if DB_ENGINE == "MySQL":
            if search:
                sql = """
                    SELECT id, name, generic_name, category, batch_number, 
                           quantity, CAST(price AS DOUBLE) as price, 
                           DATE_FORMAT(expiry_date, '%Y-%m-%d') as expiry_date, 
                           supplier, created_at 
                    FROM medicines 
                    WHERE name LIKE %s OR generic_name LIKE %s OR category LIKE %s OR batch_number LIKE %s
                    ORDER BY id ASC
                """
                like_term = f"%{search}%"
                cur.execute(sql, (like_term, like_term, like_term, like_term))
            else:
                sql = """
                    SELECT id, name, generic_name, category, batch_number, 
                           quantity, CAST(price AS DOUBLE) as price, 
                           DATE_FORMAT(expiry_date, '%Y-%m-%d') as expiry_date, 
                           supplier, created_at 
                    FROM medicines ORDER BY id ASC
                """
                cur.execute(sql)
            rows = cur.fetchall()
        else:
            # SQLite fallback
            if search:
                sql = """
                    SELECT id, name, generic_name, category, batch_number, 
                           quantity, price, expiry_date, supplier, created_at 
                    FROM medicines 
                    WHERE name LIKE ? OR generic_name LIKE ? OR category LIKE ? OR batch_number LIKE ?
                    ORDER BY id ASC
                """
                like_term = f"%{search}%"
                cur.execute(sql, (like_term, like_term, like_term, like_term))
            else:
                sql = """
                    SELECT id, name, generic_name, category, batch_number, 
                           quantity, price, expiry_date, supplier, created_at 
                    FROM medicines ORDER BY id ASC
                """
                cur.execute(sql)
            rows = [dict(row) for row in cur.fetchall()]
        return rows
    finally:
        conn.close()

@app.post("/api/medicines", status_code=status.HTTP_201_CREATED)
def add_medicine(med: MedicineBase):
    """Register a new medicine."""
    conn = get_db()
    try:
        cur = conn.cursor()
        if DB_ENGINE == "MySQL":
            cur.execute("SELECT id FROM medicines WHERE batch_number = %s", (med.batch_number,))
        else:
            cur.execute("SELECT id FROM medicines WHERE batch_number = ?", (med.batch_number,))
            
        if cur.fetchone():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Batch number '{med.batch_number}' already exists in inventory."
            )

        if DB_ENGINE == "MySQL":
            cur.execute("""
                INSERT INTO medicines (name, generic_name, category, batch_number, quantity, price, expiry_date, supplier)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (med.name, med.generic_name, med.category, med.batch_number, med.quantity, med.price, med.expiry_date, med.supplier))
            new_id = cur.lastrowid
        else:
            cur.execute("""
                INSERT INTO medicines (name, generic_name, category, batch_number, quantity, price, expiry_date, supplier)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (med.name, med.generic_name, med.category, med.batch_number, med.quantity, med.price, str(med.expiry_date), med.supplier))
            conn.commit()
            new_id = cur.lastrowid

        return {"success": True, "message": "Medicine added successfully", "id": new_id, "engine": DB_ENGINE}
    finally:
        conn.close()

@app.delete("/api/medicines/{medicine_id}")
def delete_medicine(medicine_id: int):
    """Delete a medicine by ID."""
    conn = get_db()
    try:
        cur = conn.cursor()
        if DB_ENGINE == "MySQL":
            cur.execute("DELETE FROM medicines WHERE id = %s", (medicine_id,))
            affected = cur.rowcount
        else:
            cur.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))
            conn.commit()
            affected = cur.rowcount

        if affected == 0:
            raise HTTPException(status_code=404, detail="Medicine not found")
        return {"success": True, "message": f"Medicine #{medicine_id} deleted successfully"}
    finally:
        conn.close()

class StockAdjustModel(BaseModel):
    amount: int = Field(..., ge=1)
    type: str = Field(..., pattern="^(dispense|restock)$")

@app.post("/api/medicines/{medicine_id}/adjust")
def adjust_medicine_stock(medicine_id: int, data: StockAdjustModel):
    """Dispense (decrement) or Restock (increment) units."""
    conn = get_db()
    try:
        cur = conn.cursor()
        if DB_ENGINE == "MySQL":
            cur.execute("SELECT quantity, name FROM medicines WHERE id = %s", (medicine_id,))
            row = cur.fetchone()
        else:
            cur.execute("SELECT quantity, name FROM medicines WHERE id = ?", (medicine_id,))
            r = cur.fetchone()
            row = dict(r) if r else None

        if not row:
            raise HTTPException(status_code=404, detail="Medicine record not found")

        current_qty = row["quantity"]
        if data.type == "dispense":
            if current_qty < data.amount:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient inventory! Only {current_qty} units available to dispense."
                )
            new_qty = current_qty - data.amount
        else:
            new_qty = current_qty + data.amount

        if DB_ENGINE == "MySQL":
            cur.execute("UPDATE medicines SET quantity = %s WHERE id = %s", (new_qty, medicine_id))
        else:
            cur.execute("UPDATE medicines SET quantity = ? WHERE id = ?", (new_qty, medicine_id))
            conn.commit()

        action_word = "dispensed" if data.type == "dispense" else "restocked"
        return {
            "success": True,
            "message": f"Successfully {action_word} {data.amount} unit(s) of {row['name']}. New balance: {new_qty}",
            "new_quantity": new_qty
        }
    finally:
        conn.close()

@app.get("/api/stats")
def get_inventory_stats():
    """Aggregate KPIs."""
    conn = get_db()
    try:
        cur = conn.cursor()
        sql = """
            SELECT 
                COUNT(*) AS total_medicines,
                COALESCE(SUM(quantity), 0) AS total_units,
                COALESCE(SUM(quantity * price), 0) AS total_inventory_value,
                SUM(CASE WHEN quantity <= 15 THEN 1 ELSE 0 END) AS low_stock_count
            FROM medicines
        """
        cur.execute(sql)
        row = cur.fetchone()
        stats = dict(row) if not isinstance(row, dict) else row
        stats['total_inventory_value'] = float(stats.get('total_inventory_value') or 0.0)
        return stats
    finally:
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
