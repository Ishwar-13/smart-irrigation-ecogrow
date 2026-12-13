# Run Guide — Smart Irrigation System (EcoGrow)

## 1. Required System Tools & Runtime
- **Python** (`>= 3.10`) with `pip` and `venv`
- **SQLite** (built into Python — no separate database server needed)
- **Arduino IDE** *(Optional — only needed if uploading firmware to an ESP32)*

## 2. Libraries & Packages Needed

### Python (`requirements.txt`)
- `Flask` (`>= 3.0.2`) — Web server and REST API
- `APScheduler` (`>= 3.10.4`) — Background auto-mode & schedule manager
- `waitress` (`>= 3.0.0`) — Production WSGI server
- `requests` (`>= 2.31.0`) — Used by `test_data.py` simulator

### ESP32 Arduino Libraries *(Optional, for `esp32_code/smart_irrigation.ino`)*
- `DHT sensor library` (by Adafruit)
- `ArduinoJson` (by Benoit Blanchon)
- `WiFi` & `HTTPClient` (included in ESP32 board package)

---

## 3. Commands to Install & Run

### Terminal 1 — Setup & Start the Flask Server
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
Open **http://127.0.0.1:5000** in your browser.

### Terminal 2 — Simulate ESP32 Sensor Readings (Optional, without hardware)
```bash
source .venv/bin/activate
python3 test_data.py
```
