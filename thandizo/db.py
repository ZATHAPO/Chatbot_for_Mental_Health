"""Stage 8 - Database and analytics. Stores anonymised metadata only (no message text, no names)."""
import os
import sqlite3
import time

DB_PATH = os.environ.get("THANDIZO_DB", os.path.join(os.path.dirname(__file__), "thandizo.db"))


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.execute(
        """CREATE TABLE IF NOT EXISTS interactions (
               id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, ts REAL, language TEXT,
               emotion TEXT, intent TEXT, module TEXT, crisis INTEGER, latency_ms INTEGER, mode TEXT)"""
    )
    return c


def log_interaction(session_id, language, emotion, intent, module, crisis, latency_ms, mode):
    with _conn() as c:
        c.execute(
            "INSERT INTO interactions (session_id, ts, language, emotion, intent, module, crisis, latency_ms, mode)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            (session_id, time.time(), language, emotion, intent, module, int(crisis), latency_ms, mode),
        )


def summary() -> dict:
    with _conn() as c:
        total = c.execute("SELECT COUNT(*) FROM interactions").fetchone()[0]
        sessions = c.execute("SELECT COUNT(DISTINCT session_id) FROM interactions").fetchone()[0]
        modules = dict(c.execute("SELECT module, COUNT(*) FROM interactions GROUP BY module").fetchall())
        langs = dict(c.execute("SELECT language, COUNT(*) FROM interactions GROUP BY language").fetchall())
        crises = c.execute("SELECT COUNT(*) FROM interactions WHERE crisis=1").fetchone()[0]
    return {"messages": total, "sessions": sessions, "modules": modules, "languages": langs,
            "crisis_escalations": crises}
