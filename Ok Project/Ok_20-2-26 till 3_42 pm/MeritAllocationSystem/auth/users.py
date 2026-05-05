from __future__ import annotations
import sqlite3
import hashlib
import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    username: str
    password_hash: str
    role: str
    created_at: str
    last_login: Optional[str] = None

class UserManager:
    def __init__(self, db_path: str = "database/users.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            """)
    
    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username: str, password: str, role: str = "user") -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, self._hash_password(password), role)
                )
            return True
        except sqlite3.IntegrityError:
            return False
    
    def verify_user(self, username: str, password: str) -> Optional[User]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            )
            row = cursor.fetchone()
            if row and row["password_hash"] == self._hash_password(password):
                # Update last login
                conn.execute(
                    "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?",
                    (username,)
                )
                return User(
                    username=row["username"],
                    password_hash=row["password_hash"],
                    role=row["role"],
                    created_at=row["created_at"],
                    last_login=row["last_login"]
                )
        return None
    
    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        user = self.verify_user(username, old_password)
        if user:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE username = ?",
                    (self._hash_password(new_password), username)
                )
            return True
        return False
    
    def delete_user(self, username: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM users WHERE username = ?", (username,))
            return cursor.rowcount > 0
    
    def list_users(self) -> list[User]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM users")
            return [User(**dict(row)) for row in cursor.fetchall()]