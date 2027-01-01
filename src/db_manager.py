import os
from pathlib import Path
from contextlib import contextmanager
from dotenv import load_dotenv
from mysql.connector import Error
from mysql.connector.pooling import MySQLConnectionPool

ROOT = Path(__file__).resolve().parents[1]


class DatabaseConnectionError(RuntimeError):
    pass


class DatabaseManager:
    def __init__(self):
        load_dotenv(ROOT / ".env")
        try:
            self._pool = MySQLConnectionPool(
                pool_size=2,
                host=os.getenv("DB_HOST", "127.0.0.1"),
                port=int(os.getenv("DB_PORT", "3306")),
                user=os.environ["DB_USER"],
                password=os.environ["DB_PASSWORD"],
                connection_timeout=10,
            )
        except (Error, KeyError, ValueError) as exc:
            raise DatabaseConnectionError(
                "Check MySQL service and .env settings"
            ) from exc

    @contextmanager
    def transaction(self):
        with self._pool.get_connection() as connection:
            try:
                with connection.cursor(buffered=True) as cur:
                    yield cur
                connection.commit()
            except Exception:
                connection.rollback()
                raise


def statements(path):
    return [s.strip() for s in path.read_text().split(";") if s.strip()]
