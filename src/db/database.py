import hashlib
import json
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

SCHEMA_VERSION = 1
PASSWORD_ITERATIONS = 240_000

_DATABASE_NOTICE: str | None = None
_CONNECTIONS: dict[str, sqlite3.Connection] = {}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_database_path() -> Path:
    from src import config
    return Path(config.DATABASE_PATH)


def get_database_notice() -> str | None:
    return _DATABASE_NOTICE


def clear_database_notice() -> None:
    global _DATABASE_NOTICE
    _DATABASE_NOTICE = None


@lru_cache(maxsize=1)
def _cached_connection(database_path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(
        database_path,
        check_same_thread=False,
        timeout=30,
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")
    _CONNECTIONS[database_path] = connection
    return connection


def close_database_connection(database_path: str | Path | None = None) -> None:
    if database_path is None:
        paths = list(_CONNECTIONS)
    else:
        paths = [Path(database_path).resolve().as_posix()]
    for path in paths:
        connection = _CONNECTIONS.pop(path, None)
        if connection is not None:
            try:
                connection.close()
            except sqlite3.Error:
                pass
    _cached_connection.cache_clear()
    for path in paths:
        _CONNECTIONS.pop(path, None)


def close_database_connections() -> None:
    close_database_connection()


def _password_hash(password: str, salt: bytes, iterations: int = PASSWORD_ITERATIONS) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )


def _is_corrupt(connection: sqlite3.Connection) -> bool:
    try:
        rows = connection.execute("PRAGMA quick_check").fetchall()
        return not (len(rows) == 1 and rows[0][0] == "ok")
    except sqlite3.DatabaseError:
        return True


def _preserve_corrupt_database(database_path: Path) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup_path = database_path.with_name(
        f"{database_path.stem}.corrupt-{timestamp}-{uuid.uuid4().hex[:8]}.bak"
    )
    database_path.replace(backup_path)
    return backup_path


def initialize_database(database_path: str | Path | None = None) -> str | None:
    global _DATABASE_NOTICE

    path = Path(database_path) if database_path is not None else get_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    path_key = path.resolve().as_posix()
    connection = sqlite3.connect(path_key, check_same_thread=False, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    notice = None
    if path.exists() and _is_corrupt(connection):
        connection.close()
        close_database_connection(path)
        backup_path = _preserve_corrupt_database(path)
        notice = (
            f"The SQLite database was damaged and was preserved at "
            f"{backup_path.name}. A fresh database was initialized."
        )
        connection = sqlite3.connect(path_key, check_same_thread=False, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER PRIMARY KEY,
                applied_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                password_iterations INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS profiles (
                user_id TEXT PRIMARY KEY,
                profile_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """
        )
        existing_version = connection.execute(
            "SELECT MAX(version) FROM schema_version"
        ).fetchone()[0]
        if existing_version is None:
            connection.execute(
                "INSERT INTO schema_version (version, applied_at) VALUES (?, ?)",
                (SCHEMA_VERSION, utc_now()),
            )
        connection.commit()
    finally:
        connection.close()

    if path_key not in _CONNECTIONS:
        cached = _cached_connection(path_key)
        cached.execute("PRAGMA foreign_keys = ON")
        cached.execute("PRAGMA busy_timeout = 30000")

    _DATABASE_NOTICE = notice or _DATABASE_NOTICE
    return notice


def get_connection(database_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(database_path) if database_path is not None else get_database_path()
    initialize_database(path)
    path_key = path.resolve().as_posix()
    return _CONNECTIONS.get(path_key) or _cached_connection(path_key)


def create_user(name: str, email: str, password: str) -> dict:
    normalized_email = email.strip().casefold()
    salt = secrets.token_bytes(16)
    password_hash = _password_hash(password, salt)
    user_id = uuid.uuid4().hex
    timestamp = utc_now()

    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO users (
                id, name, email, password_salt, password_hash,
                password_iterations, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                name.strip(),
                normalized_email,
                salt,
                password_hash,
                PASSWORD_ITERATIONS,
                timestamp,
                timestamp,
            ),
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("duplicate_email") from exc

    return get_user_by_id(user_id) or {}


def get_user_by_email(email: str) -> dict | None:
    row = get_connection().execute(
        "SELECT id, name, email FROM users WHERE email = ?",
        (email.strip().casefold(),),
    ).fetchone()
    return dict(row) if row else None


def get_user_by_id(user_id: str) -> dict | None:
    row = get_connection().execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row else None


def get_password_record(email: str) -> dict | None:
    row = get_connection().execute(
        """
        SELECT id, name, email, password_salt, password_hash, password_iterations
        FROM users
        WHERE email = ?
        """,
        (email.strip().casefold(),),
    ).fetchone()
    return dict(row) if row else None


def get_password_record_by_id(user_id: str) -> dict | None:
    row = get_connection().execute(
        """
        SELECT id, name, email, password_salt, password_hash, password_iterations
        FROM users
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()
    return dict(row) if row else None


def update_password(user_id: str, new_password: str) -> bool:
    record = get_password_record_by_id(user_id)
    if record is None:
        return False
    salt = secrets.token_bytes(16)
    password_hash = _password_hash(new_password, salt)
    cursor = get_connection().execute(
        """
        UPDATE users
        SET password_salt = ?, password_hash = ?, password_iterations = ?, updated_at = ?
        WHERE id = ?
        """,
        (salt, password_hash, PASSWORD_ITERATIONS, utc_now(), user_id),
    )
    get_connection().commit()
    return cursor.rowcount == 1


def reset_password_by_email(email: str, new_password: str) -> bool:
    record = get_password_record(email)
    if record is None:
        return False
    return update_password(record["id"], new_password)


def save_profile_record(user_id: str, profile: dict) -> dict:
    if get_user_by_id(user_id) is None:
        raise ValueError("unknown_user")
    timestamp = utc_now()
    get_connection().execute(
        """
        INSERT INTO profiles (user_id, profile_json, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            profile_json = excluded.profile_json,
            updated_at = excluded.updated_at
        """,
        (user_id, json.dumps(profile, sort_keys=True), timestamp),
    )
    get_connection().commit()
    return get_profile_record(user_id) or {}


def get_profile_record(user_id: str) -> dict | None:
    row = get_connection().execute(
        "SELECT profile_json FROM profiles WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        return None
    try:
        profile = json.loads(row["profile_json"])
    except json.JSONDecodeError:
        return None
    return profile if isinstance(profile, dict) else None