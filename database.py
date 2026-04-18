"""
database.py - Database layer for AI-Based Smart Complaint & Issue Management System
Handles all SQLite operations: create, read, update, and schema migrations.
"""

import sqlite3
import os

# Path to the SQLite database file
DB_PATH = "complaints.db"


# ─────────────────────────────────────────────────────────────
# DEPARTMENT MAPPING  (NEW)
# Maps complaint category → responsible department
# ─────────────────────────────────────────────────────────────
CATEGORY_DEPARTMENT = {
    "Road":        "Municipal Department",
    "Water":       "Water Department",
    "Electricity": "Electricity Board",
    "General":     "General Services",
}


def get_connection():
    """Return a new SQLite connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us access columns by name
    return conn


# ─────────────────────────────────────────────────────────────
# SCHEMA SETUP
# ─────────────────────────────────────────────────────────────
def init_db():
    """
    Create (or upgrade) the database tables.
    Uses ALTER TABLE … ADD COLUMN so existing data is never lost
    when new columns are added in the upgraded version.
    """
    conn = get_connection()
    c = conn.cursor()

    # --- Main complaints table ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            text        TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            priority    TEXT    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'Pending',
            department  TEXT,                          -- NEW: auto-assigned dept
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- NEW: for escalation
        )
    """)

    # --- Feedback table (NEW) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL UNIQUE,
            rating       INTEGER NOT NULL,
            comment      TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        )
    """)

    # --- Photos table (NEW) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS photos (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            filename     TEXT    NOT NULL,
            mime_type    TEXT    NOT NULL DEFAULT 'image/jpeg',
            data         BLOB    NOT NULL,
            uploaded_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        )
    """)

    # ── Safe migrations: add columns if they don't already exist ──
    _add_column_if_missing(c, "complaints", "department", "TEXT")
    _add_column_if_missing(c, "complaints", "created_at",
                           "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    conn.commit()
    conn.close()


def _add_column_if_missing(cursor, table, column, col_type):
    """Helper: add a column to a table only if it doesn't exist yet."""
    cursor.execute(f"PRAGMA table_info({table})")
    existing = [row["name"] for row in cursor.fetchall()]
    if column not in existing:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")


# ─────────────────────────────────────────────────────────────
# COMPLAINT CRUD
# ─────────────────────────────────────────────────────────────
def insert_complaint(text: str, category: str, priority: str) -> int:
    """
    Insert a new complaint.
    Department is auto-assigned from CATEGORY_DEPARTMENT map.
    Returns the new row's id.
    """
    department = CATEGORY_DEPARTMENT.get(category, "General Services")
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """INSERT INTO complaints (text, category, priority, status, department)
           VALUES (?, ?, ?, 'Pending', ?)""",
        (text, category, priority, department)
    )
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return new_id


def get_all_complaints():
    """Return all complaints as a list of sqlite3.Row objects."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT c.*,
               f.rating,
               f.comment AS feedback_comment
        FROM   complaints c
        LEFT JOIN feedback f ON f.complaint_id = c.id
        ORDER  BY c.id DESC
    """)
    rows = c.fetchall()
    conn.close()
    return rows


def get_complaint_by_id(complaint_id: int):
    """Fetch a single complaint (with feedback) by primary key."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT c.*,
               f.rating,
               f.comment AS feedback_comment
        FROM   complaints c
        LEFT JOIN feedback f ON f.complaint_id = c.id
        WHERE  c.id = ?
    """, (complaint_id,))
    row = c.fetchone()
    conn.close()
    return row


def update_complaint_status(complaint_id: int, new_status: str):
    """
    Update status of a complaint.
    Status workflow: Pending → In Progress → Resolved → Closed
    Once 'Closed', the row is locked (checked in app.py before calling this).
    """
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (new_status, complaint_id)
    )
    conn.commit()
    conn.close()


def update_complaint_priority(complaint_id: int, new_priority: str):
    """Update priority (used by the escalation engine)."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE complaints SET priority = ? WHERE id = ?",
        (new_priority, complaint_id)
    )
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────
# FEEDBACK  (NEW)
# ─────────────────────────────────────────────────────────────
def insert_feedback(complaint_id: int, rating: int, comment: str = ""):
    """Save user feedback for a resolved/closed complaint."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """INSERT OR REPLACE INTO feedback (complaint_id, rating, comment)
           VALUES (?, ?, ?)""",
        (complaint_id, rating, comment)
    )
    conn.commit()
    conn.close()


def get_feedback(complaint_id: int):
    """Return feedback row for a given complaint, or None."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM feedback WHERE complaint_id = ?",
        (complaint_id,)
    )
    row = c.fetchone()
    conn.close()
    return row


# ─────────────────────────────────────────────────────────────
# DUPLICATE DETECTION  (NEW)
# ─────────────────────────────────────────────────────────────
def find_similar_complaints(text: str, threshold: float = 0.5):
    """
    Lightweight duplicate check using word-overlap (Jaccard similarity).
    Returns a list of complaint rows that are considered similar.
    """
    words_new = set(text.lower().split())
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, text, category, status FROM complaints")
    all_rows = c.fetchall()
    conn.close()

    similar = []
    for row in all_rows:
        words_existing = set(row["text"].lower().split())
        union = words_new | words_existing
        if not union:
            continue
        intersection = words_new & words_existing
        score = len(intersection) / len(union)
        if score >= threshold:
            similar.append(dict(row))
    return similar


# ─────────────────────────────────────────────────────────────
# STATISTICS  (used by charts)
# ─────────────────────────────────────────────────────────────
def get_category_counts():
    """Return {category: count} dict."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT category, COUNT(*) as cnt FROM complaints GROUP BY category")
    result = {row["category"]: row["cnt"] for row in c.fetchall()}
    conn.close()
    return result


def get_priority_counts():
    """Return {priority: count} dict."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT priority, COUNT(*) as cnt FROM complaints GROUP BY priority")
    result = {row["priority"]: row["cnt"] for row in c.fetchall()}
    conn.close()
    return result


def get_status_counts():
    """Return {status: count} dict."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT status, COUNT(*) as cnt FROM complaints GROUP BY status")
    result = {row["status"]: row["cnt"] for row in c.fetchall()}
    conn.close()
    return result


# ─────────────────────────────────────────────────────────────
# PHOTO STORAGE  (NEW)
# Photos are stored as BLOBs so no file-system folder is needed.
# ─────────────────────────────────────────────────────────────
def save_photo(complaint_id: int, filename: str, mime_type: str, data: bytes) -> int:
    """Persist an uploaded photo for a complaint. Returns the new photo id."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        """INSERT INTO photos (complaint_id, filename, mime_type, data)
           VALUES (?, ?, ?, ?)""",
        (complaint_id, filename, mime_type, data)
    )
    photo_id = c.lastrowid
    conn.commit()
    conn.close()
    return photo_id


def get_photos(complaint_id: int) -> list:
    """Return all photo rows for a complaint (id, filename, mime_type, data, uploaded_at)."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, filename, mime_type, data, uploaded_at FROM photos WHERE complaint_id = ? ORDER BY id",
        (complaint_id,)
    )
    rows = c.fetchall()
    conn.close()
    return rows


def delete_photo(photo_id: int):
    """Remove a single photo by its id."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
    conn.commit()
    conn.close()


def get_photo_count(complaint_id: int) -> int:
    """Return how many photos are attached to a complaint."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM photos WHERE complaint_id = ?", (complaint_id,))
    count = c.fetchone()[0]
    conn.close()
    return count
