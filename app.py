from flask import Flask, render_template, request, jsonify
import database
from apscheduler.schedulers.background import BackgroundScheduler
import datetime
import atexit

app = Flask(__name__)

# Initialize DB on startup
with app.app_context():
    database.init_db()

# --- Auto Mode & Scheduling Logic ---
SOIL_MOISTURE_THRESHOLD = 30.0  # percentage below which we turn on pump in Auto mode
_schedule_pump_active = False


def irrigation_manager():
    global _schedule_pump_active
    state = database.get_pump_state()
    latest_data = database.get_latest_sensor_data()

    # 1. Handle Auto Mode (Based on Soil Moisture)
    if state['mode'] == 'auto':
        _schedule_pump_active = False
        soil = latest_data.get('soil_moisture', 100)
        if soil < SOIL_MOISTURE_THRESHOLD and state['is_on'] == 0:
            database.set_pump_state(is_on=1)
            print("Auto Mode: Soil is dry. Pump turned ON.")
        elif soil >= (SOIL_MOISTURE_THRESHOLD + 20) and state['is_on'] == 1:
            database.set_pump_state(is_on=0)
            print("Auto Mode: Soil is moist. Pump turned OFF.")
        return

    # 2. Handle Scheduling (when not in auto mode)
    now = datetime.datetime.now()
    current_time_str = now.strftime("%H:%M")
    in_active_window = False

    schedules = database.get_schedules()
    for sch in schedules:
        if sch['is_active']:
            start = datetime.datetime.strptime(sch['start_time'], "%H:%M").replace(
                year=now.year, month=now.month, day=now.day
            )
            end = start + datetime.timedelta(minutes=sch['duration_minutes'])
            if start <= now <= end:
                in_active_window = True
                break

    if in_active_window:
        if state['is_on'] == 0:
            database.set_pump_state(is_on=1)
            print(f"Schedule Activated: Pump ON at {current_time_str}")
        _schedule_pump_active = True
    elif _schedule_pump_active:
        if state['is_on'] == 1:
            database.set_pump_state(is_on=0)
            print(f"Schedule Ended: Pump OFF at {current_time_str}")
        _schedule_pump_active = False


def _shutdown_scheduler():
    try:
        if scheduler.running:
            scheduler.shutdown(wait=False)
    except Exception:
        pass


scheduler = BackgroundScheduler()
scheduler.add_job(func=irrigation_manager, trigger="interval", seconds=30)
scheduler.start()
atexit.register(_shutdown_scheduler)

# --- Web Routes ---
@app.route('/')
def index():
    return render_template('index.html')

# --- API Routes for ESP32 ---
@app.route('/api/esp32/update', methods=['POST'])
def esp32_update():
    """
    ESP32 hits this endpoint to post sensor data and receive pump command.
    Request: {"temperature": 25.5, "humidity": 60, "soil_moisture": 45}
    Response: {"pump": 1} or {"pump": 0}
    """
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400
        
    temp = data.get('temperature', 0)
    hum = data.get('humidity', 0)
    soil = data.get('soil_moisture', 0)
    
    database.insert_sensor_data(temp, hum, soil)
    
    state = database.get_pump_state()
    return jsonify({
        "pump": state['is_on']
    }), 200

# --- API Routes for Frontend Dashboard ---
@app.route('/api/dashboard/data', methods=['GET'])
def get_dashboard_data():
    latest = database.get_latest_sensor_data()
    history = database.get_historical_sensor_data()
    state = database.get_pump_state()
    return jsonify({
        "latest": latest,
        "history": history,
        "pump_state": state
    })

@app.route('/api/pump', methods=['POST'])
def update_pump():
    global _schedule_pump_active
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400
    if 'is_on' in data:
        _schedule_pump_active = False
        database.set_pump_state(is_on=int(data['is_on']))
    if 'mode' in data:
        if data['mode'] not in ('manual', 'auto'):
            return jsonify({"error": "mode must be 'manual' or 'auto'"}), 400
        database.set_pump_state(mode=data['mode'])
    return jsonify({"success": True, "state": database.get_pump_state()})


@app.route('/api/schedules', methods=['GET'])
def get_schedules():
    return jsonify(database.get_schedules())


@app.route('/api/schedules', methods=['POST'])
def create_schedule():
    data = request.get_json(silent=True)
    if not data or not data.get('start_time') or not data.get('duration_minutes'):
        return jsonify({"error": "start_time and duration_minutes are required"}), 400
    try:
        datetime.datetime.strptime(data['start_time'], "%H:%M")
        duration = int(data['duration_minutes'])
        if duration <= 0:
            raise ValueError("duration_minutes must be positive")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    database.add_schedule(data['start_time'], duration)
    return jsonify({"success": True})

@app.route('/api/schedules/<int:id>', methods=['DELETE'])
def delete_schedule(id):
    database.delete_schedule(id)
    return jsonify({"success": True})

if __name__ == '__main__':
    # Run using a production server if needed, or dev mode.
    # waitress is specified in requirements for windows support.
    # from waitress import serve
    # serve(app, host='0.0.0.0', port=5000)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
