from dataclasses import dataclass
import pandas as pd

TABLE = "records"


@dataclass
class EarthquakeRecord:
    time: str
    place: str
    mag: float
    mag_type: str
    depth_km: float
    significance: int
    tsunami: int


class RecordRepository:
    def __init__(self, conn, table=TABLE):
        self.conn = conn
        self.table = table

    def load_csv(self, csv_path):
        df = pd.read_csv(csv_path)
        df.to_sql(self.table, self.conn, if_exists="replace", index=False)
        return len(df)

    def get_columns(self):
        cur = self.conn.cursor()
        cur.execute(f"SELECT * FROM {self.table} LIMIT 0")
        return [col[0] for col in cur.description]

    def get_all(self):
        return pd.read_sql(f"SELECT rowid AS row_id, * FROM {self.table}", self.conn)

    def count(self):
        cur = self.conn.cursor()
        cur.execute(f"SELECT COUNT(*) FROM {self.table}")
        return cur.fetchone()[0]

    def _validate_column(self, column):
        if column not in self.get_columns():
            raise ValueError(f"Unknown column: {column}")

    def search(self, column, text):
        self._validate_column(column)
        sql = f"SELECT rowid AS row_id, * FROM {self.table} WHERE {column} LIKE ?"
        return pd.read_sql(sql, self.conn, params=(f"%{text}%",))

    def add(self, record):
        values = record.__dict__ if isinstance(record, EarthquakeRecord) else dict(record)
        for col in values:
            self._validate_column(col)
        cols = ", ".join(values.keys())
        marks = ", ".join("?" for _ in values)
        cur = self.conn.cursor()
        cur.execute(
            f"INSERT INTO {self.table} ({cols}) VALUES ({marks})",
            tuple(values.values()),
        )
        self.conn.commit()

    def update(self, row_id, column, value):
        self._validate_column(column)
        cur = self.conn.cursor()
        cur.execute(
            f"UPDATE {self.table} SET {column} = ? WHERE rowid = ?",
            (value, row_id),
        )
        self.conn.commit()
        return cur.rowcount

    def delete(self, row_id):
        cur = self.conn.cursor()
        cur.execute(f"DELETE FROM {self.table} WHERE rowid = ?", (row_id,))
        self.conn.commit()
        return cur.rowcount