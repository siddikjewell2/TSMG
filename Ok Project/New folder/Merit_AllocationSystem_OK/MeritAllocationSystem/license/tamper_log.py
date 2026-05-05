from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime


def append_tamper_event(log_path: Path, event: dict) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    event = dict(event)
    event["ts"] = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")