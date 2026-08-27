import json
import os
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parents[1]
CONFIG_PATH = BASE_DIR / "central_db_config.json"
DEFAULT_DB_PATH = BASE_DIR / "egypt_trust.db"


def load_config():
    defaults = {
        "enabled": False,
        "host": "127.0.0.1",
        "port": 5432,
        "database": "egypt_trust",
        "username": "postgres",
        "password": "",
        "sslmode": "prefer",
        "pg_bin_dir": "",
    }
    try:
        if CONFIG_PATH.exists():
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            defaults.update({k: v for k, v in data.items() if k in defaults})
    except Exception:
        pass
    return defaults


def save_config(data):
    safe = {
        "enabled": bool(data.get("enabled", False)),
        "host": str(data.get("host", "127.0.0.1")).strip(),
        "port": int(data.get("port", 5432)),
        "database": str(data.get("database", "egypt_trust")).strip(),
        "username": str(data.get("username", "postgres")).strip(),
        "password": str(data.get("password", "")),
        "sslmode": str(data.get("sslmode", "prefer")).strip() or "prefer",
        "pg_bin_dir": str(data.get("pg_bin_dir", "")).strip(),
    }
    CONFIG_PATH.write_text(json.dumps(safe, ensure_ascii=False, indent=2), encoding="utf-8")
    return safe


def build_url(cfg):
    from urllib.parse import quote_plus
    return "postgresql+psycopg://{u}:{p}@{h}:{port}/{db}?sslmode={ssl}".format(
        u=quote_plus(cfg["username"]), p=quote_plus(cfg["password"]),
        h=cfg["host"], port=cfg["port"], db=quote_plus(cfg["database"]), ssl=quote_plus(cfg["sslmode"])
    )

CONFIG = load_config()

# Cloud deployment takes priority over the local JSON configuration.
# Railway/Render and other cloud platforms provide DATABASE_URL as an
# environment variable, so no cloud password is stored inside the project.
def _normalize_database_url(value: str) -> str:
    value = (value or "").strip()
    if value.startswith("postgres://"):
        return "postgresql+psycopg://" + value[len("postgres://"):]
    if value.startswith("postgresql://"):
        return "postgresql+psycopg://" + value[len("postgresql://"):]
    return value

ENV_DATABASE_URL = _normalize_database_url(os.getenv("DATABASE_URL", ""))
CENTRAL_ENABLED = bool(ENV_DATABASE_URL) or bool(CONFIG.get("enabled"))

if ENV_DATABASE_URL:
    DATABASE_URL = ENV_DATABASE_URL
elif CENTRAL_ENABLED:
    DATABASE_URL = build_url(CONFIG)
else:
    db_path = Path(os.getenv("ET_DB_PATH", str(DEFAULT_DB_PATH))).expanduser().resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    DATABASE_URL = f"sqlite:///{db_path.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 60} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=True,
)

if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _configure_sqlite(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA busy_timeout=60000")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA temp_store=MEMORY")
            cursor.execute("PRAGMA cache_size=-65536")
        finally:
            cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def is_central():
    return CENTRAL_ENABLED
