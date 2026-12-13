import sqlite3
import os
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "irrigation.db")

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Table for sensor telemetry
    c.execute('''
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            temperature REAL,
            humidity REAL,
            soil_moisture REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table for pump state (only 1 row ever exists)
    c.execute('''
        CREATE TABLE IF NOT EXISTS pump_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            is_on INTEGER DEFAULT 0,
            mode TEXT DEFAULT 'manual', -- 'manual' or 'auto'
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table for scheduling (simplified scheduling)
    c.execute('''
        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_time TEXT, -- HH:MM format
            duration_minutes INTEGER,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Initialize pump_state if empty
    c.execute('SELECT COUNT(*) FROM pump_state')
    if c.fetchone()[0] == 0:
        c.execute('INSERT INTO pump_state (id, is_on, mode) VALUES (1, 0, "manual")')

    conn.commit()
    conn.close()

def insert_sensor_data(temp, hum, soil):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO sensor_data (temperature, humidity, soil_moisture)
        VALUES (?, ?, ?)
    ''', (temp, hum, soil))
    conn.commit()
    conn.close()

def get_latest_sensor_data():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM sensor_data ORDER BY id DESC LIMIT 1')
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"temperature": 0, "humidity": 0, "soil_moisture": 0, "timestamp": ""}

def get_historical_sensor_data(limit=20):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM sensor_data ORDER BY id DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]

def get_pump_state():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM pump_state WHERE id = 1')
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"is_on": 0, "mode": "manual"}

def set_pump_state(is_on=None, mode=None):
    conn = get_db_connection()
    c = conn.cursor()
    updates = []
    params = []
    if is_on is not None:
        updates.append("is_on = ?")
        params.append(is_on)
    if mode is not None:
        updates.append("mode = ?")
        params.append(mode)
    
    if updates:
        params.append(datetime.now().isoformat())
        query = f"UPDATE pump_state SET {', '.join(updates)}, updated_at = ? WHERE id = 1"
        c.execute(query, tuple(params))
        conn.commit()
    conn.close()

def get_schedules():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM schedule')
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_schedule(start_time, duration_minutes):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO schedule (start_time, duration_minutes, is_active)
        VALUES (?, ?, 1)
    ''', (start_time, duration_minutes))
    conn.commit()
    conn.close()

def delete_schedule(schedule_id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('DELETE FROM schedule WHERE id = ?', (schedule_id,))
    conn.commit()
    conn.close()
