import requests
import random
import time
import math

URL = "http://127.0.0.1:5000/api/esp32/update"

print("Starting to send simulated ESP32 data...")
t = 0
while True:
    # Simulate a diurnal cycle
    temp = 25.0 + 5.0 * math.sin(t * 0.1) + random.uniform(-0.5, 0.5)
    hum = 60.0 + 10.0 * math.cos(t * 0.1) + random.uniform(-2, 2)
    soil = 45.0 - (t % 20) + random.uniform(-1, 1) # simulate drying out slowly
    
    if soil < 0: soil = 0
    if soil > 100: soil = 100

    data = {
        "temperature": round(temp, 2),
        "humidity": round(hum, 2),
        "soil_moisture": round(soil, 2)
    }

    try:
        response = requests.post(URL, json=data)
        print(f"Sent: {data} -> Response: {response.json()}")
    except Exception as e:
        print("Error sending data. Is the Flask app running?", e)
    
    t += 1
    time.sleep(5)
