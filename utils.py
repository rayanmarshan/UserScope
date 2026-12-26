"""
Utility functions for UserScope: username validation, HTTP headers,
time formatting, and local scan history persistence.
"""

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

from config import DEFAULT_DATA_DIR, HISTORY_FILE

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validate a target username before scanning.
    Returns (is_valid, error_message).
    """
    cleaned = username.strip()
    if not cleaned:
        return False, "Username cannot be empty."
    if len(cleaned) > 64:
        return False, "Username must be 64 characters or fewer."
    if not USERNAME_PATTERN.match(cleaned):
        return (
            False,
            "Username may only contain letters, numbers, dots (.), underscores (_), and hyphens (-).",
        )
    return True, ""


def format_duration(seconds: float) -> str:
    """Format elapsed seconds into a human-readable string."""
    if seconds < 1.0:
        return f"{int(seconds * 1000)} ms"
    return f"{seconds:.2f} s"


def utc_timestamp() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def load_history() -> List[Dict[str, Any]]:
    """Load previous scan summaries from data/history.json."""
    DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError, TypeError):
        return []


def save_history_entry(entry: Dict[str, Any], max_entries: int = 50) -> None:
    """Append a scan summary to data/history.json, keeping the most recent entries."""
    history = load_history()
    history.insert(0, entry)
    history = history[:max_entries]
    DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)
