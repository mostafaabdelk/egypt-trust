from __future__ import annotations
import os, sqlite3, shutil, sys, time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = Path(os.getenv('ET_DB_PATH', str(ROOT / 'egypt_trust.db'))).expanduser().resolve()
BACKUPS = Path(os.getenv('ET_BACKUP_DIR', str(ROOT / 'backups'))).expanduser().resolve()
RETENTION = max(3, int(os.getenv('ET_BACKUP_RETENTION', '30')))
BACKUPS.mkdir(parents=True, exist_ok=True)

def backup(label='manual'):
    if not DB.exists():
        raise SystemExit(f'Database not found: {DB}')
    stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
    safe=''.join(c for c in label if c.isalnum() or c in '-_')[:20] or 'manual'
    out=BACKUPS/f'egypt_trust_{safe}_{stamp}.db'
    src=sqlite3.connect(str(DB), timeout=60)
    dst=sqlite3.connect(str(out), timeout=60)
    try:
        src.execute('PRAGMA busy_timeout=60000')
        src.backup(dst)
        dst.commit()
    finally:
        dst.close(); src.close()
    prune()
    print(f'Backup created: {out}')
    return out

def prune():
    files=sorted(BACKUPS.glob('egypt_trust_*.db'), key=lambda p:p.stat().st_mtime, reverse=True)
    for p in files[RETENTION:]:
        try: p.unlink()
        except OSError: pass

def validate(path):
    con=sqlite3.connect(str(path))
    try:
        integrity=con.execute('PRAGMA integrity_check').fetchone()[0]
        tables={r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    finally: con.close()
    required={'branches','users','employees','attendance','daily_sales','tokens'}
    if integrity!='ok' or not required.issubset(tables):
        raise SystemExit('Invalid Egypt Trust SQLite backup.')
    return True

def restore_latest():
    files=sorted(BACKUPS.glob('egypt_trust_*.db'), key=lambda p:p.stat().st_mtime, reverse=True)
    if not files: raise SystemExit('No backups found.')
    latest=files[0]
    validate(latest)
    # Save the current database before replacing it.
    backup('pre_restore_cli')
    # Restore through SQLite's backup API instead of replacing the live file.
    # This avoids Windows WinError 5 when the backend/SQLAlchemy still has the
    # database file open.
    src=sqlite3.connect(str(latest), timeout=120)
    dst=sqlite3.connect(str(DB), timeout=120)
    try:
        src.execute('PRAGMA busy_timeout=120000')
        dst.execute('PRAGMA busy_timeout=120000')
        src.backup(dst, pages=1000, sleep=0.25)
        dst.commit()
        try:
            dst.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        except sqlite3.DatabaseError:
            pass
    finally:
        dst.close(); src.close()
    validate(DB)
    print(f'Restored: {latest}')
    print('Restore completed without replacing the live database file.')

if __name__=='__main__':
    cmd=sys.argv[1].lower() if len(sys.argv)>1 else 'backup'
    if cmd=='backup': backup('manual')
    elif cmd in ('restore','restore-latest'): restore_latest()
    else: raise SystemExit('Usage: python database_backup.py [backup|restore-latest]')
