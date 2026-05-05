from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class AuditLogger:
    def __init__(self, db_path: str = "database/audit.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Create audit table if not exists"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                resource TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                status TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def log(self, username: str, action: str, resource: str, 
            details: Optional[Dict] = None, status: str = "SUCCESS"):
        """Log an action"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO audit_log (timestamp, username, action, resource, details, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            username,
            action,
            resource,
            json.dumps(details) if details else None,
            status
        ))
        conn.commit()
        conn.close()
    
    def get_logs(self, username: Optional[str] = None, 
                 action: Optional[str] = None,
                 limit: int = 100) -> List[Dict]:
        """Retrieve audit logs"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT * FROM audit_log"
        params = []
        
        if username or action:
            query += " WHERE"
            conditions = []
            if username:
                conditions.append(" username = ?")
                params.append(username)
            if action:
                if conditions:
                    query += " AND"
                conditions.append(" action = ?")
                params.append(action)
            query += " ".join(conditions)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

# Global instance
audit_logger = AuditLogger()