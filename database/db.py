"""
CompanionCare — Database Layer (SQLite)
FIXED VERSION
"""

import sqlite3
import os
import hashlib
import json
import logging
import threading
from contextlib import contextmanager

log = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# DATABASE PATH
# ─────────────────────────────────────────────────────────────

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_HERE)

DB_PATH = os.path.join(_PROJECT_ROOT, "data", "companioncare.db")

# ─────────────────────────────────────────────────────────────
# THREAD LOCAL CONNECTION
# ─────────────────────────────────────────────────────────────

_local = threading.local()


def get_conn():
    if not hasattr(_local, "conn") or _local.conn is None:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

        conn = sqlite3.connect(DB_PATH, check_same_thread=False)

        conn.row_factory = sqlite3.Row

        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")

        _local.conn = conn

    return _local.conn


# ─────────────────────────────────────────────────────────────
# SAFE DB CONTEXT
# ─────────────────────────────────────────────────────────────

@contextmanager
def _db():
    conn = get_conn()
    cur = conn.cursor()

    try:
        yield cur
        conn.commit()

    except Exception as exc:
        conn.rollback()
        print("DB ERROR:", exc)
        raise


# ─────────────────────────────────────────────────────────────
# SCHEMA
# ─────────────────────────────────────────────────────────────

SCHEMA_VERSION = 1

_DDL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    preferences TEXT DEFAULT '{}',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emotions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    source TEXT,
    emotion TEXT,
    confidence REAL,
    risk_level TEXT,
    raw_text TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS journals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    content TEXT,
    emotion TEXT,
    insights TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    role TEXT,
    message TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS questionnaires (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    answers TEXT,
    score REAL,
    risk_level TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    category TEXT,
    content TEXT,
    completed INTEGER DEFAULT 0,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db():
    conn = get_conn()
    conn.executescript(_DDL)
    conn.commit()


# ─────────────────────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────────────────────

def _hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(name, email, password):
    try:
        with _db() as c:
            c.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,
                (
                    name.strip(),
                    email.strip().lower(),
                    _hash_pw(password)
                )
            )

            return c.lastrowid

    except sqlite3.IntegrityError:
        return None


def login_user(email, password):
    with _db() as c:
        c.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE email=? AND password=?
            """,
            (
                email.strip().lower(),
                _hash_pw(password)
            )
        )

        row = c.fetchone()

    return dict(row) if row else None


def get_user(user_id):
    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM users
            WHERE id=?
            """,
            (user_id,)
        )

        row = c.fetchone()

    return dict(row) if row else None


# ─────────────────────────────────────────────────────────────
# EMOTIONS
# ─────────────────────────────────────────────────────────────

def save_emotion(
    user_id,
    source,
    emotion,
    confidence,
    risk_level,
    raw_text=""
):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            INSERT INTO emotions
            (user_id, source, emotion, confidence, risk_level, raw_text)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                source,
                emotion,
                confidence,
                risk_level,
                raw_text[:1000]
            )
        )


def get_emotions(user_id, limit=100):
    if user_id is None:
        return []

    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM emotions
            WHERE user_id=?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (user_id, limit)
        )

        return [dict(r) for r in c.fetchall()]


# ─────────────────────────────────────────────────────────────
# JOURNALS
# ─────────────────────────────────────────────────────────────

def save_journal(user_id, content, emotion, insights):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            INSERT INTO journals
            (user_id, content, emotion, insights)
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                content,
                emotion,
                insights
            )
        )


def get_journals(user_id, limit=20):
    if user_id is None:
        return []

    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM journals
            WHERE user_id=?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (user_id, limit)
        )

        return [dict(r) for r in c.fetchall()]


# ─────────────────────────────────────────────────────────────
# CHAT
# ─────────────────────────────────────────────────────────────

def save_chat(user_id, role, message):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            INSERT INTO chat_history
            (user_id, role, message)
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                role,
                message[:4000]
            )
        )


def get_chat(user_id, limit=50):
    if user_id is None:
        return []

    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM chat_history
            WHERE user_id=?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (user_id, limit)
        )

        rows = [dict(r) for r in c.fetchall()]

    return list(reversed(rows))


def clear_chat(user_id):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            DELETE FROM chat_history
            WHERE user_id=?
            """,
            (user_id,)
        )


# ─────────────────────────────────────────────────────────────
# QUESTIONNAIRES
# ─────────────────────────────────────────────────────────────

def save_questionnaire(user_id, answers, score, risk_level):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            INSERT INTO questionnaires
            (user_id, answers, score, risk_level)
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                json.dumps(answers),
                score,
                risk_level
            )
        )


def get_latest_questionnaire(user_id):
    if user_id is None:
        return None

    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM questionnaires
            WHERE user_id=?
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (user_id,)
        )

        row = c.fetchone()

    if row:
        d = dict(row)
        d["answers"] = json.loads(d["answers"] or "{}")
        return d

    return None


# ─────────────────────────────────────────────────────────────
# RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────

def save_recommendation(user_id, category, content):
    if user_id is None:
        return

    with _db() as c:
        c.execute(
            """
            INSERT INTO recommendations
            (user_id, category, content)
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                category,
                content
            )
        )


def get_recommendations(user_id):
    if user_id is None:
        return []

    with _db() as c:
        c.execute(
            """
            SELECT *
            FROM recommendations
            WHERE user_id=?
            ORDER BY timestamp DESC
            LIMIT 20
            """,
            (user_id,)
        )

        return [dict(r) for r in c.fetchall()]