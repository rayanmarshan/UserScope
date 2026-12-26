"""
Content & Media platform specifications for UserScope.
"""

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from platforms import PlatformSpec


def _build_platforms() -> List["PlatformSpec"]:
    from platforms import PlatformSpec

    cat = "Content Platforms"
    return [
        PlatformSpec(
            name="YouTube",
            category=cat,
            url_template="https://www.youtube.com/@{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Vimeo",
            category=cat,
            url_template="https://vimeo.com/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Dailymotion",
            category=cat,
            url_template="https://www.dailymotion.com/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Medium",
            category=cat,
            url_template="https://medium.com/@{username}",
            method="HTTP + Content",
            not_found_indicators=("404", "page not found", "user not found"),
        ),
        PlatformSpec(
            name="WordPress",
            category=cat,
            url_template="https://{username}.wordpress.com/",
            method="HTTP + Content",
            not_found_indicators=("doesn't exist", "do you want to register"),
        ),
        PlatformSpec(
            name="Blogger",
            category=cat,
            url_template="https://{username}.blogspot.com/",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Spotify",
            category=cat,
            url_template="https://open.spotify.com/user/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="SoundCloud",
            category=cat,
            url_template="https://soundcloud.com/{username}",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Flickr",
            category=cat,
            url_template="https://www.flickr.com/people/{username}/",
            method="HTTP Status",
        ),
    ]


CONTENT_PLATFORMS: List["PlatformSpec"] = _build_platforms()
