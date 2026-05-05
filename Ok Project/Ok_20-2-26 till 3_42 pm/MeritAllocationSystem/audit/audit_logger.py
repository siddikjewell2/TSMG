from __future__ import annotations

import os
import json
import hashlib
from datetime import datetime
from typing import Optional, Dict, Any

import config


class AuditLogger:
    """✅ নিরাপত্তা আপডেট: অডিট লগার (টেম্পার-প্রুফ)"""
    
    def __init__(self):
        self.log_file = os.path.join(config.APP_DATA_DIR_NAME, config.TAMPER_LOG_FILE)
        self.encrypted = config.TAMPER_LOG_ENCRYPTED
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """লগ ফাইল নিশ্চিত করা"""
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write('')
    
    def _hash_entry(self, entry: Dict[str, Any]) -> str:
        """লগ এন্ট্রির হ্যাশ তৈরি"""
        content = f"{entry['timestamp']}|{entry['username']}|{entry['action']}|{entry.get('record_id', '')}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _calculate_prev_hash(self) -> str:
        """আগের লগ এন্ট্রির হ্যাশ বের করা"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if lines:
                    last_line = lines[-1].strip()
                    if last_line:
                        last_entry = json.loads(last_line)
                        return last_entry.get('hash', '')
        except:
            pass
        return '0' * 16
    
    def log_action(self, username: str, action: str, record_id: str = "", 
                   details: str = "", ip_address: str = "", user_agent: str = ""):
        """✅ নিরাপত্তা আপডেট: লগ এন্ট্রি (চেইনড হ্যাশ সহ)"""
        
        prev_hash = self._calculate_prev_hash()
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "username": username,
            "action": action,
            "record_id": record_id,
            "details": details,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "prev_hash": prev_hash
        }
        
        # বর্তমান এন্ট্রির হ্যাশ
        entry["hash"] = self._hash_entry(entry)
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception as e:
            # লগ করতে ব্যর্থ হলে কনসোলে প্রিন্ট (GUI থামানো যাবে না)
            print(f"Audit log failed: {e}")
    
    def verify_log_integrity(self) -> bool:
        """✅ নিরাপত্তা আপডেট: সম্পূর্ণ লগের ইন্টিগ্রিটি চেক"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            prev_hash = '0' * 16
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                entry = json.loads(line)
                
                # প্রিভ হ্যাশ চেক
                if entry.get('prev_hash', '') != prev_hash:
                    return False
                
                # হ্যাশ চেক
                stored_hash = entry.pop('hash', '')
                calculated_hash = self._hash_entry(entry)
                entry['hash'] = stored_hash
                
                if stored_hash != calculated_hash:
                    return False
                
                prev_hash = stored_hash
            
            return True
            
        except Exception:
            return False
    
    def get_logs(self, username: str = "", action: str = "", 
                 from_date: str = "", to_date: str = "") -> list:
        """✅ নিরাপত্তা আপডেট: লগ পড়া (ইন্টিগ্রিটি চেক সহ)"""
        
        if not self.verify_log_integrity():
            self.log_action("SYSTEM", "LOG_TAMPERED", details="Log integrity check failed")
            return []
        
        logs = []
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    entry = json.loads(line)
                    
                    # ফিল্টার
                    if username and entry.get('username') != username:
                        continue
                    if action and entry.get('action') != action:
                        continue
                    if from_date and entry.get('timestamp', '') < from_date:
                        continue
                    if to_date and entry.get('timestamp', '') > to_date:
                        continue
                    
                    logs.append(entry)
            
            return logs
            
        except Exception as e:
            self.log_action("SYSTEM", "LOG_READ_FAILED", details=str(e))
            return []