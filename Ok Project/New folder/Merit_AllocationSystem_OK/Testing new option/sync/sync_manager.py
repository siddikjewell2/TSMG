from __future__ import annotations

import json
import hashlib
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any
import os

class SyncManager:
    def __init__(self, db_path: str = "database/sync.db"):
        self.db_path = db_path
        self.local_db = "database/users.db"
        self._init_db()
    
    def _init_db(self):
        """Initialize sync tracking database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sync_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_name TEXT NOT NULL,
                record_id TEXT NOT NULL,
                checksum TEXT NOT NULL,
                last_modified TEXT NOT NULL,
                synced INTEGER DEFAULT 0,
                sync_time TEXT
            )
        ")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sync_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_name TEXT NOT NULL,
                record_id TEXT NOT NULL,
                operation TEXT NOT NULL,
                data TEXT,
                timestamp TEXT NOT NULL,
                status TEXT DEFAULT 'PENDING'
            )
        """)
        conn.commit()
        conn.close()
    
    def calculate_checksum(self, data: Dict) -> str:
        """Calculate MD5 checksum of data"""
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def add_to_queue(self, table: str, record_id: str, operation: str, data: Dict = None):
        """Add operation to sync queue"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO sync_queue (table_name, record_id, operation, data, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            table, record_id, operation,
            json.dumps(data) if data else None,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()
    
    def sync_pending(self) -> Dict[str, Any]:
        """Sync all pending operations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM sync_queue 
            WHERE status = 'PENDING' 
            ORDER BY timestamp ASC
        """)
        pending = cursor.fetchall()
        
        results = {
            "synced": 0,
            "failed": 0,
            "errors": []
        }
        
        for item in pending:
            try:
                # TODO: Implement actual sync logic
                # This would connect to a central server
                
                # Mark as synced
                cursor.execute("""
                    UPDATE sync_queue 
                    SET status = 'SYNCED' 
                    WHERE id = ?
                """, (item[0],))
                results["synced"] += 1
            except Exception as e:
                results["failed"] += 1
                results["errors"].append(str(e))
        
        conn.commit()
        conn.close()
        return results
    
    def get_sync_status(self) -> Dict:
        """Get sync status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM sync_queue WHERE status = 'PENDING'")
        pending = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM sync_queue WHERE status = 'SYNCED'")
        synced = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(sync_time) FROM sync_status")
        last_sync = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "pending": pending,
            "synced": synced,
            "total": pending + synced,
            "last_sync": last_sync or "Never"
        }