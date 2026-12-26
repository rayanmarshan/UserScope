"""
Cybersecurity platform specifications for UserScope.
"""

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from platforms import PlatformSpec


def _build_platforms() -> List["PlatformSpec"]:
    from platforms import PlatformSpec

    cat = "Cybersecurity Platforms"
    return [
        PlatformSpec(
            name="TryHackMe",
            category=cat,
            url_template="https://tryhackme.com/p/{username}",
            check_url_template="https://tryhackme.com/api/user/exist/{username}",
            method="JSON API",
            found_indicators=('"success":true', '"success": true'),
            not_found_indicators=('"success":false', '"success": false'),
        ),
        PlatformSpec(
            name="Hack The Box",
            category=cat,
            url_template="https://app.hackthebox.com/users/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Keybase",
            category=cat,
            url_template="https://keybase.io/{username}",
            check_url_template="https://keybase.io/_/api/1.0/user/lookup.json?usernames={username}",
            method="JSON API",
            found_indicators=('"them": [', '"them":[{'),
            not_found_indicators=('"them": [null]', '"them":[null]'),
        ),
    ]


CYBERSECURITY_PLATFORMS: List["PlatformSpec"] = _build_platforms()
