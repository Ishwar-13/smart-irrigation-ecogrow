# Smart Irrigation System - EcoGrow 🌱

A real-time, fully structured smart irrigation system offering monitoring, pump control, and scheduling, built with a premium glassmorphic UI.

## Technology Stack
- **Web UI**: Vanilla HTML/CSS/JS with a highly premium dynamic Glassmorphic UI and Dark/Light Mode. Chart.js for real-time sensor graphs.
- **Backend / Database**: Python (Flask) with an SQLite database (Zero configuration necessary).
- **IoT Hardware**: ESP32 with C++.

## Project Structure
```text
smart-irrigation-ecogrow/
  ├── app.py                 # Main Flask server and APIs
  ├── database.py            # SQLite database schema and helper functions
  ├── requirements.txt       # Python dependencies
  ├── test_data.py           # Used to simulate ESP32 data for testing the UI
  ├── esp32_code/
  │   └── smart_irrigation.ino  # The actual C++ code to upload to the ESP32
  ├── static/
  │   ├── css/styles.css     # Premium UI theme & animations
  │   └── js/main.js         # Async UI updates, charts, API fetching
  └── templates/
      └── index.html         # Main dashboard layout
```

## Running the Web Server
1. Open PowerShell and navigate to the project directory:
   ```bash
   cd smart-irrigation-ecogrow
   ```
2. Install the necessary Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open your browser and go to: **[http://localhost:5000](http://localhost:5000)**

*(Optional)* If you don't have the ESP32 connected yet but want to see the charts populate dynamically, run this in a new terminal:
```bash
python test_data.py
```

## ESP32 Setup Instructions

1. Open `esp32_code/smart_irrigation.ino` using the **Arduino IDE**.
2. Install the required Arduino libraries if you haven't already:
   - `DHT sensor library` by Adafruit
   - `ArduinoJson` by Benoit Blanchon
   - `WiFi` and `HTTPClient` (usually included w/ ESP32 Core)
3. **Configure Settings** in the code:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   // Replace YOUR_SERVER_IP with the local IP address of the Windows machine running the Flask app
   const char* serverName = "http://YOUR_SERVER_IP:5000/api/esp32/update"; 
   ```
4. **Hardware Connections**:
   - **DHT22**: Data pin to ESP32 Pin `4`
   - **Soil Moisture Sensor**: Analog pin to ESP32 Pin `34`
   - **1-Channel Relay**: Digital IN to ESP32 Pin `5`
5. Connect your 12V Water Pump to the Power Supply (12V adapter) through the Relay (COM to power, NO to positive on pump, negative to negative).
6. Click **Upload** in the Arduino IDE.

## Features Included
- **Auto Mode**: Listens to the Soil Moisture percentage. If it gets too low (default < 30%), the system automatically turns on the pump to water the plants! Once the water is absorbed, the system shuts the pump off.
- **Manual Mode**: Instantly flip a switch in the dashboard to toggle the physical hardware relay.
- **Scheduling System**: Set specific times of the day (e.g. 08:00 AM for 10 mins) for the pump to automatically actuate.
- **Data Logging**: All values from the environmental sensors are stored natively in an SQLite database `irrigation.db`.
- **Premium Interface**: Enjoy a modern dashboard with dynamic bubble animations, light and dark themes, and soft UI components.
