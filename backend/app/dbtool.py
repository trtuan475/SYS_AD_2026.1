"""Công cụ DB cho máy dev và CI.

    python -m app.dbtool seed    # chạy db/seeds/*.sql (an toàn khi chạy lại)
    python -m app.dbtool reset   # XOÁ mọi bảng, chạy lại db/migrations/*.sql rồi seed

Trong Docker: `docker compose exec backend python -m app.dbtool reset`.
File chạy theo thứ tự tên. Seed phải chạy lại được nhiều lần (dùng INSERT ... ON DUPLICATE KEY UPDATE
hoặc INSERT IGNORE), vì backend tự chạy seed mỗi lần khởi động trong Docker.
"""

import sys
from pathlib import Path

import pymysql
from pymysql.constants import CLIENT

from app.config import settings
from app.db import connect

DB_DIR = Path(__file__).resolve().parent.parent / "db"
MIGRATIONS_DIR = DB_DIR / "migrations"
SEEDS_DIR = DB_DIR / "seeds"


def _connect_multi() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
        charset="utf8mb4",
        autocommit=True,
        client_flag=CLIENT.MULTI_STATEMENTS,
        init_command="SET time_zone = '+00:00'",
    )


def run_sql_files(directory: Path) -> list[str]:
    """Chạy lần lượt các file .sql trong thư mục, theo thứ tự tên. Trả về danh sách file đã chạy."""
    files = sorted(directory.glob("*.sql"))
    conn = _connect_multi()
    try:
        for path in files:
            sql = path.read_text(encoding="utf-8")
            with conn.cursor() as cur:
                try:
                    cur.execute(sql)
                    while cur.nextset():
                        pass
                except pymysql.MySQLError as exc:
                    raise RuntimeError(f"{path.name}: {exc}") from exc
    finally:
        conn.close()
    return [p.name for p in files]


def drop_all_tables() -> None:
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT table_name AS t FROM information_schema.tables WHERE table_schema = DATABASE()")
            tables = [row["t"] for row in cur.fetchall()]
            cur.execute("SET FOREIGN_KEY_CHECKS = 0")
            for table in tables:
                cur.execute(f"DROP TABLE IF EXISTS `{table}`")
            cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    finally:
        conn.close()


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "reset":
        drop_all_tables()
        print("migrations:", ", ".join(run_sql_files(MIGRATIONS_DIR)) or "(none)")
    elif command != "seed":
        print(__doc__)
        return 2
    print("seeds:", ", ".join(run_sql_files(SEEDS_DIR)) or "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
