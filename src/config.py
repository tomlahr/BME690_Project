# config.py
# Zentrale Konfiguration - Pins, Intervalle, Kalibrierwerte, Selbsttest-Grenzen.

# ── Display (SPI) ──────────────────────────────────────────
DISP_CS, DISP_RST, DISP_BL = 9, 12, 13
DISP_SCK, DISP_MOSI, DISP_DC = 10, 11, 8

# ── Sensor (I2C) ───────────────────────────────────────────
I2C_SDA, I2C_SCL = 4, 5
BME_ADDRESS = 0x76  # bestaetigt korrekt - der 0x77-Scan war vermutlich ein
                     # Artefakt der Verbindungsstoerung, die kurz danach zum
                     # kompletten Verbindungsabbruch fuehrte, keine echte
                     # Adressaenderung am Sensor

# ── Kalibrierung ───────────────────────────────────────────
# Kalibrierpaket 2026-09-24, Abgleich gegen SwitchBot (5 cm daneben) und
# Wandsensor: 23.09. 17:22 und 20:37, 24.09. vormittags.
# TEMP_OFFSET wird zum Rohwert ADDIERT (Eigenwaerme -> Sensor liest zu hoch).
# Der BME690 lag mit dem alten Wert -3.4 konstant +0.3..+0.4 C zu hoch.
# Nachkontrolle 24.09. 16:38 und 21:34 mit -3.8: beide Male -0.6 C unter
# SwitchBot/Wandsensor -> Wert auf -3.2 korrigiert (Ursache der Differenz
# zu den Vortagspunkten ungeklaert).
TEMP_OFFSET = -3.2
# Feuchte: erst physikalisch per Magnus auf die korrigierte Temperatur
# umrechnen (gleiche Wasserdampfmenge, kuehlere Luft -> hoehere rel. Feuchte),
# dann HUMIDITY_TRIM in %-Punkten addieren. Der Trim gleicht einen eigenen
# Fehler des Feuchtesensors aus: nach Magnus fehlten +7.2/+7.2/+6.8 Punkte.
# Vorlaeufig additiv; ob Faktor oder Betrag besser passt, zeigt sich erst
# bei deutlich anderer Feuchte (Heizperiode, 35-45 %).
# Ersetzt das fruehere HUMIDITY_OFFSET = 18 (additiv, ohne Magnus).
HUMIDITY_TRIM = 7.0
# DWD-Vergleich (2026-09-xx): BME690 zeigte 1012 hPa bei 1013 hPa Referenz -> zu niedrig.
PRESSURE_OFFSET = 1.0

# ── Heizerprofil ───────────────────────────────────────────
HEATER_TEMP = 320
HEATER_DURATION_MS = 150

# ── Selbsttest-Naeherung ───────────────────────────────────
# Boschs eigener Selbsttest prueft u.a. den internen Heizstrom-Regelwert
# (idac) - der ist ueber diese Bibliothek nicht zugaenglich (bestaetigt per
# REPL: bme.read() liefert keine idac-Werte). Stattdessen: Heizerstabilitaet,
# Gaswert-Gueltigkeit, und Plausibilitaetsspannen fuer alle vier Messgroessen -
# nach dem Vorbild von Boschs eigenem analyze_sensor_data() in bme69x.c.
#
# WICHTIG: TEMP_MIN_C/TEMP_MAX_C/PRES_MIN_HPA/... sind GROSSZUEGIGE, selbst
# gewaehlte Plausibilitaetsgrenzen (z.B. "Zimmertemperatur, kein Vakuum") -
# NICHT Boschs exakte interne Konstanten (BME69X_MIN_TEMPERATURE etc.), die
# in bme69x_defs.h stehen und mir nicht vorliegen. Ziel ist "Sensor komplett
# kaputt/getrennt erkennen", nicht Boschs Werksgrenzen 1:1 nachzubilden.
SELFTEST_WINDOW = 5
GAS_MIN_KOHM = 0.5
GAS_MAX_KOHM = 5000.0
TEMP_MIN_C = -10.0
TEMP_MAX_C = 60.0
PRES_MIN_HPA = 900.0
PRES_MAX_HPA = 1100.0
HUM_MIN_PCT = 0.0
HUM_MAX_PCT = 100.0

# Haupttrend: echte 3-Stunden-Drucktendenz (Standard-Meteorologie, z.B. bei
# METAR/SYNOP-Meldungen so verwendet), nicht mehr nur 30 Minuten. 180 Minuten
# = die volle Ringpuffer-Laenge (siehe HISTORY_SIZE), der Trend braucht also
# ca. 3h Laufzeit, bis er zum ersten Mal verfuegbar ist.
#
# Schwellenwert-Recherche (2026-09-xx): Quellen reichen von ~0.8 hPa/3h
# (Home-Assistant-DIY-Anleitung fuer Hobby-Sensoren, mit dem Hinweis "Startwert,
# keine Naturkonstante") bis ~3 hPa/3h (verbreiteter Seefahrt-/Flugwetter-
# Schwellenwert fuer "Sturmwarnung/Frontdurchgang"). PRESSURE_TREND_THRESHOLD
# ist bewusst dazwischen angesetzt - strenger als der twitchy DIY-Wert (unser
# Sensor hat durchs 1x-Oversampling zusaetzliches Rauschen), aber weit unter
# der Sturmwarnschwelle. Wie immer: Startwert, kein hergeleiteter Fixwert.
PRESSURE_TREND_WINDOW_MIN = 180
PRESSURE_TREND_THRESHOLD = 1.5  # hPa Aenderung ueber das volle Fenster

# "Anklopfen": vergleicht die Steigung der juengsten 10 Minuten gegen die
# davor liegenden 20 Minuten (Luftdruck), um einen Umschwung frueher zu
# erkennen als im 3-Stunden-Gesamttrend. SWING_MINUTES_NEW/OLD und die
# Schwelle sind selbst gewaehlte Startwerte - noch nicht in der Praxis
# gegen echte Wetterwechsel kalibriert.
PRESSURE_SWING_MINUTES_NEW = 10
PRESSURE_SWING_MINUTES_OLD = 20
PRESSURE_SWING_THRESHOLD = 0.05  # hPa/Minute Unterschied, ab dem "auf"/"ab" gilt

# ── Relative IAQ (gemeinsames Modul iaq.py, identisch beim Enviro+) ──
IAQ_HALFLIFE_H = 6.0          # Huellkurven vergessen alte Extremwerte mit dieser Halbwertszeit
IAQ_MIN_RATIO = 2.0           # Mindestspanne hi/lo; gleichbleibende Luft zeigt "gut"
IAQ_WARMUP_S = 1200           # 20 min nach Start: Heizer kalt -> "aufwaermen..."
IAQ_BASELINE_FILE = "iaq_baseline.txt"
IAQ_SAVE_INTERVAL_MS = 300000 # Baseline alle 5 min auf Flash sichern

# ── Takt ───────────────────────────────────────────────────
SENSOR_INTERVAL_MS = 3000   # Paket 2: 3 s statt 1 s -> weniger Heizerwaerme, ruhigere Feuchte
DISPLAY_INTERVAL_MS = 500
HISTORY_INTERVAL_MS = 60_000
HISTORY_SIZE = 181
LOOP_SLEEP_MS = 10

# ── Anzeige ────────────────────────────────────────────────
BRIGHTNESS_LEVELS = (300, 600, 1000)
MODE_NAMES = ("Klima", "Gas / IAQ", "Min / Max", "WLAN", "System")

# ── Bildschirmschoner ──────────────────────────────────────
# Wechselseite: Uhrzeit, Temperatur, Luftfeuchte, Luftqualitaet - ein Wert gross.
SCREENSAVER_IDLE_MS = 2 * 60 * 1000   # 2 Minuten ohne Tastendruck
SCREENSAVER_BRIGHTNESS = BRIGHTNESS_LEVELS[0]   # niedrigste Stufe (300 von 1000)
SCREENSAVER_PAGE_MS = 4000             # naechste Seite nach 4 s
SCREENSAVER_REDRAW_MS = 2000           # Wert auf der Seite auffrischen

# ── WLAN ───────────────────────────────────────────────────
WIFI_HOSTNAME = "PicoBME690Sensor"
WIFI_PM = 0xa11140  # Powersave aus, stabiler als Server
# Wiederverbindung (Paket 1, 2026-09-23): wifi.poll() prueft den Link
# hoechstens alle WIFI_CHECK_MS und startet nach WIFI_RETRY_MS ohne
# Verbindung einen neuen Connect-Versuch - nicht blockierend.
WIFI_CHECK_MS = 1000
WIFI_RETRY_MS = 15000
# Nach so vielen erfolglosen Versuchen Schnittstelle komplett zuruecksetzen.
WIFI_RESET_AFTER = 3
# Laendercode steht in secrets.py (WIFI_COUNTRY); fehlt er dort, gilt dieser.
WIFI_COUNTRY_DEFAULT = "DE"
# WLAN beim Start einschalten, damit das Geraet nach einem Stromausfall
# ohne Tastendruck wieder online kommt. False = WLAN startet aus, CTRL
# schaltet ein.
WIFI_AUTOSTART = True
# WLAN-Nachtabschaltung (wifi_schedule.py, identisch beim Enviro+). Die
# FRITZ!Box schaltet ihr WLAN 00:10-05:55 ab; der Pico trennt sich vorher
# und verbindet sich erst danach wieder. Ortszeit, Fenster ueber Mitternacht
# ist erlaubt. CTRL setzt den Zeitplan bis zum naechsten Schaltpunkt aus.
WIFI_OFF_FROM = (0, 0)
WIFI_OFF_UNTIL = (6, 0)
# Der Reihe nach probiert. Die FRITZ!Box beantwortet keine NTP-Anfragen
# (ETIMEDOUT, Zeitserver im Heimnetz nicht aktiv) - deshalb nur der Pool.
NTP_HOSTS = ("pool.ntp.org",)
NTP_RESYNC_MS = 6 * 3600 * 1000             # Zeitabgleich alle 6 h
NTP_RETRY_MS = 60 * 1000                    # nach Fehlschlag in 1 min erneut

# ── Dienste ein/aus ─────────────────────────────────────────
# Alle unabhaengig schaltbar. WLAN und NTP (Zeitplan, Uhrzeit im
# Bildschirmschoner) laufen auch, wenn Web und MQTT aus sind.
# False = kein Dashboard, kein /data; web.py wird dann gar nicht geladen.
WEB_ENABLED = False     # Web-Dashboard auf Port 80 (/ und /data)
LOG_ENABLED = True     # Stundenlog log.csv im Flash (hourlog.py)
# MQTT_ENABLED steht im MQTT-Block direkt darunter.

# ── Betriebslog (hourlog.py) ───────────────────────────────
LOG_FILE = "log.csv"         # eine Zeile pro Stunde, Spalten siehe hourlog.py
LOG_MAX_BYTES = 24000        # darueber: log.csv -> log.csv.old (alte .old faellt weg)

# ── MQTT / Home Assistant (mqtt.py) ────────────────────────
# Zugangsdaten (MQTT_USER, MQTT_PASSWORD) stehen in secrets.py.
# Nachts (WLAN aus) wird nicht gesendet; die Luecke bleibt bewusst offen,
# weil Home Assistant per MQTT keine rueckdatierten Werte annimmt.
MQTT_ENABLED = True               # Home-Assistant-Anbindung per MQTT
MQTT_HOST = "192.168.178.25"       # Home Assistant / Mosquitto
MQTT_PORT = 1883
MQTT_NODE_ID = "pico_bme690"       # je Geraet eindeutig: Client-ID, Topics, unique_id
MQTT_DEVICE_NAME = "pico_bme690"       # Geraetename in HA, Basis der Entitaets-IDs
MQTT_DEVICE_MODEL = "Pico 2 W + BME690"
MQTT_DISCOVERY_PREFIX = "homeassistant"
MQTT_PUBLISH_MS = 60_000           # Zustand alle 60 s (nicht jeden 3-s-Messtakt)
MQTT_KEEPALIVE_S = 120             # Broker trennt nach 1,5 x = 180 s Stille
MQTT_TIMEOUT_S = 2                 # Socket-Timeout fuer Verbinden und Senden
MQTT_RETRY_MS = 15_000             # Wartezeit nach Fehlschlag, verdoppelt sich ...
MQTT_RETRY_MAX_MS = 300_000        # ... bis zu dieser Grenze

# EOF 2026-11-19
