import os
from src.utils.db import get_db, run_sql
from src.utils.query_validator import is_safe_sql

def test_is_safe_sql():
    assert is_safe_sql("SELECT 1") is True
    assert is_safe_sql("DELETE FROM x") is False
    assert is_safe_sql("SELECT * FROM x; DROP TABLE y;") is False

def test_db_roundtrip(tmp_path):
    # minimal sqlite DB
    db = tmp_path / "t.db"
    engine = get_db(str(db))
    # create and query
    run_sql(engine, "SELECT 1 as a")
