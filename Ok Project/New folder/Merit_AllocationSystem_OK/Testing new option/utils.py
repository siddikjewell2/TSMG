from __future__ import annotations

import base64
import json
import os
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import config


def get_app_data_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        appdata = str(Path.home() / "AppData" / "Roaming")
    p = Path(appdata) / config.APP_DATA_DIR_NAME
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_license_file_path() -> Path:
    return get_app_data_dir() / config.LICENSE_FILE_NAME


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def days(n: int) -> timedelta:
    return timedelta(days=int(n))


def minutes(n: int) -> timedelta:
    return timedelta(minutes=int(n))


def isoformat_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_iso(s: str) -> datetime:
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    return datetime.fromisoformat(s)


def json_dumps(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def json_loads(s: str):
    return json.loads(s)


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode("utf-8").rstrip("=")