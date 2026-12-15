# secrets_example.py
# Template for your Wi-Fi credentials.
# On the Pico: rename this file to secrets.py and enter your own values.
# Never upload your real secrets.py to GitHub.

WIFI_SSID = "YourNetwork"
WIFI_PASSWORD = "YourPassword"

# Regulatory radio domain for the CYW43 chip (optional).
# If missing, config.WIFI_COUNTRY_DEFAULT applies.
WIFI_COUNTRY = "DE"

MQTT_USER = "YourMqttDevice"     # Home-Assistant-Benutzer fuer den Mosquitto-Broker
MQTT_PASSWORD = "YourMqttPassword"
