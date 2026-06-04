import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1


def save(events: list[dict], path: str | Path, name: str = "") -> None:
    payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "name": name or Path(path).stem,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "events": events,
    }
    Path(path).write_text(json.dumps(payload, indent=2))


def load(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text())
    version = data.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported schema version {version!r} (expected {SCHEMA_VERSION})"
        )
    if "events" not in data or not isinstance(data["events"], list):
        raise ValueError("Macro file is missing an 'events' list")
    return data
