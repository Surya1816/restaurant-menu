import os
import pymssql
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__, static_folder='.')
CORS(app)

DB_HOST = os.environ.get("DB_HOST", "")
DB_NAME = os.environ.get("DB_NAME", "RestaurantDB")
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASS = os.environ.get("DB_PASS", "")

def get_db_connection(database=DB_NAME):
    return pymssql.connect(
        server=DB_HOST,
        port=1433,
        user=DB_USER,
        password=DB_PASS,
        database=database
    )

def init_db():
    master_conn = get_db_connection(database="master")
    master_conn.autocommit(True)
    master_cursor = master_conn.cursor()
    master_cursor.execute(f"IF DB_ID('{DB_NAME}') IS NULL CREATE DATABASE [{DB_NAME}]")
    master_conn.close()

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

@app.route('/')
def home():
    return send_from_directory('.', 'login.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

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
        "INSERT INTO customer_checkins (name, table_number, mobile_number, checkin_time) VALUES (%s, %s, %s, %s)",
        (name, table_number, mobile_number, checkin_time)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Check-in saved to AWS RDS!"}), 201

@app.route('/api/customers', methods=['GET'])
def get_customers():
    conn = get_db_connection()
    cursor = conn.cursor(as_dict=True)
    cursor.execute("SELECT id, name, table_number, mobile_number, checkin_time FROM customer_checkins ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)