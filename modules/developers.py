"""
Developer platform specifications for UserScope.
"""

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from platforms import PlatformSpec


def _build_platforms() -> List["PlatformSpec"]:
    from platforms import PlatformSpec

    cat = "Developer Platforms"
    return [
        PlatformSpec(
            name="GitHub",
            category=cat,
            url_template="https://github.com/{username}",
            check_url_template="https://api.github.com/users/{username}",
            method="JSON API",
            headers={"Accept": "application/vnd.github.v3+json"},
        ),
        PlatformSpec(
            name="GitLab",
            category=cat,
            url_template="https://gitlab.com/{username}",
            check_url_template="https://gitlab.com/api/v4/users?username={username}",
            method="JSON API",
            found_indicators=('"username":',),
            not_found_indicators=("[]",),
        ),
        PlatformSpec(
            name="Bitbucket",
            category=cat,
            url_template="https://bitbucket.org/{username}/",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Stack Overflow",
            category=cat,
            url_template="https://stackoverflow.com/users/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="CodePen",
            category=cat,
            url_template="https://codepen.io/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Replit",
            category=cat,
            url_template="https://replit.com/@{username}",
            method="HTTP + Content",
            not_found_indicators=("this page does not exist", "not found"),
        ),
        PlatformSpec(
            name="Dev.to",
            category=cat,
            url_template="https://dev.to/{username}",
            check_url_template="https://dev.to/api/users/by_username?url={username}",
            method="JSON API",
        ),
        PlatformSpec(
            name="HackerOne",
            category=cat,
            url_template="https://hackerone.com/{username}",
            method="HTTP + Content",
            not_found_indicators=("page not found",),
        ),
        PlatformSpec(
            name="Behance",
            category=cat,
            url_template="https://www.behance.net/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Dribbble",
            category=cat,
            url_template="https://dribbble.com/{username}",
            method="HTTP Status",
        ),
    ]


DEVELOPER_PLATFORMS: List["PlatformSpec"] = _build_platforms()
