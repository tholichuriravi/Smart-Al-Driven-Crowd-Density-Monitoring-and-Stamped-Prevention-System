# Smart AI-Driven Crowd Density Monitoring and Stampede Prevention System

A Python-based crowd monitoring solution using YOLO and OpenCV with a Flask backend and a web dashboard.

## Features

- Real-time human detection using YOLO
- Crowd density estimation from CCTV or webcam feeds
- Flask API for live status, history, and alerts
- MongoDB storage for analytics and alert history
- Responsive HTML/CSS/JavaScript dashboard
- Email alert support with configurable SMTP

## Setup

1. Create a Python virtual environment:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure environment variables in a `.env` file:

```env
MONGO_URI=mongodb://localhost:27017/
DB_NAME=crowd_monitor
VIDEO_SOURCE=0
PERSON_THRESHOLD=20
ALERT_REPEAT_SECONDS=120
RECORD_INTERVAL_SECONDS=5
EMAIL_FROM=you@example.com
EMAIL_TO=admin@example.com
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=you@example.com
EMAIL_PASSWORD=yourpassword
SMS_ENABLED=false
```

4. Run the Flask app:

```powershell
python app.py
```

5. Open the dashboard at `http://127.0.0.1:5000`

## Notes

- `VIDEO_SOURCE` can be `0` for the default webcam, a file path, or an RTSP stream URL.
- The project uses `ultralytics` to load a YOLOv8 model automatically.
- MongoDB must be running locally or reachable via `MONGO_URI`.
- Email alerts require valid SMTP credentials.

## Folder Structure

- `app.py` - Flask backend and API
- `crowd_monitor.py` - YOLO/OpenCV detection and alert logic
- `alert.py` - alert management and notification helpers
- `config.py` - environment configuration
- `templates/index.html` - dashboard UI
- `static/css/style.css` - dashboard styling
- `static/js/app.js` - dashboard polling and rendering

## Extending the Project

Possible future enhancements:

- Add SMS integration via Twilio
- Add role-based authentication for the dashboard
- Support multiple camera streams
- Add heatmap visualization for dense regions
