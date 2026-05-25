"""
SQLite database module for MedAssist AI medical bot.

Provides user/session/message persistence with passlib bcrypt hashing.
"""

import os
import sqlite3
from passlib.context import CryptContext

# ── Configuration ──────────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "medassist.db")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── Connection helpers ─────────────────────────────────────────────────────
def get_db():
    """Return a sqlite3 connection with row factory set to dict-like Row."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist and seed the default admin account."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            thread_id TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES chat_sessions(id)
        );
    """)

    # Seed admin account only if it doesn't already exist
    existing = cursor.execute(
        "SELECT id FROM users WHERE username = ?", ("admin",)
    ).fetchone()

    if not existing:
        hashed = pwd_context.hash("admin123")
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("admin", hashed, "admin"),
        )

    conn.commit()
    conn.close()


# ── Password helpers ───────────────────────────────────────────────────────
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def _hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


# ── User CRUD ──────────────────────────────────────────────────────────────
def create_user(username: str, password: str, role: str = "user") -> dict | None:
    """Insert a new user. Returns the user dict on success, None on duplicate username."""
    conn = get_db()
    try:
        hashed = _hash_password(password)
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hashed, role),
        )
        conn.commit()
        user_id = cursor.lastrowid
        return get_user_by_username(username)
    except sqlite3.IntegrityError:
        # Duplicate username
        return None
    finally:
        conn.close()


def get_user_by_username(username: str) -> dict | None:
    """Return a user dict by username, or None if not found."""
    conn = get_db()
    row = conn.execute(
        "SELECT id, username, password_hash, role, created_at FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_all_users() -> list[dict]:
    """Return a list of all users (for admin overview)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, username, role, created_at FROM users ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_user(
    user_id: int,
    username: str | None = None,
    password: str | None = None,
    role: str | None = None,
) -> dict | None:
    """Update selected fields of a user. Returns updated user dict or None."""
    conn = get_db()
    try:
        # Build dynamic UPDATE based on provided fields
        fields = []
        values = []
        if username is not None:
            fields.append("username = ?")
            values.append(username)
        if password is not None:
            fields.append("password_hash = ?")
            values.append(_hash_password(password))
        if role is not None:
            fields.append("role = ?")
            values.append(role)

        if not fields:
            conn.close()
            return None

        values.append(user_id)
        conn.execute(
            f"UPDATE users SET {', '.join(fields)} WHERE id = ?", values
        )
        conn.commit()
        # Fetch updated row
        row = conn.execute(
            "SELECT id, username, role, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None
    except sqlite3.IntegrityError:
        conn.close()
        return None


def delete_user(user_id: int) -> bool:
    """Delete a user by id. Returns True if a row was deleted."""
    conn = get_db()
    cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# ── Session CRUD ───────────────────────────────────────────────────────────
def create_session(user_id: int, thread_id: str) -> dict | None:
    """Create a new chat session. Returns the session dict on success."""
    conn = get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO chat_sessions (user_id, thread_id) VALUES (?, ?)",
            (user_id, thread_id),
        )
        conn.commit()
        session_id = cursor.lastrowid
        row = conn.execute(
            "SELECT id, user_id, thread_id, created_at, updated_at FROM chat_sessions WHERE id = ?",
            (session_id,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None
    except sqlite3.IntegrityError:
        conn.close()
        return None


def get_user_sessions(user_id: int) -> list[dict]:
    """Return all chat sessions for a given user."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, user_id, thread_id, created_at, updated_at FROM chat_sessions "
        "WHERE user_id = ? ORDER BY updated_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_sessions() -> list[dict]:
    """Return all chat sessions (for admin overview)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, user_id, thread_id, created_at, updated_at FROM chat_sessions "
        "ORDER BY updated_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_session(session_id: int) -> bool:
    """Delete a session and all its messages (FK cascading handled manually)."""
    conn = get_db()
    # Delete messages first (explicit, since PRAGMA foreign_keys is ON but
    # we don't have ON DELETE CASCADE in the schema)
    conn.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
    cursor = conn.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# ── Message CRUD ───────────────────────────────────────────────────────────
def add_message(session_id: int, role: str, content: str) -> dict | None:
    """Add a message to a chat session. Returns the message dict on success."""
    conn = get_db()
    try:
        # Update the session's updated_at timestamp
        conn.execute(
            "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (session_id,),
        )
        cursor = conn.execute(
            "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content),
        )
        conn.commit()
        msg_id = cursor.lastrowid
        row = conn.execute(
            "SELECT id, session_id, role, content, timestamp FROM chat_messages WHERE id = ?",
            (msg_id,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None
    except sqlite3.IntegrityError:
        conn.close()
        return None


def get_session_messages(session_id: int) -> list[dict]:
    """Return all messages for a given chat session, ordered by timestamp."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, session_id, role, content, timestamp FROM chat_messages "
        "WHERE session_id = ? ORDER BY timestamp ASC",
        (session_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_session_by_thread_id(thread_id: str) -> dict | None:
    """Return a session dict by thread_id, or None if not found."""
    conn = get_db()
    row = conn.execute(
        "SELECT id, user_id, thread_id, created_at, updated_at FROM chat_sessions WHERE thread_id = ?",
        (thread_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_latest_report_message(session_id: int) -> dict | None:
    """Return the latest message with role 'report' for a session, or None."""
    conn = get_db()
    row = conn.execute(
        "SELECT id, session_id, role, content, timestamp FROM chat_messages "
        "WHERE session_id = ? AND role = 'report' ORDER BY timestamp DESC LIMIT 1",
        (session_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None