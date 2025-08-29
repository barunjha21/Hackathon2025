from src.utils.query_validator import is_safe_sql

def test_validator_blocks_dml():
    bad = ["DELETE FROM t", "DROP TABLE t", "ALTER TABLE t ADD col x"]
    for b in bad:
        assert is_safe_sql(b) is False
