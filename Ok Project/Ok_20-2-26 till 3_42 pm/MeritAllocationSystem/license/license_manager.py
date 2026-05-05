from __future__ import annotations

import json
import hashlib
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

import config
from license.machine_id import get_machine_id, get_machine_name, get_os_info  # ✅ ঠিক করা হয়েছে
from audit.audit_logger import AuditLogger


class LicenseError(Exception):
    pass


class LicenseManager:
    def __init__(self):
        self.license_file = os.path.join(config.APP_DATA_DIR_NAME, config.LICENSE_FILE_NAME)
        self.audit = AuditLogger()
        self._license_data = None
    
    def _hash_license_data(self, data: Dict[str, Any]) -> str:
        """✅ নিরাপত্তা আপডেট: লাইসেন্স ডাটা হ্যাশ করা"""
        content = f"{data['machine_id']}|{data['expiry']}|{data['license_key']}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def _verify_integrity(self, data: Dict[str, Any]) -> bool:
        """✅ নিরাপত্তা আপডেট: ইন্টিগ্রিটি চেক"""
        if 'hash' not in data:
            return False
        
        stored_hash = data.pop('hash', '')
        calculated_hash = self._hash_license_data(data)
        data['hash'] = stored_hash  # রিস্টোর
        
        return stored_hash == calculated_hash
    
    def create_license(self, license_key: str, expiry_days: int = 365) -> Dict[str, Any]:
        """✅ নিরাপত্তা আপডেট: লাইসেন্স তৈরি (হ্যাশ সহ)"""
        machine_id = get_machine_id()
        machine_name = get_machine_name()
        os_info = get_os_info()
        expiry = (datetime.now() + timedelta(days=expiry_days)).isoformat()
        
        license_data = {
            "machine_id": machine_id,
            "machine_name": machine_name,
            "os_info": os_info,
            "expiry": expiry,
            "license_key": license_key,
            "created_at": datetime.now().isoformat()
        }
        
        # হ্যাশ যোগ করা
        license_data["hash"] = self._hash_license_data(license_data)
        
        return license_data
    
    def save_license(self, license_data: Dict[str, Any]) -> bool:
        """✅ নিরাপত্তা আপডেট: লাইসেন্স সেভ"""
        try:
            os.makedirs(os.path.dirname(self.license_file), exist_ok=True)
            
            with open(self.license_file, 'w', encoding='utf-8') as f:
                json.dump(license_data, f, indent=2)
            
            self._license_data = license_data
            
            # অডিট লগ
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_SAVED",
                details=f"Expiry: {license_data['expiry']}"
            )
            
            return True
        except Exception as e:
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_SAVE_FAILED",
                details=str(e)
            )
            return False
    
    def load_license(self) -> Optional[Dict[str, Any]]:
        """✅ নিরাপত্তা আপডেট: লাইসেন্স লোড (ইন্টিগ্রিটি চেক সহ)"""
        if not os.path.exists(self.license_file):
            return None
        
        try:
            with open(self.license_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # ইন্টিগ্রিটি চেক
            if not self._verify_integrity(data):
                self.audit.log_action(
                    username="SYSTEM",
                    action="LICENSE_TAMPERED",
                    details="Integrity check failed"
                )
                raise LicenseError("License file has been tampered with")
            
            self._license_data = data
            return data
            
        except Exception as e:
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_LOAD_FAILED",
                details=str(e)
            )
            return None
    
    def verify_license(self) -> bool:
        """✅ নিরাপত্তা আপডেট: লাইসেন্স ভেরিফিকেশন"""
        data = self.load_license()
        if not data:
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_MISSING"
            )
            return False
        
        # মেশিন আইডি চেক
        current_machine = get_machine_id()
        if data['machine_id'] != current_machine:
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_MACHINE_MISMATCH",
                details=f"Expected: {data['machine_id']}, Got: {current_machine}"
            )
            return False
        
        # মেয়াদ চেক
        expiry = datetime.fromisoformat(data['expiry'])
        if datetime.now() > expiry:
            self.audit.log_action(
                username="SYSTEM",
                action="LICENSE_EXPIRED",
                details=f"Expired: {expiry}"
            )
            return False
        
        return True
    
    def get_expiry_date(self) -> Optional[datetime]:
        """লাইসেন্সের মেয়াদ তারিখ"""
        if self._license_data and 'expiry' in self._license_data:
            return datetime.fromisoformat(self._license_data['expiry'])
        return None
    
    def days_remaining(self) -> int:
        """কত দিন বাকি"""
        expiry = self.get_expiry_date()
        if not expiry:
            return 0
        
        remaining = (expiry - datetime.now()).days
        return max(0, remaining)