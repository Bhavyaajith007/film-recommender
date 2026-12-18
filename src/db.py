import sqlite3
import sqlite_vec
from pathlib import Path

DB_PATH = Path("data/films.db")

def get_conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn

def init_db():
    conn = get_conn()
    conn.executescript(Path("sql/schema.sql").read_text())
    conn.commit()
    return conn

if __name__ == "__main__":
    conn = init_db()
    print("sqlite-vec version:", conn.execute("select vec_version()").fetchone()[0])