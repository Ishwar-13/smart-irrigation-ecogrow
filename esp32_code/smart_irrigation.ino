#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// --- Configuration ---
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Replace with your computer's local IP address (where Flask app is running)
// e.g. "http://192.168.1.100:5000/api/esp32/update"
const char* serverName = "http://YOUR_SERVER_IP:5000/api/esp32/update";

// --- Pins ---
#define DHTPIN 4          // DHT22 Data pin
#define DHTTYPE DHT22     // Sensor type
#define SOIL_PIN 34       // Analog pin for Capacitive Soil Moisture Sensor
#define RELAY_PIN 5       // Digital pin for Relay (Controls DC Pump)

DHT dht(DHTPIN, DHTTYPE);

// Soil Moisture Calibration Values (Adjust based on your sensor)
// Submerge sensor in water to get AIR_VAL (e.g. 1500) and dry air to get WATER_VAL (e.g. 3000)
// wait, capacitive outputs lower value in water, higher in air usually.
const int AIR_VAL = 3500;
const int WATER_VAL = 1500;

unsigned long lastTime = 0;
// Timer set to 10 seconds (10000) for testing, adjust for production (e.g. 60000 for 1 min)
unsigned long timerDelay = 10000;

void setup() {
  Serial.begin(115200);

  // Initialize sensors and pins
  dht.begin();
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH); // Many relays are Active LOW - modify if needed

  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.println("Connecting to WiFi...");
  while(WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.print("Connected to WiFi network with IP Address: ");
  Serial.println(WiFi.localIP());
  
  Serial.println("Timer set to 10 seconds (time between requests)");
}

void loop() {
  if ((millis() - lastTime) > timerDelay) {
    // Check WiFi connection status
    if(WiFi.status()== WL_CONNECTED){
      
      // 1. Read DHT22 Sensor
      float temp = dht.readTemperature();
      float hum = dht.readHumidity();

      // Check if any reads failed and exit early
      if (isnan(temp) || isnan(hum)) {
        Serial.println("Failed to read from DHT sensor!");
        temp = 0.0; hum = 0.0;
      }

      // 2. Read Soil Moisture Sensor
      int soilAnalog = analogRead(SOIL_PIN);
      // Convert analog value to percentage (0 - 100%)
      float soilPercent = map(soilAnalog, AIR_VAL, WATER_VAL, 0, 100);
      
      // Clamp values between 0 and 100
      if(soilPercent > 100) soilPercent = 100;
      if(soilPercent < 0) soilPercent = 0;

      Serial.println("--- Sensors ---");
      Serial.print("Temp: "); Serial.print(temp); Serial.println("*C");
      Serial.print("Humidity: "); Serial.print(hum); Serial.println("%");
      Serial.print("Soil Moisture: "); Serial.print(soilPercent); Serial.println("%");
      Serial.print("Soil Analog Raw: "); Serial.println(soilAnalog);

      // 3. Prepare JSON HTTP POST request
      HTTPClient http;
      http.begin(serverName);
      http.addHeader("Content-Type", "application/json");

      // Serialize JSON
      StaticJsonDocument<200> doc;
      doc["temperature"] = temp;
      doc["humidity"] = hum;
      doc["soil_moisture"] = soilPercent;

      String requestBody;
      serializeJson(doc, requestBody);

      // 4. Send POST request
      int httpResponseCode = http.POST(requestBody);

      if (httpResponseCode > 0) {
        Serial.print("HTTP Response code: ");
        Serial.println(httpResponseCode);
        String payload = http.getString();
        Serial.println(payload);

        // 5. Parse response to get pump state
        StaticJsonDocument<200> responseDoc;
        DeserializationError error = deserializeJson(responseDoc, payload);

        if (!error) {
          int pumpState = responseDoc["pump"]; // 1 for ON, 0 for OFF
          if (pumpState == 1) {
            digitalWrite(RELAY_PIN, LOW); // Active Low Relay - turns ON
            Serial.println("Command Received: Pump TURNED ON");
          } else {
            digitalWrite(RELAY_PIN, HIGH); // Turns OFF
            Serial.println("Command Received: Pump TURNED OFF");
          }
        }
      }
      else {
        Serial.print("Error code: ");
        Serial.println(httpResponseCode);
      }
      http.end();
    }
    else {
      Serial.println("WiFi Disconnected");
    }
    lastTime = millis();
  }
}
