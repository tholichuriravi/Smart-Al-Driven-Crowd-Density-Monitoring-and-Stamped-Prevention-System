import logging
import threading
import time
from datetime import datetime
import cv2
from ultralytics import YOLO
import numpy as np
from config import Config
from alert import AlertManager

class CrowdMonitor:
    def __init__(self, database):
        self.database = database
        self.alert_manager = AlertManager(database)
        self.model = YOLO("yolov8n.pt")
        self.video_source = int(Config.VIDEO_SOURCE) if Config.VIDEO_SOURCE.isdigit() else Config.VIDEO_SOURCE
        self.threshold = Config.PERSON_THRESHOLD
        self.alert_interval = Config.ALERT_REPEAT_SECONDS
        self.record_interval = Config.RECORD_INTERVAL_SECONDS
        self.latest_status = {
            "person_count": 0,
            "crowd_density": 0.0,
            "threshold": self.threshold,
            "status": "initializing",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "alert_active": False,
        }
        self.last_alert_time = 0
        self.last_record_time = 0
        self.running = False
        self.lock = threading.Lock()
        self.latest_frame = None

    def start(self):
        thread = threading.Thread(target=self.run, daemon=True)
        thread.start()

    def get_status(self):
        with self.lock:
            return dict(self.latest_status)

    def get_latest_frame(self):
        with self.lock:
            return self.latest_frame if self.latest_frame is not None else None

    def compute_density(self, count: int, frame_shape) -> float:
        height, width = frame_shape[:2]
        area = max(height * width, 1)
        return round((count / area) * 10000, 2)

    def publish_status(self, count: int, density: float, threshold: int, alert_active: bool):
        with self.lock:
            self.latest_status.update({
                "person_count": count,
                "crowd_density": density,
                "threshold": threshold,
                "status": "alert" if alert_active else "running",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "alert_active": alert_active,
            })

    def save_record(self, count: int, density: float, alert_active: bool):
        record = {
            "timestamp": datetime.utcnow(),
            "person_count": count,
            "crowd_density": density,
            "alert_active": alert_active,
        }
        self.database.records.insert_one(record)

    def run(self):
        self.running = True
        cap = None
        try:
            cap = cv2.VideoCapture(self.video_source)
            if not cap.isOpened():
                self.latest_status["status"] = "camera_error"
                logging.error("Unable to open video source: %s", self.video_source)
                return

            self.latest_status["status"] = "running"
            logging.info("CrowdMonitor started on source: %s", self.video_source)

            while self.running:
                start_time = time.time()
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.5)
                    continue

                height, width = frame.shape[:2]
                area = max(height * width, 1)
                
                # Dynamically determine the maximum capacity based on frame area (1 person per 15,000 pixels)
                self.threshold = max(1, int(area / 15000))

                results = self.model(frame, imgsz=640, conf=0.35, classes=[0])
                person_count = 0
                for result in results:
                    if result.boxes is not None:
                        person_count += len(result.boxes)

                annotated_frame = results[0].plot()

                density = self.compute_density(person_count, frame.shape)
                alert_active = person_count >= self.threshold

                with self.lock:
                    self.latest_frame = annotated_frame

                if alert_active and time.time() - self.last_alert_time >= self.alert_interval:
                    self.alert_manager.trigger_alerts(person_count, self.threshold)
                    self.last_alert_time = time.time()

                now = time.time()
                if now - self.last_record_time >= self.record_interval:
                    self.save_record(person_count, density, alert_active)
                    self.last_record_time = now

                self.publish_status(person_count, density, self.threshold, alert_active)

                elapsed = time.time() - start_time
                if elapsed < 0.05:
                    time.sleep(0.05 - elapsed)
        except Exception as exc:
            logging.exception("CrowdMonitor encountered an error")
            with self.lock:
                self.latest_status.update({
                    "status": "error",
                    "alert_active": False,
                    "person_count": 0,
                    "crowd_density": 0.0,
                })
        finally:
            if cap is not None and cap.isOpened():
                cap.release()
