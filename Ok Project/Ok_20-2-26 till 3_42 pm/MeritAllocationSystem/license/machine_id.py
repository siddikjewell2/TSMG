from __future__ import annotations

import hashlib
import platform
import uuid
import os


def get_machine_id() -> str:
    """
    ✅ ইউনিক মেশিন আইডি জেনারেট করে
    প্রতিটি কম্পিউটারের জন্য আলাদা আইডি
    """
    machine_id = ""
    
    try:
        if platform.system() == "Windows":
            # Windows: volume serial number
            import win32api
            volume = win32api.GetVolumeInformation("C:\\")[1]
            machine_id = str(volume)
        elif platform.system() == "Linux":
            # Linux: machine-id file
            with open("/etc/machine-id", "r") as f:
                machine_id = f.read().strip()
        elif platform.system() == "Darwin":
            # macOS: hardware UUID
            import subprocess
            result = subprocess.run(
                ["ioreg", "-d2", "-c", "IOPlatformExpertDevice"],
                capture_output=True, text=True
            )
            for line in result.stdout.split("\n"):
                if "IOPlatformUUID" in line:
                    machine_id = line.split('"')[-2]
                    break
        else:
            # Fallback: network MAC address
            machine_id = str(uuid.getnode())
    
    except Exception:
        # Fallback: random UUID
        machine_id = str(uuid.uuid4())
    
    # Hash the ID for consistent length
    return hashlib.sha256(machine_id.encode()).hexdigest()[:32]


def get_machine_name() -> str:
    """কম্পিউটারের নাম রিটার্ন করে"""
    return platform.node()


def get_os_info() -> str:
    """অপারেটিং সিস্টেমের তথ্য"""
    return f"{platform.system()} {platform.release()}"