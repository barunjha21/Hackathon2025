from sqlalchemy import create_engine, text
import pandas as pd

def get_db(db_path: str):
    uri = f"sqlite:///{db_path}"
    return create_engine(uri, future=True)

def run_sql(engine, sql: str) -> pd.DataFrame:
    with engine.connect() as conn:
        res = conn.execute(text(sql))
        rows = res.fetchall()
        cols = res.keys()
    return pd.DataFrame(rows, columns=cols)
