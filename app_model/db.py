import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "DATA" / "app.db"


class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = Path(db_path)

    def connect(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn


def connect_database(path=DB_PATH):
    return DatabaseManager(path).connect()