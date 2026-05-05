from __future__ import annotations

import hashlib
import platform
import uuid


def _win_machine_guid() -> str | None:
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography")
        val, _ = winreg.QueryValueEx(key, "MachineGuid")
        return str(val)
    except Exception:
        return None


def get_raw_machine_fingerprint() -> str:
    parts: list[str] = []
    
    guid = _win_machine_guid()
    if guid:
        parts.append(f"GUID={guid}")
    
    try:
        parts.append(f"NODE={uuid.getnode()}")
    except Exception:
        pass
    
    try:
        parts.append(f"SYS={platform.system()}")
        parts.append(f"REL={platform.release()}")
        parts.append(f"VER={platform.version()}")
        parts.append(f"ARCH={platform.machine()}")
    except Exception:
        pass
    
    return "|".join(parts) if parts else "UNKNOWN"


def get_machine_code() -> str:
    raw = get_raw_machine_fingerprint().encode("utf-8", errors="ignore")
    h = hashlib.sha256(raw).hexdigest().upper()
    code = f"{h[:4]}-{h[4:8]}-{h[8:12]}-{h[12:16]}"
    return code