"""Migrate an Egypt Trust SQLite database to PostgreSQL.
Usage:
  python MIGRATE_SQLITE_TO_POSTGRES.py path/to/egypt_trust.db
The PostgreSQL connection is read from backend/central_db_config.json (the same Settings used by the app).
"""
from pathlib import Path
import sys, sqlite3, json
from sqlalchemy import create_engine, text
from app.models import Base
from app.database import load_config, build_url

if len(sys.argv) != 2:
    raise SystemExit("Usage: python MIGRATE_SQLITE_TO_POSTGRES.py <sqlite.db>")
src_path=Path(sys.argv[1]).resolve()
if not src_path.exists(): raise SystemExit(f"SQLite file not found: {src_path}")
cfg=load_config()
if not cfg.get('enabled'): raise SystemExit("فعّل PostgreSQL واحفظ إعداداته من Settings أولاً.")
engine=create_engine(build_url(cfg), pool_pre_ping=True)
src=sqlite3.connect(str(src_path)); src.row_factory=sqlite3.Row
try:
    Base.metadata.create_all(engine)
    source_tables={r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    with engine.begin() as conn:
        conn.exec_driver_sql("SET session_replication_role = replica")
        try:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())
            for table in Base.metadata.sorted_tables:
                if table.name not in source_tables: continue
                cols=[c for c in table.columns if c.name in {r[1] for r in src.execute(f'PRAGMA table_info("{table.name}")')}]
                if not cols: continue
                names=','.join('"'+c.name+'"' for c in cols)
                rows=src.execute(f'SELECT {names} FROM "{table.name}"').fetchall()
                if rows: conn.execute(table.insert(), [dict(zip([c.name for c in cols], tuple(r))) for r in rows])
            conn.exec_driver_sql("SET session_replication_role = DEFAULT")
            for table in Base.metadata.sorted_tables:
                if 'id' in table.c:
                    conn.execute(text("SELECT setval(pg_get_serial_sequence(:table_name, 'id'), COALESCE((SELECT MAX(id) FROM "+table.name+"), 1), true)"), {"table_name":table.name})
        except Exception:
            conn.exec_driver_sql("SET session_replication_role = DEFAULT"); raise
finally:
    src.close()
print("Migration completed successfully.")
