# WebRTC mit Python (aiortc) und Browser – Komponenten & Ablauf

## Komponenten

1. **Python-Backend (aiortc, aiohttp):**
   - Stellt einen WebRTC-Signalisierungsserver bereit (z.B. REST-Endpoint `/offer`).
   - Erzeugt einen Video-Track (z.B. Dummy-Testbild oder Kamera via OpenCV).
   - Verwaltet die WebRTC PeerConnection und sendet Videoframes als RTP-Stream.

2. **Browser-Frontend (JavaScript, HTML):**
   - Erstellt eine RTCPeerConnection.
   - Fordert einen Video-Track (meist per `addTransceiver('video', {direction: 'recvonly'})`).
   - Sendet ein SDP-Offer an das Python-Backend (z.B. per fetch/POST).
   - Setzt die empfangene SDP-Answer als Remote Description.
   - Bindet den empfangenen MediaStream an ein `<video>`-Element.

3. **Signalisierung (HTTP, REST):**
   - Austausch von SDP-Offer/Answer und ICE-Kandidaten zwischen Browser und Python-Server.

---

## Ablauf (Schritt für Schritt)

1. **Browser-Initialisierung:**
   - Browser erstellt eine RTCPeerConnection.
   - Fügt einen Video-Transceiver im Modus `recvonly` hinzu (will nur empfangen).
   - Erstellt ein SDP-Offer (`createOffer()`), setzt es als Local Description.

2. **Signalisierung:**
   - Browser sendet das SDP-Offer (meist per HTTP POST) an das Python-Backend (`/offer`).

3. **Backend-Verarbeitung:**
   - Python-Server empfängt das Offer, erstellt eine RTCPeerConnection.
   - Fügt einen Video-Track hinzu (z.B. DummyVideoStreamTrack oder Kamera).
   - Setzt das empfangene Offer als Remote Description.
   - Erstellt eine SDP-Answer (`createAnswer()`), setzt sie als Local Description.
   - Sendet die SDP-Answer als HTTP-Response zurück an den Browser.

4. **Verbindungsaufbau:**
   - Browser setzt die empfangene SDP-Answer als Remote Description.
   - ICE-Kandidaten werden automatisch ausgetauscht (meist im SDP enthalten oder separat per Trickle ICE).

5. **Medienübertragung:**
   - Der Python-Server erzeugt Videoframes (z.B. Dummy-Testbild) in der Methode `recv()` des VideoStreamTrack.
   - aiortc kodiert und sendet die Frames als RTP über die PeerConnection.
   - Der Browser empfängt den Stream, der Track wird im `ontrack`-Event ausgeliefert.
   - Das Video-Element zeigt den Stream an (`video.srcObject = event.streams[0]`).

---

## Visualisierung

```
[Browser] --(SDP Offer)--> [Python-Backend]
[Browser] <--(SDP Answer)-- [Python-Backend]
[Browser] <--(RTP Video)-- [Python-Backend]
```

- **SDP**: Session Description Protocol, beschreibt die Medien- und Verbindungsparameter.
- **ICE**: Interactive Connectivity Establishment, sorgt für NAT/Firewall-Durchdringung.
- **RTP**: Real-time Transport Protocol, transportiert die Videodaten.

---

## Hinweise
- Die Methode `recv()` im Python-Track wird nur aufgerufen, wenn der Browser den Track wirklich „abspielt“ (Codec, SDP, ICE müssen passen).
- Fehleranalyse: Immer Backend-Logs, Browser-Konsole und SDP-Inhalte prüfen.
