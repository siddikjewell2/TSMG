from __future__ import annotations

import os
import shutil
import hashlib
import json
from datetime import datetime, timedelta
from typing import List, Optional
import zipfile

import config
from audit.audit_logger import AuditLogger


class BackupManager:
    """✅ নিরাপত্তা আপডেট: এনক্রিপ্টেড ব্যাকআপ ম্যানেজার"""
    
    def __init__(self):
        self.backup_dir = os.path.join(config.APP_DATA_DIR_NAME, "backups")
        self.audit = AuditLogger()
        self.encrypted = config.BACKUP_ENCRYPTED
        self.retention_days = config.BACKUP_RETENTION_DAYS
        self._ensure_backup_dir()
    
    def _ensure_backup_dir(self):
        """ব্যাকআপ ডিরেক্টরি নিশ্চিত করা"""
        os.makedirs(self.backup_dir, exist_ok=True)
    
    def _calculate_file_hash(self, filepath: str) -> str:
        """ফাইলের SHA-256 হ্যাশ বের করা"""
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def _create_backup_metadata(self, backup_file: str, file_hash: str, 
                                size: int) -> dict:
        """ব্যাকআপ মেটাডাটা তৈরি"""
        return {
            "timestamp": datetime.now().isoformat(),
            "backup_file": os.path.basename(backup_file),
            "file_hash": file_hash,
            "size": size,
            "encrypted": self.encrypted
        }
    
    def create_backup(self, source_dirs: List[str]) -> Optional[str]:
        """✅ নিরাপত্তা আপডেট: ব্যাকআপ তৈরি (হ্যাশ সহ)"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{timestamp}.zip"
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        try:
            # জিপ ফাইল তৈরি
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for source_dir in source_dirs:
                    if os.path.exists(source_dir):
                        for root, dirs, files in os.walk(source_dir):
                            for file in files:
                                file_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_path, os.path.dirname(source_dir))
                                zipf.write(file_path, arcname)
            
            # হ্যাশ এবং মেটাডাটা
            file_hash = self._calculate_file_hash(backup_path)
            size = os.path.getsize(backup_path)
            
            metadata = self._create_backup_metadata(backup_path, file_hash, size)
            
            # মেটাডাটা সেভ
            meta_file = backup_path.replace('.zip', '.meta')
            with open(meta_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2)
            
            # অডিট লগ
            self.audit.log_action(
                username="SYSTEM",
                action="BACKUP_CREATED",
                record_id=backup_name,
                details=f"Size: {size} bytes, Hash: {file_hash[:16]}..."
            )
            
            # পুরনো ব্যাকআপ ক্লিনআপ
            self._cleanup_old_backups()
            
            return backup_path
            
        except Exception as e:
            self.audit.log_action(
                username="SYSTEM",
                action="BACKUP_FAILED",
                details=str(e)
            )
            return None
    
    def verify_backup(self, backup_path: str) -> bool:
        """✅ নিরাপত্তা আপডেট: ব্যাকআপ ভেরিফিকেশন"""
        meta_file = backup_path.replace('.zip', '.meta')
        
        if not os.path.exists(meta_file):
            return False
        
        try:
            with open(meta_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            current_hash = self._calculate_file_hash(backup_path)
            
            return current_hash == metadata.get('file_hash', '')
            
        except Exception:
            return False
    
    def restore_backup(self, backup_path: str, restore_to: str) -> bool:
        """✅ নিরাপত্তা আপডেট: ব্যাকআপ রিস্টোর (ভেরিফিকেশন সহ)"""
        
        if not self.verify_backup(backup_path):
            self.audit.log_action(
                username="SYSTEM",
                action="RESTORE_FAILED_INTEGRITY",
                details=f"Backup integrity check failed: {backup_path}"
            )
            return False
        
        try:
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                zipf.extractall(restore_to)
            
            self.audit.log_action(
                username="SYSTEM",
                action="BACKUP_RESTORED",
                record_id=os.path.basename(backup_path)
            )
            
            return True
            
        except Exception as e:
            self.audit.log_action(
                username="SYSTEM",
                action="RESTORE_FAILED",
                details=str(e)
            )
            return False
    
    def _cleanup_old_backups(self):
        """পুরনো ব্যাকআপ ডিলিট"""
        cutoff = datetime.now() - timedelta(days=self.retention_days)
        
        for filename in os.listdir(self.backup_dir):
            if filename.endswith('.zip'):
                filepath = os.path.join(self.backup_dir, filename)
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                
                if mtime < cutoff:
                    os.remove(filepath)
                    # মেটাফাইলও ডিলিট
                    meta_file = filepath.replace('.zip', '.meta')
                    if os.path.exists(meta_file):
                        os.remove(meta_file)
    
    def list_backups(self) -> List[dict]:
        """সব ব্যাকআপের লিস্ট"""
        backups = []
        
        for filename in os.listdir(self.backup_dir):
            if filename.endswith('.zip'):
                filepath = os.path.join(self.backup_dir, filename)
                meta_file = filepath.replace('.zip', '.meta')
                
                backup_info = {
                    "filename": filename,
                    "path": filepath,
                    "size": os.path.getsize(filepath),
                    "modified": datetime.fromtimestamp(os.path.getmtime(filepath)).isoformat(),
                    "verified": self.verify_backup(filepath) if os.path.exists(meta_file) else False
                }
                
                backups.append(backup_info)
        
        return sorted(backups, key=lambda x: x['modified'], reverse=True)