import logging
import threading
from copy import deepcopy
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import pymysql
from pymysql import Error as MySQLError
from config import Config

logger = logging.getLogger(__name__)

class MemoryCursor:
    def __init__(self, docs):
        self.docs = list(docs)

    def sort(self, key, direction):
        reverse = direction == -1
        self.docs.sort(key=lambda d: d.get(key), reverse=reverse)
        return self

    def limit(self, count):
        self.docs = self.docs[:count]
        return self

    def __iter__(self):
        return iter(self.docs)

class MemoryCollection:
    def __init__(self):
        self._docs = []

    def insert_one(self, doc):
        self._docs.append(deepcopy(doc))
        return doc

    def find(self, filter=None, projection=None):
        docs = [deepcopy(doc) for doc in self._docs]
        if filter and filter != {}:
            docs = [doc for doc in docs if self._matches_filter(doc, filter)]
        if projection:
            docs = [self._apply_projection(doc, projection) for doc in docs]
        return MemoryCursor(docs)

    def _matches_filter(self, doc, filter_dict):
        for key, value in filter_dict.items():
            if doc.get(key) != value:
                return False
        return True

    def _apply_projection(self, doc, projection):
        if projection.get("_id") == 0:
            doc.pop("_id", None)
        return doc

class MySQLCollection:
    def __init__(self, connection, table_name, lock):
        self.connection = connection
        self.table_name = table_name
        self.lock = lock

    def insert_one(self, doc):
        columns = ', '.join(doc.keys())
        placeholders = ', '.join(['%s'] * len(doc))
        sql = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
        values = tuple(doc.values())
        with self.lock:
            self.connection.ping(reconnect=True)
            with self.connection.cursor() as cursor:
                cursor.execute(sql, values)
            self.connection.commit()
        return doc

    def find(self, filter=None, projection=None):
        sql = f"SELECT * FROM {self.table_name}"
        if filter:
            conditions = ' AND '.join([f"{k} = %s" for k in filter.keys()])
            sql += f" WHERE {conditions}"
            values = tuple(filter.values())
        else:
            values = ()
        with self.lock:
            self.connection.ping(reconnect=True)
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, values)
                docs = cursor.fetchall()
        return MemoryCursor(docs)

class Database:
    def __init__(self, mongo_uri, db_name):
        self.mode = "memory"
        self.records = MemoryCollection()
        self.alerts = MemoryCollection()

        # Try MySQL first
        try:
            temp_conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                port=Config.MYSQL_PORT
            )
            with temp_conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DB}")
            temp_conn.commit()
            temp_conn.close()

            self.mysql_conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                port=Config.MYSQL_PORT
            )
            self._mysql_lock = threading.Lock()
            self._create_mysql_tables()
            self.records = MySQLCollection(self.mysql_conn, "records", self._mysql_lock)
            self.alerts = MySQLCollection(self.mysql_conn, "alerts", self._mysql_lock)
            self.mode = "mysql"
            logger.info("Connected to MySQL database.")
        except MySQLError as exc:
            logger.warning("MySQL unavailable (%s); trying MongoDB.", exc)
            # Try MongoDB
            try:
                self.client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
                self.client.admin.command("ping")
                db = self.client[db_name]
                self.records = db.records
                self.alerts = db.alerts
                self.mode = "mongo"
                logger.info("Connected to MongoDB.")
            except PyMongoError as exc:
                logger.warning("MongoDB unavailable (%s); using in-memory storage.", exc)
        except Exception as exc:
            logger.warning("Database initialization failed (%s); using in-memory storage.", exc)

    def _create_mysql_tables(self):
        with self.mysql_conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    timestamp DATETIME,
                    person_count INT,
                    crowd_density FLOAT,
                    alert_active BOOLEAN
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    timestamp DATETIME,
                    type VARCHAR(255),
                    message TEXT,
                    level VARCHAR(50)
                )
            """)
        self.mysql_conn.commit()

