#!/bin/bash

# Startskript für Cam Control
# Startet WebRTC-Server, Webserver und öffnet den Browser

# Verzeichnis des Skripts ermitteln
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Log-Datei für Debugging
LOG_FILE="$SCRIPT_DIR/cam_control.log"

echo "=== Cam Control Start $(date) ===" >> "$LOG_FILE"

# Funktion zum Aufräumen bei Exit
cleanup() {
    echo "Beende alle Prozesse..." >> "$LOG_FILE"
    # Alle Child-Prozesse beenden
    kill $(jobs -p) 2>/dev/null
    exit 0
}

# Trap für sauberes Beenden
trap cleanup EXIT INT TERM

# Überprüfen ob Python Virtual Environment existiert
if [ ! -d ".venv" ]; then
    echo "Fehler: Virtual Environment (.venv) nicht gefunden!" | tee -a "$LOG_FILE"
    echo "Bitte führe zuerst 'python3 -m venv .venv' und 'pip install -r requirements.txt' aus."
    exit 1
fi

# Virtual Environment aktivieren
source .venv/bin/activate

echo "Starte Webserver (Flask)..." | tee -a "$LOG_FILE"
# Flask-Webserver im Hintergrund starten
python3 app.py >> "$LOG_FILE" 2>&1 &
FLASK_PID=$!

echo "Starte WebRTC-Server..." | tee -a "$LOG_FILE" 
# WebRTC-Server im Hintergrund starten
python3 webrtc_server.py >> "$LOG_FILE" 2>&1 &
WEBRTC_PID=$!

echo "Warte 3 Sekunden auf Server-Start..." | tee -a "$LOG_FILE"
sleep 3

# Überprüfen ob Server laufen
if ! kill -0 $FLASK_PID 2>/dev/null; then
    echo "Fehler: Flask-Server konnte nicht gestartet werden!" | tee -a "$LOG_FILE"
    exit 1
fi

if ! kill -0 $WEBRTC_PID 2>/dev/null; then
    echo "Fehler: WebRTC-Server konnte nicht gestartet werden!" | tee -a "$LOG_FILE"
    exit 1
fi

echo "Server erfolgreich gestartet!" | tee -a "$LOG_FILE"
echo "Flask-Server PID: $FLASK_PID" >> "$LOG_FILE"
echo "WebRTC-Server PID: $WEBRTC_PID" >> "$LOG_FILE"

# Browser öffnen (verschiedene Browser versuchen)
echo "Öffne Browser..." | tee -a "$LOG_FILE"

# Flask-Hauptseite öffnen (enthält WebRTC-Integration)
WEBRTC_URL="http://localhost:5000"

if command -v google-chrome &> /dev/null; then
    google-chrome "$WEBRTC_URL" >> "$LOG_FILE" 2>&1 &
    echo "Browser geöffnet: Google Chrome" >> "$LOG_FILE"
elif command -v chromium-browser &> /dev/null; then
    chromium-browser "$WEBRTC_URL" >> "$LOG_FILE" 2>&1 &
    echo "Browser geöffnet: Chromium" >> "$LOG_FILE"
elif command -v firefox &> /dev/null; then
    firefox "$WEBRTC_URL" >> "$LOG_FILE" 2>&1 &
    echo "Browser geöffnet: Firefox" >> "$LOG_FILE"
else
    echo "Kein unterstützter Browser gefunden!" | tee -a "$LOG_FILE"
    echo "Bitte öffne manuell: $WEBRTC_URL"
fi

echo ""
echo "=== Cam Control läuft ==="
echo "WebRTC-Stream: $WEBRTC_URL"
echo "Flask-Webserver: http://localhost:5000"
echo ""
echo "Zum Beenden: Strg+C drücken"
echo "Log-Datei: $LOG_FILE"
echo ""

# Warten auf Benutzer-Input oder Signal
wait
