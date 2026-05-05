from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from license.machine_id import get_machine_code

SECRET_KEY = b"MERIT_SYSTEM_PRIVATE_SECRET_2025"
APP_DIR_NAME = "MeritAllocationSystem"
LICENSE_FILE_NAME = "license.json"


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _dt_to_str(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def _parse_dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _sign(payload_bytes: bytes) -> str:
    sig = hmac.new(SECRET_KEY, payload_bytes, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(sig).decode("utf-8").rstrip("=")


def _verify(payload_bytes: bytes, signature: str) -> bool:
    sig = (signature or "").strip()
    pad = (-len(sig)) % 4
    if pad:
        sig += "=" * pad
    try:
        given = base64.urlsafe_b64decode(sig.encode("utf-8"))
    except Exception:
        return False
    expected = hmac.new(SECRET_KEY, payload_bytes, hashlib.sha256).digest()
    return hmac.compare_digest(given, expected)


def get_app_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    p = Path(base) / APP_DIR_NAME
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_license_path() -> Path:
    return get_app_dir() / LICENSE_FILE_NAME


@dataclass
class LicenseStatus:
    ok: bool
    reason: str
    machine_code: str
    expires_at: Optional[datetime] = None
    days_left: Optional[int] = None


def load_license() -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    path = get_license_path()
    if not path.exists():
        return False, "No license file", None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return False, "License file invalid", None
        return True, "OK", data
    except Exception as e:
        return False, f"Failed to read license: {e}", None


def save_license(data: Dict[str, Any]) -> Tuple[bool, str]:
    path = get_license_path()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return True, "Saved"


def check_license() -> LicenseStatus:
    machine = get_machine_code()
    
    ok, msg, data = load_license()
    if not ok or not data:
        return LicenseStatus(False, "No license. Please renew/activate.", machine)
    
    if data.get("machine_code") != machine:
        return LicenseStatus(False, "Machine mismatch.", machine)
    
    payload = {
        "machine_code": data.get("machine_code", ""),
        "issued_at": data.get("issued_at", ""),
        "expires_at": data.get("expires_at", ""),
    }
    payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
    
    if not _verify(payload_bytes, str(data.get("signature", ""))):
        return LicenseStatus(False, "Signature invalid.", machine)
    
    try:
        expires = _parse_dt(str(data["expires_at"]))
    except Exception:
        return LicenseStatus(False, "License expiry invalid.", machine)
    
    now = _now_utc()
    if now > expires:
        return LicenseStatus(False, "License expired.", machine, expires_at=expires, days_left=0)
    
    days_left = int((expires - now).total_seconds() // 86400)
    return LicenseStatus(True, "OK", machine, expires_at=expires, days_left=days_left)


def _group4(s: str) -> str:
    return "-".join(s[i:i + 4] for i in range(0, len(s), 4))


def _ungroup(code: str) -> str:
    return "".join((code or "").strip().upper().split()).replace("-", "")


def _b32_encode_nopad(b: bytes) -> str:
    return base64.b32encode(b).decode("ascii").rstrip("=").upper()


def _b32_decode_nopad(s: str) -> bytes:
    s = _ungroup(s)
    if not s:
        raise ValueError("empty")
    pad = (-len(s)) % 8
    if pad:
        s += "=" * pad
    return base64.b32decode(s.encode("ascii"))


def _try_decode_as_human_code(code: str) -> Optional[Dict[str, Any]]:
    try:
        raw = _b32_decode_nopad(code)
        pack = json.loads(raw.decode("utf-8"))
        if isinstance(pack, dict) and "machine_code" in pack and "signature" in pack:
            return pack
    except Exception:
        return None
    return None


def _try_decode_as_legacy_base64(code: str) -> Optional[Dict[str, Any]]:
    try:
        key = (code or "").strip()
        key = "".join(key.split())
        if not key:
            return None
        pad = (-len(key)) % 4
        if pad:
            key += "=" * pad
        raw = base64.urlsafe_b64decode(key.encode("utf-8"))
        pack = json.loads(raw.decode("utf-8"))
        if isinstance(pack, dict) and "machine_code" in pack and "signature" in pack:
            return pack
    except Exception:
        return None
    return None


def decode_renew_key(renew_key: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    pack = _try_decode_as_human_code(renew_key)
    if pack is None:
        pack = _try_decode_as_legacy_base64(renew_key)
    
    if pack is None:
        return False, "Invalid key format", None
    
    return True, "OK", pack


def renew_license(renew_key: str) -> Tuple[bool, str]:
    ok, msg, pack = decode_renew_key(renew_key)
    if not ok or not pack:
        return False, msg
    
    machine = get_machine_code()
    if str(pack.get("machine_code", "")).strip() != machine:
        return False, "Wrong machine"
    
    payload = {
        "machine_code": str(pack.get("machine_code", "")).strip(),
        "issued_at": str(pack.get("issued_at", "")).strip(),
        "expires_at": str(pack.get("expires_at", "")).strip(),
    }
    payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
    
    if not _verify(payload_bytes, str(pack.get("signature", ""))):
        return False, "Renew key signature invalid."
    
    save_license({
        "machine_code": payload["machine_code"],
        "issued_at": payload["issued_at"],
        "expires_at": payload["expires_at"],
        "signature": str(pack.get("signature", "")).strip(),
        "format": "HUMAN_B32",
    })
    return True, "License renewed successfully."