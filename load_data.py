from pathlib import Path
from app_model.db import connect_database
from app_model.records import RecordRepository
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

DATA_FOLDER = Path(__file__).resolve().parent / "DATA"

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)
    csv_file = DATA_FOLDER / "raw.csv"
    repo = RecordRepository(conn)
    if csv_file.exists():
        loaded = repo.load_csv(csv_file)
        print(f"Loaded {loaded} rows ({repo.count()} in DB) from {csv_file.name}.")
    else:
        print("DATA/raw.csv not found.")
    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Migrated {moved} user(s).")
    conn.close()