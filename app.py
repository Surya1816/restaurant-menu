from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
from datetime import datetime

app = Flask(__name__, static_folder='.')
CORS(app)

import os
os.makedirs("data", exist_ok=True)
DB_NAME = "data/restaurant.db"


# 1. Create the SQLite database and customers table automatically
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            table_number TEXT NOT NULL,
            mobile_number TEXT NOT NULL,
            checkin_time TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# 2. Serve the HTML, CSS, and JS files directly from Python
@app.route('/')
def home():
    return send_from_directory('.', 'login.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# 3. API Endpoint to save customer check-in details to the database
@app.route('/api/checkin', methods=['POST'])
def save_checkin():
    data = request.get_json()
    name = data.get('name')
    table_number = data.get('table')
    mobile_number = data.get('mobile')
    checkin_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not name or not table_number or not mobile_number:
        return jsonify({"error": "All fields are required"}), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customer_checkins (name, table_number, mobile_number, checkin_time) VALUES (?, ?, ?, ?)",
        (name, table_number, mobile_number, checkin_time)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Check-in saved successfully!"}), 201

# 4. Admin API Endpoint so YOU can view all checked-in customers in your browser
@app.route('/api/customers', methods=['GET'])
def get_customers():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customer_checkins ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
