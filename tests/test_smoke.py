from app import db


def test_db_initialization_creates_sqlite_file():
    db.init_db()
    assert db.get_db_path().exists()
