from app_model.auth_service import AuthService


def generate_hash(password):
    return AuthService.hash_password(password)


def is_valid_hash(password, hashed):
    return AuthService.verify_password(password, hashed)


def add_user(conn, username, password_hash, role="user"):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()


def get_user(conn, username):
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = cur.fetchone()
    if row is None:
        return None
    return (row["id"], row["username"], row["password_hash"], row["role"])


def get_all_users(conn):
    cur = conn.cursor()
    cur.execute("SELECT id, username, password_hash, role FROM users")
    return [
        (r["id"], r["username"], r["password_hash"], r["role"])
        for r in cur.fetchall()
    ]


def update_role(conn, username, new_role):
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


def register_user(conn, username, password):
    return AuthService(conn).register(username, password)


def login_user(conn, username, password):
    return AuthService(conn).login(username, password)


def migrate_users_file(conn, path):
    if not path.exists():
        return 0
    added = 0
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or "," not in line:
                continue
            name, password_hash = line.split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added