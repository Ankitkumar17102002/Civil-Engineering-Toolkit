# ══════════════════════════════════════════════════════════════════
#  database.py — SQLite Project & BBS Storage
# ══════════════════════════════════════════════════════════════════

import sqlite3
import json
import os
import shutil
from datetime import datetime
from config import DB_PATH, BACKUP_DIR


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            chainage      TEXT DEFAULT '',
            client        TEXT DEFAULT '',
            prepared_by   TEXT DEFAULT 'Sparsh Engineering',
            notes         TEXT DEFAULT '',
            created_at    TEXT NOT NULL,
            updated_at    TEXT NOT NULL,
            is_active     INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bbs_entries (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id    INTEGER NOT NULL,
            member_type   TEXT NOT NULL,
            bar_mark      TEXT NOT NULL,
            shape_code    TEXT DEFAULT '01',
            diameter      INTEGER NOT NULL,
            spacing       TEXT DEFAULT '.',
            dim_A         REAL DEFAULT 0,
            dim_B         REAL DEFAULT 0,
            dim_C         REAL DEFAULT 0,
            cover         REAL DEFAULT 25,
            num_bars      INTEGER DEFAULT 1,
            cutting_len   REAL DEFAULT 0,
            unit_weight   REAL DEFAULT 0,
            total_weight  REAL DEFAULT 0,
            remarks       TEXT DEFAULT '',
            created_at    TEXT NOT NULL,
            updated_at    TEXT NOT NULL,
            revision      INTEGER DEFAULT 1,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bbs_history (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_id      INTEGER NOT NULL,
            project_id    INTEGER NOT NULL,
            data_json     TEXT NOT NULL,
            revision      INTEGER NOT NULL,
            changed_at    TEXT NOT NULL,
            change_type   TEXT DEFAULT 'update',
            FOREIGN KEY (entry_id) REFERENCES bbs_entries(id) ON DELETE CASCADE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS custom_shapes (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            formula       TEXT NOT NULL,
            params_json   TEXT NOT NULL,
            calc_expr     TEXT NOT NULL,
            created_at    TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS estimation_results (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id    INTEGER NOT NULL,
            member_type   TEXT NOT NULL,
            length_m      REAL, width_mm REAL, depth_mm REAL,
            count         INTEGER DEFAULT 1,
            fck           INTEGER DEFAULT 20,
            volume_m3     REAL, formwork_m2 REAL,
            cement_bags   REAL, sand_m3 REAL, agg_m3 REAL,
            water_L       REAL, steel_kg REAL,
            total_cost    REAL DEFAULT 0,
            data_json     TEXT DEFAULT '{}',
            created_at    TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ── Project CRUD ──────────────────────────────────────────────────

def create_project(name, chainage="", client="", prepared_by="Sparsh Engineering", notes=""):
    conn = get_conn()
    now = datetime.now().isoformat()
    c = conn.execute(
        "INSERT INTO projects (name, chainage, client, prepared_by, notes, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (name, chainage, client, prepared_by, notes, now, now)
    )
    conn.commit()
    pid = c.lastrowid
    conn.close()
    return pid


def get_all_projects():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM projects WHERE is_active=1 ORDER BY updated_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_project(pid):
    conn = get_conn()
    row = conn.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_project(pid, **kwargs):
    conn = get_conn()
    kwargs["updated_at"] = datetime.now().isoformat()
    sets = ", ".join(f"{k}=?" for k in kwargs)
    vals = list(kwargs.values()) + [pid]
    conn.execute(f"UPDATE projects SET {sets} WHERE id=?", vals)
    conn.commit()
    conn.close()


def delete_project(pid):
    conn = get_conn()
    conn.execute("UPDATE projects SET is_active=0, updated_at=? WHERE id=?",
                 (datetime.now().isoformat(), pid))
    conn.commit()
    conn.close()


# ── BBS Entry CRUD ────────────────────────────────────────────────

def add_bbs_entry(project_id, member_type, bar_mark, shape_code, diameter,
                  spacing, dim_A, dim_B, dim_C, cover, num_bars,
                  cutting_len, unit_wt, total_wt, remarks=""):
    conn = get_conn()
    now = datetime.now().isoformat()
    c = conn.execute(
        """INSERT INTO bbs_entries
        (project_id, member_type, bar_mark, shape_code, diameter, spacing,
         dim_A, dim_B, dim_C, cover, num_bars, cutting_len, unit_weight,
         total_weight, remarks, created_at, updated_at, revision)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)""",
        (project_id, member_type, bar_mark, shape_code, diameter, spacing,
         dim_A, dim_B, dim_C, cover, num_bars, cutting_len, unit_wt,
         total_wt, remarks, now, now)
    )
    eid = c.lastrowid
    # Save initial revision
    _save_history(conn, eid, project_id, 1, "create")
    conn.commit()
    conn.close()
    return eid


def get_bbs_entries(project_id, member_type=None):
    conn = get_conn()
    if member_type:
        rows = conn.execute(
            "SELECT * FROM bbs_entries WHERE project_id=? AND member_type=? ORDER BY id",
            (project_id, member_type)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM bbs_entries WHERE project_id=? ORDER BY member_type, id",
            (project_id,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_bbs_entry(entry_id, **kwargs):
    conn = get_conn()
    # Get current revision
    row = conn.execute("SELECT revision, project_id FROM bbs_entries WHERE id=?",
                       (entry_id,)).fetchone()
    if not row:
        conn.close()
        return
    new_rev = row["revision"] + 1
    kwargs["revision"] = new_rev
    kwargs["updated_at"] = datetime.now().isoformat()
    sets = ", ".join(f"{k}=?" for k in kwargs)
    vals = list(kwargs.values()) + [entry_id]
    conn.execute(f"UPDATE bbs_entries SET {sets} WHERE id=?", vals)
    _save_history(conn, entry_id, row["project_id"], new_rev, "update")
    conn.commit()
    conn.close()


def delete_bbs_entry(entry_id):
    conn = get_conn()
    conn.execute("DELETE FROM bbs_entries WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()


def _save_history(conn, entry_id, project_id, revision, change_type):
    row = conn.execute("SELECT * FROM bbs_entries WHERE id=?", (entry_id,)).fetchone()
    if row:
        data = dict(row)
        conn.execute(
            "INSERT INTO bbs_history (entry_id, project_id, data_json, revision, changed_at, change_type) "
            "VALUES (?,?,?,?,?,?)",
            (entry_id, project_id, json.dumps(data), revision,
             datetime.now().isoformat(), change_type)
        )


def get_entry_history(entry_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM bbs_history WHERE entry_id=? ORDER BY revision DESC",
        (entry_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Estimation ────────────────────────────────────────────────────

def save_estimation(project_id, member_type, length_m, width_mm, depth_mm,
                    count, fck, volume_m3, formwork_m2, cement_bags,
                    sand_m3, agg_m3, water_L, steel_kg, total_cost, data_json="{}"):
    conn = get_conn()
    now = datetime.now().isoformat()
    conn.execute(
        """INSERT INTO estimation_results
        (project_id, member_type, length_m, width_mm, depth_mm, count, fck,
         volume_m3, formwork_m2, cement_bags, sand_m3, agg_m3, water_L,
         steel_kg, total_cost, data_json, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (project_id, member_type, length_m, width_mm, depth_mm, count, fck,
         volume_m3, formwork_m2, cement_bags, sand_m3, agg_m3, water_L,
         steel_kg, total_cost, data_json, now)
    )
    conn.commit()
    conn.close()


def get_estimations(project_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM estimation_results WHERE project_id=? ORDER BY id DESC",
        (project_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Settings ──────────────────────────────────────────────────────

def set_setting(key, value):
    conn = get_conn()
    conn.execute(
        "INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)",
        (key, str(value))
    )
    conn.commit()
    conn.close()


def get_setting(key, default=None):
    conn = get_conn()
    row = conn.execute("SELECT value FROM app_settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row["value"] if row else default


# ── Backup ────────────────────────────────────────────────────────

def create_backup():
    if not os.path.exists(DB_PATH):
        return None
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"sparsh_bbs_backup_{ts}.db")
    shutil.copy2(DB_PATH, backup_path)
    # Keep only last 20 backups
    backups = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.endswith(".db")],
        reverse=True
    )
    for old in backups[20:]:
        try:
            os.remove(os.path.join(BACKUP_DIR, old))
        except OSError:
            pass
    return backup_path


def get_bbs_summary(project_id):
    """Get summary stats for a project."""
    conn = get_conn()
    row = conn.execute(
        """SELECT COUNT(*) as total_bars,
                  SUM(total_weight) as total_steel,
                  COUNT(DISTINCT member_type) as member_count
           FROM bbs_entries WHERE project_id=?""",
        (project_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else {"total_bars": 0, "total_steel": 0, "member_count": 0}


# Initialize on import
init_db()
