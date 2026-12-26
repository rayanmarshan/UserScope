"""
Platform registry and specification model for UserScope.
Aggregates all platform modules and provides lookup helpers.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class PlatformSpec:
    """Specification for a single OSINT target platform."""

    name: str
    category: str
    url_template: str
    method: str = "HTTP Status"
    check_url_template: Optional[str] = None
    found_status: Tuple[int, ...] = (200,)
    not_found_status: Tuple[int, ...] = (404,)
    found_indicators: Tuple[str, ...] = ()
    not_found_indicators: Tuple[str, ...] = ()
    unknown_indicators: Tuple[str, ...] = (
        "just a moment...",
        "cf-browser-verification",
        "access denied",
        "rate limit",
        "too many requests",
    )
    headers: Dict[str, str] = field(default_factory=dict)
    follow_redirects: bool = True

    def profile_url(self, username: str) -> str:
        """Return the public profile URL for the given username."""
        return self.url_template.format(username=username)

    def check_url(self, username: str) -> str:
        """Return the URL used to perform the verification request."""
        template = self.check_url_template or self.url_template
        return template.format(username=username)


from modules.content import CONTENT_PLATFORMS
from modules.cybersecurity import CYBERSECURITY_PLATFORMS
from modules.developers import DEVELOPER_PLATFORMS
from modules.gaming import GAMING_PLATFORMS
from modules.social import SOCIAL_PLATFORMS

ALL_PLATFORMS: List[PlatformSpec] = (
    SOCIAL_PLATFORMS
    + DEVELOPER_PLATFORMS
    + GAMING_PLATFORMS
    + CONTENT_PLATFORMS
    + CYBERSECURITY_PLATFORMS
)


def get_platforms_by_category() -> Dict[str, List[PlatformSpec]]:
    """Return platforms grouped by category name."""
    grouped: Dict[str, List[PlatformSpec]] = {}
    for platform in ALL_PLATFORMS:
        grouped.setdefault(platform.category, []).append(platform)
    return grouped


def filter_platforms(
    categories: Optional[List[str]] = None,
    disabled_names: Optional[List[str]] = None,
    selected_names: Optional[List[str]] = None,
) -> List[PlatformSpec]:
    """Filter platforms by enabled categories, disabled list, or explicit selection."""
    disabled_set = {name.lower() for name in (disabled_names or [])}
    selected_set = {name.lower() for name in (selected_names or [])} if selected_names else None
    category_set = set(categories) if categories else None

    result: List[PlatformSpec] = []
    for platform in ALL_PLATFORMS:
        if selected_set is not None:
            if platform.name.lower() in selected_set:
                result.append(platform)
            continue
        if category_set is not None and platform.category not in category_set:
            continue
        if platform.name.lower() in disabled_set:
            continue
        result.append(platform)
    return result
