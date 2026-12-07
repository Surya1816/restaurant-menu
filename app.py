import os
import pyodbc
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__, static_folder='.')
CORS(app)

# Read database credentials securely from Environment Variables
DB_HOST = os.environ.get("DB_HOST", "YOUR_RDS_ENDPOINT_HERE")
DB_NAME = os.environ.get("DB_NAME", "RestaurantDB")
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASS = os.environ.get("DB_PASS", "YOUR_DB_PASSWORD_HERE")

def get_db_connection(database=DB_NAME):
    conn_str = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={DB_HOST},1433;"
        f"DATABASE={database};"
        f"UID={DB_USER};"
        f"PWD={DB_PASS};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

# 1. Create the database and table automatically if they don't exist
def init_db():
    # Connect to 'master' first to create RestaurantDB if needed
    master_conn = get_db_connection(database="master")
    master_conn.autocommit = True
    master_cursor = master_conn.cursor()
    master_cursor.execute(f"IF DB_ID('{DB_NAME}') IS NULL CREATE DATABASE [{DB_NAME}]")
    master_conn.close()

    # Now connect to RestaurantDB and create the table
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        IF OBJECT_ID('customer_checkins', 'U') IS NULL
        CREATE TABLE customer_checkins (
            id INT IDENTITY(1,1) PRIMARY KEY,
            name NVARCHAR(100) NOT NULL,
            table_number NVARCHAR(50) NOT NULL,
            mobile_number NVARCHAR(20) NOT NULL,
            checkin_time DATETIME NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# 2. Serve the HTML, CSS, and JS files
@app.route('/')
def home():
    return send_from_directory('.', 'login.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# 3. Save customer check-in details to AWS RDS SQL Server
@app.route('/api/checkin', methods=['POST'])
def save_checkin():
    data = request.get_json()
    name = data.get('name')
    table_number = data.get('table')
    mobile_number = data.get('mobile')
    checkin_time = datetime.now()

    if not name or not table_number or not mobile_number:
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customer_checkins (name, table_number, mobile_number, checkin_time) VALUES (?, ?, ?, ?)",
        (name, table_number, mobile_number, checkin_time)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Check-in saved to AWS RDS!"}), 201

# 4. View all checked-in customers from AWS RDS
@app.route('/api/customers', methods=['GET'])
def get_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, table_number, mobile_number, checkin_time FROM customer_checkins ORDER BY id DESC")
    columns = [column[0] for column in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
