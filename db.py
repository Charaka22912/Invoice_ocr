import sqlite3

DB_NAME = "invoice_processing.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE,
            invoice_number TEXT DEFAULT 'N/A',
            invoice_date TEXT,
            supplier_name TEXT DEFAULT 'N/A',
            po_number TEXT DEFAULT 'N/A',
            total_amount TEXT DEFAULT 'N/A',
            status TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_invoice(filename, number, date, supplier, po_number,total, status="inprocess"):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO invoices 
        (filename, invoice_number, invoice_date, supplier_name,po_number, total_amount, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (filename, number, date, supplier, po_number,total, status))
    conn.commit()
    conn.close()

def update_status(filename, new_status):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE invoices SET status = ? WHERE filename = ?
    ''', (new_status, filename))
    conn.commit()
    conn.close()

def get_invoices_by_status(status):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT filename, invoice_number, invoice_date, supplier_name,po_number, total_amount 
        FROM invoices WHERE status = ?
    ''', (status,))
    rows = cursor.fetchall()
    conn.close()
    return rows

init_db()