import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    DB_NAME = os.getenv("DB_NAME", "crowd_monitor")
    VIDEO_SOURCE = os.getenv("VIDEO_SOURCE", "0")
    PERSON_THRESHOLD = int(os.getenv("PERSON_THRESHOLD", "20"))
    ALERT_REPEAT_SECONDS = int(os.getenv("ALERT_REPEAT_SECONDS", "120"))
    RECORD_INTERVAL_SECONDS = int(os.getenv("RECORD_INTERVAL_SECONDS", "5"))
    EMAIL_FROM = os.getenv("EMAIL_FROM", "")
    EMAIL_TO = os.getenv("EMAIL_TO", "")
    EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
    EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
    EMAIL_USERNAME = os.getenv("EMAIL_USERNAME", "")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
    SMS_ENABLED = os.getenv("SMS_ENABLED", "false").lower() == "true"
    TWILIO_SID = os.getenv("TWILIO_SID", "")
    TWILIO_TOKEN = os.getenv("TWILIO_TOKEN", "")
    TWILIO_FROM = os.getenv("TWILIO_FROM", "")
    TWILIO_TO = os.getenv("TWILIO_TO", "")

    # MySQL configuration
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DB = os.getenv("MYSQL_DB", "crowd_monitor")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
