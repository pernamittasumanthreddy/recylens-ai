"""Local PostgreSQL/SQLite backup utility for RecycLens AI."""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "backend" / "recyclens_local.sqlite3"
BACKUP_DIR = ROOT / "storage" / "backups"


def main() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    if DB_PATH.exists():
        dst = BACKUP_DIR / f"recyclens_{stamp}.sqlite3"
        shutil.copy2(DB_PATH, dst)
        print(f"Backup created: {dst}")
    else:
        print("SQLite DB not found. For PostgreSQL, run: pg_dump -U recyclens recyclens_ai > backup.sql")


if __name__ == "__main__":
    main()
