
from flask import Flask, render_template, request, jsonify, Response

import subprocess
import cv2
import json
import os

app = Flask(__name__)

# MJPEG-Stream von /dev/video6
def gen_video():
    cap = cv2.VideoCapture('/dev/video6')
    if not cap.isOpened():
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n')
        return
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            ret, jpeg = cv2.imencode('.jpg', frame)
            if not ret:
                continue
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
    finally:
        cap.release()

@app.route('/video_feed')
def video_feed():
    return Response(gen_video(), mimetype='multipart/x-mixed-replace; boundary=frame')



COMMANDS_FILE = 'commands.json'

def load_commands():
    if os.path.exists(COMMANDS_FILE):
        with open(COMMANDS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_commands(cmds):
    with open(COMMANDS_FILE, 'w') as f:
        json.dump(cmds, f, indent=2)

COMMANDS = load_commands()


@app.route('/')
def index():
    return render_template('index.html')



# Befehl ausführen
@app.route('/run', methods=['POST'])
def run_command():
    data = request.json
    cmd = data.get('command')
    try:
        result = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True)
        return jsonify({'output': result, 'success': True})
    except subprocess.CalledProcessError as e:
        return jsonify({'output': e.output, 'success': False})


# Alle Befehle als Liste liefern
@app.route('/commands', methods=['GET'])
def get_commands():
    global COMMANDS
    COMMANDS = load_commands()
    return jsonify(COMMANDS)


# Neuen Befehl hinzufügen
@app.route('/commands', methods=['POST'])
def add_command():
    data = request.json
    name = data.get('name', 'Befehl')
    cmd = data.get('command')
    if cmd:
        COMMANDS = load_commands()
        COMMANDS.append({'name': name, 'command': cmd})
        save_commands(COMMANDS)
    return jsonify(COMMANDS)


# Befehl löschen
@app.route('/commands/<int:idx>', methods=['DELETE'])
def delete_command(idx):
    COMMANDS = load_commands()
    if 0 <= idx < len(COMMANDS):
        COMMANDS.pop(idx)
        save_commands(COMMANDS)
    return jsonify(COMMANDS)

# Befehl bearbeiten (Name oder Command)
@app.route('/commands/<int:idx>', methods=['PUT'])
def update_command(idx):
    data = request.json
    COMMANDS = load_commands()
    if 0 <= idx < len(COMMANDS):
        if 'name' in data:
            COMMANDS[idx]['name'] = data['name']
        if 'command' in data:
            COMMANDS[idx]['command'] = data['command']
        save_commands(COMMANDS)
    return jsonify(COMMANDS)

# Reihenfolge ändern
@app.route('/commands/move', methods=['POST'])
def move_command():
    data = request.json
    from_idx = data.get('from')
    to_idx = data.get('to')
    COMMANDS = load_commands()
    if (
        isinstance(from_idx, int) and isinstance(to_idx, int)
        and 0 <= from_idx < len(COMMANDS) and 0 <= to_idx < len(COMMANDS)
    ):
        cmd = COMMANDS.pop(from_idx)
        COMMANDS.insert(to_idx, cmd)
        save_commands(COMMANDS)
    return jsonify(COMMANDS)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
