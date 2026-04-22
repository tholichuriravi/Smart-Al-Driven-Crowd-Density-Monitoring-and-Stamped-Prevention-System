import logging
from datetime import datetime
from config import Config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

class AlertManager:
    def __init__(self, db):
        self.db = db

    def send_email(self, subject: str, body: str) -> bool:
        logging.info("Email alerts are disabled. Alert would have been: %s", subject)
        return False

    def send_sms(self, body: str) -> bool:
        logging.info("SMS alerts are disabled. Alert would have been: %s", body)
        return False

    def record_alert(self, alert_type: str, message: str, level: str = "warning"):
        alert_data = {
            "type": alert_type,
            "message": message,
            "level": level,
            "timestamp": datetime.utcnow(),
        }
        self.db.alerts.insert_one(alert_data)
        logging.info("Recorded alert: %s", message)
        return alert_data

    def trigger_alerts(self, count: int, threshold: int):
        body = (
            f"Safety threshold exceeded\n"
            f"Detected persons: {count}\n"
            f"Threshold: {threshold}\n"
            f"Action: Immediate crowd control is required."
        )
        self.record_alert("crowd_threshold_exceeded", body, "critical")
        logging.warning("Alarm triggered: %s", body)
