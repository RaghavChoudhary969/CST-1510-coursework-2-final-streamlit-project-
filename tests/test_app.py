from pathlib import Path
import pytest
from app_model.auth_service import AuthService
from app_model.db import DatabaseManager
from app_model.records import EarthquakeRecord, RecordRepository
from app_model.schema import create_user_table


@pytest.fixture
def db_conn(tmp_path):
    db_file = tmp_path / "test.db"
    conn = DatabaseManager(db_file).connect()
    create_user_table(conn)
    raw_csv = Path(__file__).resolve().parent.parent / "DATA" / "raw.csv"
    RecordRepository(conn).load_csv(raw_csv)
    yield conn
    conn.close()


def test_password_hashing_and_verification():
    h1 = AuthService.hash_password("SecretPass123")
    h2 = AuthService.hash_password("SecretPass123")
    assert h1 != h2
    assert AuthService.verify_password("SecretPass123", h1)
    assert not AuthService.verify_password("WrongPass", h1)


def test_register_and_login_success(db_conn):
    auth = AuthService(db_conn)
    ok, _ = auth.register("raghav", "Password123")
    assert ok
    logged_in, _ = auth.login("raghav", "Password123")
    assert logged_in


def test_register_duplicate_and_short_password(db_conn):
    auth = AuthService(db_conn)
    assert auth.register("demo", "Password123")[0]
    assert not auth.register("demo", "Password123")[0]
    assert not auth.register("short_pw", "123")[0]


def test_login_wrong_password_fails(db_conn):
    auth = AuthService(db_conn)
    auth.register("demo", "Password123")
    ok, _ = auth.login("demo", "BadPassword")
    assert not ok


def test_csv_loaded_into_records(db_conn):
    repo = RecordRepository(db_conn)
    assert repo.count() == 500
    assert "mag" in repo.get_columns()


def test_search_records(db_conn):
    repo = RecordRepository(db_conn)
    results = repo.search("place", "Hawaii")
    assert len(results) > 0


def test_crud_record_lifecycle(db_conn):
    repo = RecordRepository(db_conn)
    before = repo.count()
    rec = EarthquakeRecord("2026-12-25 00:00:00", "Test Ridge", 4.5, "mb", 12.0, 300, 0)
    repo.add(rec)
    assert repo.count() == before + 1

    df = repo.get_all()
    last_id = int(df.iloc[-1]["row_id"])
    assert repo.update(last_id, "mag", 4.8) == 1
    assert float(repo.get_all().iloc[-1]["mag"]) == 4.8
    assert repo.delete(last_id) == 1
    assert repo.count() == before


def test_invalid_column_rejected(db_conn):
    repo = RecordRepository(db_conn)
    with pytest.raises(ValueError):
        repo.search("drop_table; --", "x")
    with pytest.raises(ValueError):
        repo.update(1, "invalid_col", 1)


def test_update_nonexistent_row_returns_zero(db_conn):
    repo = RecordRepository(db_conn)
    assert repo.update(999999, "mag", 1.0) == 0