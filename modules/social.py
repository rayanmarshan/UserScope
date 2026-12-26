"""
Social Media platform specifications for UserScope.
"""

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from platforms import PlatformSpec


def _build_platforms() -> List["PlatformSpec"]:
    from platforms import PlatformSpec

    cat = "Social Media"
    return [
        PlatformSpec(
            name="Instagram",
            category=cat,
            url_template="https://www.instagram.com/{username}/",
            method="HTTP + Content",
            not_found_indicators=(
                "sorry, this page isn't available",
                "page isn't available",
            ),
            unknown_indicators=(
                "login",
                "accounts/login",
                "just a moment...",
            ),
        ),
        PlatformSpec(
            name="Facebook",
            category=cat,
            url_template="https://www.facebook.com/{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "this content isn't available",
                "page isn't available",
                "this page isn't available",
            ),
        ),
        PlatformSpec(
            name="TikTok",
            category=cat,
            url_template="https://www.tiktok.com/@{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "couldn't find this account",
                "user not found",
            ),
        ),
        PlatformSpec(
            name="X (Twitter)",
            category=cat,
            url_template="https://x.com/{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "this account doesn't exist",
                "account suspended",
            ),
        ),
        PlatformSpec(
            name="Snapchat",
            category=cat,
            url_template="https://www.snapchat.com/add/{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "sorry, we couldn't find",
                "page not found",
            ),
        ),
        PlatformSpec(
            name="Reddit",
            category=cat,
            url_template="https://www.reddit.com/user/{username}/",
            check_url_template="https://www.reddit.com/user/{username}/about.json",
            method="JSON API",
            not_found_status=(404,),
            not_found_indicators=('"error": 404', '"message": "not found"'),
        ),
        PlatformSpec(
            name="Pinterest",
            category=cat,
            url_template="https://www.pinterest.com/{username}/",
            method="HTTP + Content",
            not_found_indicators=(
                "user not found",
                "we couldn't find that page",
            ),
        ),
        PlatformSpec(
            name="Tumblr",
            category=cat,
            url_template="https://{username}.tumblr.com/",
            method="HTTP Status",
        ),
        PlatformSpec(
            name="Threads",
            category=cat,
            url_template="https://www.threads.net/@{username}",
            method="HTTP + Content",
            not_found_indicators=(
                "sorry, this page isn't available",
                "page isn't available",
            ),
        ),
        PlatformSpec(
            name="Telegram",
            category=cat,
            url_template="https://t.me/{username}",
            method="HTTP + Content",
            found_indicators=("tgme_page_title",),
            not_found_indicators=("if you have telegram, you can contact",),
        ),
        PlatformSpec(
            name="Discord",
            category=cat,
            url_template="https://discord.com/users/{username}",
            method="HTTP Status",
        ),
    ]


SOCIAL_PLATFORMS: List["PlatformSpec"] = _build_platforms()
