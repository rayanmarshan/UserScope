"""
Gaming platform specifications for UserScope.
"""

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from platforms import PlatformSpec


def _build_platforms() -> List["PlatformSpec"]:
    from platforms import PlatformSpec

    cat = "Gaming Platforms"
    return [
        PlatformSpec(
            name="Steam",
            category=cat,
            url_template="https://steamcommunity.com/id/{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "the specified profile could not be found",
                "profile could not be found",
            ),
        ),
        PlatformSpec(
            name="Twitch",
            category=cat,
            url_template="https://www.twitch.tv/{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "sorry. unless you've got a time machine",
                "content is unavailable",
            ),
        ),
        PlatformSpec(
            name="Roblox",
            category=cat,
            url_template="https://www.roblox.com/user.aspx?username={username}",
            method="HTTP + Content",
            not_found_indicators=("page cannot be found", "user not found"),
        ),
        PlatformSpec(
            name="Minecraft",
            category=cat,
            url_template="https://namemc.com/profile/{username}",
            check_url_template="https://api.mojang.com/users/profiles/minecraft/{username}",
            method="JSON API",
            not_found_status=(204, 404),
        ),
        PlatformSpec(
            name="Xbox",
            category=cat,
            url_template="https://xboxgamertag.com/search/{username}",
            method="HTTP + Content",
            not_found_indicators=("gamertag doesn't exist", "not found"),
        ),
        PlatformSpec(
            name="PlayStation",
            category=cat,
            url_template="https://psnprofiles.com/{username}",
            method="HTTP + Content",
            not_found_indicators=("profile not found", "page not found"),
        ),
    ]


GAMING_PLATFORMS: List["PlatformSpec"] = _build_platforms()
