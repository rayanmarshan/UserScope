"""
Configuration management for UserScope.
Handles loading, saving, and validating user settings and application paths.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = BASE_DIR / "data"
DEFAULT_RESULTS_DIR = BASE_DIR / "results"
SETTINGS_FILE = DEFAULT_DATA_DIR / "settings.json"
HISTORY_FILE = DEFAULT_DATA_DIR / "history.json"

ALL_CATEGORIES = [
    "Social Media",
    "Developer Platforms",
    "Gaming Platforms",
    "Content Platforms",
    "Cybersecurity Platforms",
]


@dataclass
class AppConfig:
    """Application configuration persisted to data/settings.json."""

    max_concurrency: int = 15
    timeout: float = 10.0
    results_dir: str = str(DEFAULT_RESULTS_DIR)
    show_not_found: bool = True
    show_unknown: bool = True
    enabled_categories: List[str] = field(default_factory=lambda: list(ALL_CATEGORIES))
    disabled_platforms: List[str] = field(default_factory=list)

    def ensure_directories(self) -> None:
        """Ensure required data and results directories exist."""
        DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)
        Path(self.results_dir).mkdir(parents=True, exist_ok=True)

    def save(self) -> None:
        """Persist configuration to disk."""
        self.ensure_directories()
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=4)

    @classmethod
    def load(cls) -> "AppConfig":
        """Load configuration from disk or return defaults."""
        DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)
        if SETTINGS_FILE.exists():
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                config = cls(
                    max_concurrency=max(1, min(50, int(data.get("max_concurrency", 15)))),
                    timeout=max(2.0, min(60.0, float(data.get("timeout", 10.0)))),
                    results_dir=str(data.get("results_dir", str(DEFAULT_RESULTS_DIR))),
                    show_not_found=bool(data.get("show_not_found", True)),
                    show_unknown=bool(data.get("show_unknown", True)),
                    enabled_categories=list(data.get("enabled_categories", ALL_CATEGORIES)),
                    disabled_platforms=list(data.get("disabled_platforms", [])),
                )
                config.ensure_directories()
                return config
            except (OSError, ValueError, TypeError):
                pass

        config = cls()
        config.save()
        return config
