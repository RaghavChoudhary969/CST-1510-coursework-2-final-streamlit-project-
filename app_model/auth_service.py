import sqlite3
import bcrypt


class AuthService:
    def __init__(self, conn):
        self.conn = conn

    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verify_password(password, password_hash):
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    def register(self, username, password, role="user"):
        clean_name = username.strip()
        if not clean_name:
            return False, "Username cannot be empty."
        if len(password) < 8:
            return False, "Password must be at least 8 characters."
        try:
            cur = self.conn.cursor()
            cur.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (clean_name, self.hash_password(password), role),
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            return False, "That username is already taken."
        return True, "Registered. You can log in now."

    def login(self, username, password):
        clean_name = username.strip()
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (clean_name,),
        )
        row = cur.fetchone()
        if row is not None and self.verify_password(password, row["password_hash"]):
            return True, "Welcome back!"
        return False, "Wrong username or password."