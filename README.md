
# cam-control: WebRTC-Video-Streaming mit Python und Browser

## Funktion

Dieses Projekt streamt einen Live-Video-Feed (z.B. von einer Kamera wie `/dev/video6`) per WebRTC von einem Python-Backend (aiortc, aiohttp) an ein Browser-Frontend.  
Das Frontend zeigt das Video direkt an und bietet eine separate, gezoomte Vorschau (z.B. für Fokus/Schärfe).

**Features:**
- WebRTC-Streaming von Kamera oder Dummy-Quelle
- Steuerung und Befehlsausführung über das Web-Frontend
- Live-Video und 200%-Zoom-Vorschau im Browser

---

## Installation

### Voraussetzungen

- Python 3.8+
- Linux (für Kamera-Zugriff via `/dev/video*`)
- Node.js (nur für Entwicklung, nicht zwingend für Betrieb)
- Empfohlene Pakete: `aiortc`, `aiohttp`, `opencv-python`, `numpy`, `av`

### Setup

1. **Repository klonen**
   ```bash
   git clone <REPO-URL>
   cd cam-control
   ```

2. **Python-Umgebung anlegen**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Abhängigkeiten installieren**
   ```bash
   pip install aiortc aiohttp opencv-python numpy av
   ```

4. **(Optional) Frontend-Abhängigkeiten installieren**
   Falls du das Frontend weiterentwickeln willst:
   ```bash
   cd static
   npm install
   cd ..
   ```

---

## Start

1. **Kamera anschließen**  
   Stelle sicher, dass deine Kamera als `/dev/video6` (oder passe den Pfad in `webrtc_server.py` an) verfügbar ist.

2. **Backend starten**
   ```bash
   source .venv/bin/activate
   python webrtc_server.py
   ```
   Der Server läuft standardmäßig auf Port 8080.

3. **Frontend öffnen**  
   Öffne im Browser:  
   ```
   http://localhost:8080/
   ```

---

## Hinweise

- Die Kamera kann immer nur von einem Client gleichzeitig gestreamt werden.
- Für parallele Tests kann eine Videodatei oder der DummyVideoStreamTrack als Quelle genutzt werden.
- Die wichtigsten Einstellungen (Kameraquelle, Port) findest du in `webrtc_server.py`.
- Für Debugging: Backend-Logs und Browser-Konsole prüfen.

---

## Beispiel-Befehle

- Kamera-Stream starten:  
  ```bash
  python webrtc_server.py
  ```
- Testskript ausführen (optional):  
  ```bash
  python test_webrtc_server.py
  ```

---

Passe die README bei Bedarf an deine Infrastruktur und Kameraquelle an!
