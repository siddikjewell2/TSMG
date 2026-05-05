from __future__ import annotations

import os
import sqlite3
import hashlib
from dataclasses import dataclass
from typing import Optional, Tuple, List

import config

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "users.db")


@dataclass
class User:
    username: str
    role: str  # "admin" or "user"


def _ensure_db_dir() -> None:
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db() -> None:
    """Create tables if not exist; ensure at least one admin exists."""
    try:
        _ensure_db_dir()
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)
        con.commit()

        # Ensure at least one admin exists
        cur.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
        admin_count = int(cur.fetchone()[0] or 0)

        if admin_count == 0:
            default_admin_user = getattr(config, "DEFAULT_ADMIN_USERNAME", "admin")
            default_admin_pass = getattr(config, "DEFAULT_ADMIN_PASSWORD", "admin123")

            cur.execute(
                "INSERT INTO users(username, password_hash, role) VALUES(?,?,?)",
                (default_admin_user, _hash_password(default_admin_pass), "admin"),
            )
            con.commit()
            print("✅ Default admin user created.")

        con.close()
        return True
    except Exception as e:
        print(f"❌ Database init error: {e}")
        return False


def authenticate(username: str, password: str) -> Optional[User]:
    """Return User if valid, else None."""
    try:
        username = (username or "").strip()
        if not username or not password:
            return None

        _ensure_db_dir()
        if not os.path.exists(DB_PATH):
            init_db()

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute("SELECT username, password_hash, role FROM users WHERE username=?", (username,))
        row = cur.fetchone()
        con.close()

        if not row:
            return None

        u, pw_hash, role = row
        if _hash_password(password) != pw_hash:
            return None

        return User(username=u, role=role)
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None


# ✅ এই ফাংশনটি login_window.py ব্যবহার করে
def authenticate_user(username: str, password: str) -> Optional[User]:
    """Compatibility wrapper for login_window.py"""
    return authenticate(username, password)


def create_user(username: str, password: str, role: str = "user") -> Tuple[bool, str]:
    """Create a new user."""
    try:
        username = (username or "").strip()
        if not username or not password:
            return False, "Username and password required."

        role = role if role in ("admin", "user") else "user"

        _ensure_db_dir()
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute(
            "INSERT INTO users(username, password_hash, role) VALUES(?,?,?)",
            (username, _hash_password(password), role),
        )
        con.commit()
        con.close()
        return True, "User created."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    except Exception as e:
        return False, f"Error: {e}"


def change_password(username: str, new_password: str) -> Tuple[bool, str]:
    """Change password for a user."""
    try:
        username = (username or "").strip()
        if not username or not new_password:
            return False, "Username and new password required."

        _ensure_db_dir()
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("SELECT id FROM users WHERE username=?", (username,))
        row = cur.fetchone()
        if not row:
            con.close()
            return False, "User not found."

        cur.execute(
            "UPDATE users SET password_hash=? WHERE username=?",
            (_hash_password(new_password), username),
        )
        con.commit()
        con.close()
        return True, "Password updated."
    except Exception as e:
        return False, f"Error: {e}"


def list_users() -> List[User]:
    """List all users (for admin panel)."""
    try:
        _ensure_db_dir()
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute("SELECT username, role FROM users ORDER BY role DESC, username ASC")
        rows = cur.fetchall()
        con.close()
        return [User(username=r[0], role=r[1]) for r in rows]
    except Exception:
        return []


def delete_user(username: str) -> Tuple[bool, str]:
    """Delete a user (admin panel helper). Prevent deleting last admin."""
    try:
        username = (username or "").strip()
        if not username:
            return False, "Username required."

        _ensure_db_dir()
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("SELECT role FROM users WHERE username=?", (username,))
        row = cur.fetchone()
        if not row:
            con.close()
            return False, "User not found."

        role = row[0]

        if role == "admin":
            cur.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
            admin_count = int(cur.fetchone()[0] or 0)
            if admin_count <= 1:
                con.close()
                return False, "Cannot delete the last admin user."

        cur.execute("DELETE FROM users WHERE username=?", (username,))
        con.commit()
        con.close()
        return True, "User deleted."
    except Exception as e:
        return False, f"Error: {e}"