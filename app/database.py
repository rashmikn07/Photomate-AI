"""SQLite database management for PhotoMate AI."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator, Optional

from app.config import DB_PATH

DEFAULT_SKILLS = ("Lighting", "Composition", "Storytelling", "Angles", "Editing")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create all PhotoMate AI SQLite tables and seed defaults."""
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                active_image_id TEXT,
                last_filter TEXT,
                camera_gear TEXT,
                context_summary TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                structured_json TEXT,
                image_id TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS uploaded_images (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                original_name TEXT NOT NULL,
                width INTEGER NOT NULL,
                height INTEGER NOT NULL,
                mood_tag TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS journal_entries (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                caption TEXT DEFAULT '',
                memory_note TEXT DEFAULT '',
                album_name TEXT DEFAULT 'Favorites',
                image_path TEXT DEFAULT '',
                recipe_json TEXT,
                mood_tag TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS editing_recipes (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                filter_name TEXT NOT NULL,
                intensity REAL DEFAULT 1.0,
                exposure REAL DEFAULT 0.0,
                contrast REAL DEFAULT 0.0,
                warmth REAL DEFAULT 0.0,
                vignette REAL DEFAULT 0.0,
                fade REAL DEFAULT 0.0,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS challenge_completions (
                id TEXT PRIMARY KEY,
                challenge_id TEXT NOT NULL,
                completed_date TEXT NOT NULL,
                notes TEXT DEFAULT '',
                image_path TEXT DEFAULT '',
                xp_awarded INTEGER DEFAULT 25,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS skill_stats (
                skill_name TEXT PRIMARY KEY,
                xp INTEGER NOT NULL DEFAULT 0,
                level INTEGER NOT NULL DEFAULT 1
            );
            """
        )

        for skill in DEFAULT_SKILLS:
            conn.execute(
                "INSERT OR IGNORE INTO skill_stats (skill_name, xp, level) VALUES (?, 0, 1)",
                (skill,),
            )

        # Seed a starter editing recipe if none exist
        count = conn.execute("SELECT COUNT(*) FROM editing_recipes").fetchone()[0]
        if count == 0:
            conn.execute(
                """
                INSERT INTO editing_recipes
                (id, name, filter_name, intensity, exposure, contrast, warmth, vignette, fade, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    "Lavender Dusk Signature",
                    "purple_aesthetic",
                    0.95,
                    4.0,
                    8.0,
                    -4.0,
                    0.22,
                    0.12,
                    "Soft plum shadows with creamy highlights for twilight portraits.",
                    _utc_now(),
                ),
            )


# ---------------- Chat Sessions & Memory ----------------

def create_chat_session(title: str = "New Studio Session") -> dict[str, Any]:
    now = _utc_now()
    sid = str(uuid.uuid4())
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO chat_sessions (id, title, active_image_id, last_filter, camera_gear, context_summary, created_at, updated_at)
            VALUES (?, ?, NULL, NULL, NULL, '', ?, ?)
            """,
            (sid, title, now, now),
        )
    return get_chat_session(sid)  # type: ignore[return-value]


def get_chat_session(session_id: str) -> Optional[dict[str, Any]]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM chat_sessions WHERE id = ?", (session_id,)).fetchone()
        return dict(row) if row else None


def list_chat_sessions() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_sessions ORDER BY updated_at DESC LIMIT 30"
        ).fetchall()
        return [dict(r) for r in rows]


def update_session_memory(
    session_id: str,
    *,
    title: Optional[str] = None,
    active_image_id: Optional[str] = None,
    last_filter: Optional[str] = None,
    camera_gear: Optional[str] = None,
    context_summary: Optional[str] = None,
) -> None:
    fields: list[str] = ["updated_at = ?"]
    values: list[Any] = [_utc_now()]
    if title is not None:
        fields.append("title = ?")
        values.append(title)
    if active_image_id is not None:
        fields.append("active_image_id = ?")
        values.append(active_image_id)
    if last_filter is not None:
        fields.append("last_filter = ?")
        values.append(last_filter)
    if camera_gear is not None:
        fields.append("camera_gear = ?")
        values.append(camera_gear)
    if context_summary is not None:
        fields.append("context_summary = ?")
        values.append(context_summary)

    values.append(session_id)
    with get_conn() as conn:
        conn.execute(f"UPDATE chat_sessions SET {', '.join(fields)} WHERE id = ?", values)


def add_chat_message(
    session_id: str,
    role: str,
    content: str,
    structured_json: Optional[dict[str, Any]] = None,
    image_id: Optional[str] = None,
) -> dict[str, Any]:
    now = _utc_now()
    mid = str(uuid.uuid4())
    payload = json.dumps(structured_json) if structured_json else None
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO chat_messages (id, session_id, role, content, structured_json, image_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (mid, session_id, role, content, payload, image_id, now),
        )
        conn.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now, session_id))
    return {
        "id": mid,
        "session_id": session_id,
        "role": role,
        "content": content,
        "structured": structured_json,
        "image_id": image_id,
        "created_at": now,
    }


def get_chat_messages(session_id: str) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC",
            (session_id,),
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        raw = item.pop("structured_json", None)
        item["structured"] = json.loads(raw) if raw else None
        result.append(item)
    return result


def clear_chat_messages(session_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
        conn.execute(
            "UPDATE chat_sessions SET context_summary = '', updated_at = ? WHERE id = ?",
            (_utc_now(), session_id),
        )


def delete_chat_session(session_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))


# ---------------- Uploaded Images ----------------

def save_uploaded_image_record(
    image_id: str,
    filename: str,
    original_name: str,
    width: int,
    height: int,
    mood_tag: str = "",
) -> dict[str, Any]:
    now = _utc_now()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO uploaded_images (id, filename, original_name, width, height, mood_tag, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (image_id, filename, original_name, width, height, mood_tag, now),
        )
    return {
        "id": image_id,
        "filename": filename,
        "original_name": original_name,
        "width": width,
        "height": height,
        "mood_tag": mood_tag,
        "created_at": now,
    }


def get_uploaded_image(image_id: str) -> Optional[dict[str, Any]]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM uploaded_images WHERE id = ?", (image_id,)).fetchone()
        return dict(row) if row else None


def update_uploaded_image_mood(image_id: str, mood_tag: str) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE uploaded_images SET mood_tag = ? WHERE id = ?", (mood_tag, image_id))


def list_uploaded_images(limit: int = 20) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM uploaded_images ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------- Personal Photo Journal & Recipes ----------------

def create_journal_entry(
    *,
    title: str,
    caption: str,
    memory_note: str,
    album_name: str,
    image_path: str,
    recipe_json: Optional[dict[str, Any]],
    mood_tag: str,
) -> dict[str, Any]:
    eid = str(uuid.uuid4())
    now = _utc_now()
    payload = json.dumps(recipe_json) if recipe_json else None
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO journal_entries
            (id, title, caption, memory_note, album_name, image_path, recipe_json, mood_tag, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (eid, title, caption, memory_note, album_name or "Favorites", image_path, payload, mood_tag, now),
        )
    award_skill_xp("Storytelling", 15)
    return {
        "id": eid,
        "title": title,
        "caption": caption,
        "memory_note": memory_note,
        "album_name": album_name or "Favorites",
        "image_path": image_path,
        "recipe": recipe_json,
        "mood_tag": mood_tag,
        "created_at": now,
    }


def list_journal_entries(album_name: Optional[str] = None) -> list[dict[str, Any]]:
    with get_conn() as conn:
        if album_name and album_name.lower() != "all":
            rows = conn.execute(
                "SELECT * FROM journal_entries WHERE album_name = ? ORDER BY created_at DESC",
                (album_name,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM journal_entries ORDER BY created_at DESC").fetchall()
    entries = []
    for row in rows:
        item = dict(row)
        raw = item.pop("recipe_json", None)
        item["recipe"] = json.loads(raw) if raw else None
        entries.append(item)
    return entries


def list_albums() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT album_name, COUNT(*) as count FROM journal_entries GROUP BY album_name ORDER BY count DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def delete_journal_entry(entry_id: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM journal_entries WHERE id = ?", (entry_id,))
        return cur.rowcount > 0


def save_editing_recipe(
    *,
    name: str,
    filter_name: str,
    intensity: float,
    exposure: float,
    contrast: float,
    warmth: float,
    vignette: float,
    fade: float,
    notes: str = "",
) -> dict[str, Any]:
    rid = str(uuid.uuid4())
    now = _utc_now()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO editing_recipes
            (id, name, filter_name, intensity, exposure, contrast, warmth, vignette, fade, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (rid, name, filter_name, intensity, exposure, contrast, warmth, vignette, fade, notes, now),
        )
    award_skill_xp("Editing", 12)
    return {
        "id": rid,
        "name": name,
        "filter_name": filter_name,
        "intensity": intensity,
        "exposure": exposure,
        "contrast": contrast,
        "warmth": warmth,
        "vignette": vignette,
        "fade": fade,
        "notes": notes,
        "created_at": now,
    }


def list_editing_recipes() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM editing_recipes ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def delete_editing_recipe(recipe_id: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM editing_recipes WHERE id = ?", (recipe_id,))
        return cur.rowcount > 0


# ---------------- Challenges & Skill Tracker ----------------

def award_skill_xp(skill_name: str, xp_gain: int) -> dict[str, Any]:
    if skill_name not in DEFAULT_SKILLS:
        skill_name = "Composition"
    with get_conn() as conn:
        row = conn.execute(
            "SELECT xp, level FROM skill_stats WHERE skill_name = ?", (skill_name,)
        ).fetchone()
        current_xp = (row["xp"] if row else 0) + max(0, xp_gain)
        new_level = max(1, 1 + current_xp // 50)
        conn.execute(
            "INSERT OR REPLACE INTO skill_stats (skill_name, xp, level) VALUES (?, ?, ?)",
            (skill_name, current_xp, new_level),
        )
    return {"skill_name": skill_name, "xp": current_xp, "level": new_level}


def record_challenge_completion(
    challenge_id: str,
    skill_name: str,
    notes: str = "",
    image_path: str = "",
    xp_awarded: int = 25,
) -> dict[str, Any]:
    cid = str(uuid.uuid4())
    now = _utc_now()
    today = datetime.now().strftime("%Y-%m-%d")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO challenge_completions
            (id, challenge_id, completed_date, notes, image_path, xp_awarded, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (cid, challenge_id, today, notes, image_path, xp_awarded, now),
        )
    award_skill_xp(skill_name, xp_awarded)
    return {
        "id": cid,
        "challenge_id": challenge_id,
        "completed_date": today,
        "notes": notes,
        "image_path": image_path,
        "xp_awarded": xp_awarded,
        "created_at": now,
    }


def get_challenge_progress() -> dict[str, Any]:
    with get_conn() as conn:
        completions = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM challenge_completions ORDER BY created_at DESC"
            ).fetchall()
        ]
        skills = [
            dict(r)
            for r in conn.execute("SELECT * FROM skill_stats ORDER BY skill_name ASC").fetchall()
        ]
        journal_count = conn.execute("SELECT COUNT(*) FROM journal_entries").fetchone()[0]
        recipe_count = conn.execute("SELECT COUNT(*) FROM editing_recipes").fetchone()[0]

    total_xp = sum(s["xp"] for s in skills)
    completed_ids = {c["challenge_id"] for c in completions}
    unique_days = sorted({c["completed_date"] for c in completions}, reverse=True)

    return {
        "completions": completions,
        "completed_ids": sorted(completed_ids),
        "total_completed": len(completions),
        "unique_days_count": len(unique_days),
        "skills": skills,
        "total_xp": total_xp,
        "studio_rank": _compute_rank(total_xp),
        "journal_count": journal_count,
        "recipe_count": recipe_count,
    }


def _compute_rank(total_xp: int) -> str:
    if total_xp >= 400:
        return "Creative Director"
    if total_xp >= 250:
        return "Visual Storyteller"
    if total_xp >= 120:
        return "Studio Alchemist"
    if total_xp >= 50:
        return "Light Chaser"
    return "Rising Shutterbug"
