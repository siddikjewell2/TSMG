from __future__ import annotations

import os
import zipfile
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional


class BackupManager:
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.databases = [
            "database/users.db",
        ]
    
    def create_backup(self, reason: str = "manual") -> Path:
        """Create a backup of all databases"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{timestamp}.zip"
        backup_path = self.backup_dir / backup_name
        
        with zipfile.ZipFile(backup_path, 'w') as zipf:
            # Backup databases
            for db in self.databases:
                if Path(db).exists():
                    zipf.write(db, f"databases/{Path(db).name}")
            
            # Add metadata
            metadata = {
                "timestamp": timestamp,
                "reason": reason,
                "files": self.databases,
                "version": "2.0.0"
            }
            zipf.writestr("metadata.json", json.dumps(metadata, indent=2))
        
        # Clean old backups (keep last 10)
        self._clean_old_backups(keep=10)
        
        print(f"✅ Backup created: {backup_name}")
        return backup_path
    
    def _clean_old_backups(self, keep: int = 10):
        """Keep only recent backups"""
        backups = sorted(self.backup_dir.glob("backup_*.zip"))
        for old_backup in backups[:-keep]:
            try:
                old_backup.unlink()
                print(f"🗑️ Removed old backup: {old_backup.name}")
            except:
                pass
    
    def list_backups(self) -> List[dict]:
        """List all available backups"""
        backups = []
        for backup in sorted(self.backup_dir.glob("backup_*.zip"), reverse=True):
            stat = backup.stat()
            backups.append({
                "name": backup.name,
                "size": stat.st_size,
                "size_mb": round(stat.st_size / (1024 * 1024), 2),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "path": str(backup)
            })
        return backups
    
    def auto_backup(self):
        """Automatic backup - runs daily"""
        # Check last backup time
        backups = self.list_backups()
        if backups:
            last_backup = datetime.fromisoformat(backups[0]["modified"])
            if datetime.now() - last_backup < timedelta(days=1):
                print(f"⏭️ Skipping auto backup - last backup was less than 24 hours ago")
                return  # Already backed up today
        
        # Create automatic backup
        self.create_backup(reason="automatic")
        print(f"✅ Auto backup completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def restore_backup(self, backup_name: str) -> bool:
        """Restore from a backup file"""
        backup_path = self.backup_dir / backup_name
        if not backup_path.exists():
            print(f"❌ Backup not found: {backup_name}")
            return False
        
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # Extract to temp directory first
                extract_path = Path("restore_temp")
                zipf.extractall(extract_path)
                
                # Restore databases
                for db in self.databases:
                    db_name = Path(db).name
                    backup_db = extract_path / "databases" / db_name
                    if backup_db.exists():
                        # Create backup of current db before restore
                        if Path(db).exists():
                            current_backup = self.backup_dir / f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{db_name}.bak"
                            Path(db).rename(current_backup)
                        
                        # Restore from backup
                        import shutil
                        shutil.copy2(backup_db, db)
                        print(f"✅ Restored: {db}")
                
                # Cleanup
                import shutil
                shutil.rmtree(extract_path, ignore_errors=True)
            
            print(f"✅ Restore completed from: {backup_name}")
            return True
            
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False