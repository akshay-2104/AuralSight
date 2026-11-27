print("🔥 controller.py started")

from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

process = None
silent_mode = False
announce_once = False

YOLO_SCRIPT = "/Users/akshaypatil/Desktop/custom-model/homeobj/yolo_detection.py"

@app.route("/control", methods=["GET"])
def control():
    global process, silent_mode, announce_once

    action = request.args.get("action")

    if action == "start":
        if process is None:
            print("🚀 Starting YOLO detection...")
            process = subprocess.Popen(["python3", YOLO_SCRIPT])
            return jsonify({"status": "started"})
        else:
            return jsonify({"status": "already running"})

    elif action == "stop":
        if process:
            print("🛑 Stopping YOLO detection...")
            process.terminate()
            process = None
            return jsonify({"status": "stopped"})
        else:
            return jsonify({"status": "not running"})

    elif action == "silent":
        silent_mode = True
        return jsonify({"status": "silent mode on"})

    elif action == "navigation":
        silent_mode = False
        return jsonify({"status": "navigation mode on"})

    elif action == "query":
        announce_once = True
        return jsonify({"status": "announce once"})

    elif action == "reset_announce":
        announce_once = False
        return jsonify({"status": "announce reset"})

    elif action == "status":
        return jsonify({
            "silent": silent_mode,
            "announce": announce_once
        })

    return jsonify({"error": "invalid action"})

if __name__ == "__main__":
    print("🚀 Flask server starting on port 5050...")
    app.run(host="0.0.0.0", port=5050)