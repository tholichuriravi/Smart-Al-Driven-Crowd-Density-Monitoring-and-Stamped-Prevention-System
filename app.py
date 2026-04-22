import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, Response
from config import Config
from crowd_monitor import CrowdMonitor
from storage import Database
import cv2

app = Flask(__name__, static_folder="static", template_folder="templates")
db = Database(Config.MONGO_URI, Config.DB_NAME)

monitor = CrowdMonitor(db)
monitor.start()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/status")
def status():
    return jsonify(monitor.get_status())

@app.route("/api/history")
def history():
    records = list(db.records.find({}, {"_id": 0}).sort("timestamp", -1).limit(20))
    records = [
        {
            "timestamp": rec["timestamp"].isoformat() + "Z",
            "person_count": rec["person_count"],
            "crowd_density": rec["crowd_density"],
            "alert_active": rec["alert_active"],
        }
        for rec in records
    ]
    return jsonify(records)

@app.route("/api/alerts")
def alerts():
    alert_records = list(db.alerts.find({}, {"_id": 0}).sort("timestamp", -1).limit(20))
    alerts = [
        {
            "timestamp": rec["timestamp"].isoformat() + "Z",
            "type": rec["type"],
            "message": rec["message"],
            "level": rec.get("level", "warning"),
        }
        for rec in alert_records
    ]
    return jsonify(alerts)

def generate_frames():
    import time
    while True:
        frame = monitor.get_latest_frame()
        if frame is None:
            time.sleep(0.1)
            continue
        
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.05)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
