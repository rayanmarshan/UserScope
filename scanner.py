"""
Asynchronous OSINT username scanner for UserScope.
Uses httpx and asyncio with concurrency control and accurate status classification.
"""

import asyncio
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, List, Optional

import httpx

from platforms import PlatformSpec
from utils import DEFAULT_HEADERS, utc_timestamp

STATUS_FOUND = "FOUND"
STATUS_NOT_FOUND = "NOT FOUND"
STATUS_UNKNOWN = "UNKNOWN"


@dataclass
class ScanResult:
    """Result of checking a single platform for a username."""

    platform: str
    category: str
    username: str
    status: str
    profile_url: str
    http_status: Optional[int]
    response_time: float
    method: str
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to a JSON-serializable dictionary."""
        return asdict(self)


@dataclass
class ScanReport:
    """Aggregated report for a completed or cancelled username scan."""

    username: str
    timestamp: str
    total_checked: int
    found_count: int
    not_found_count: int
    unknown_count: int
    duration: float
    results: List[ScanResult]
    cancelled: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert report to a JSON-serializable dictionary."""
        return {
            "username": self.username,
            "timestamp": self.timestamp,
            "total_checked": self.total_checked,
            "found_count": self.found_count,
            "not_found_count": self.not_found_count,
            "unknown_count": self.unknown_count,
            "duration": round(self.duration, 3),
            "cancelled": self.cancelled,
            "results": [r.to_dict() for r in self.results],
        }


def _classify_response(
    spec: PlatformSpec,
    status_code: int,
    body_text: str,
) -> tuple[str, str]:
    """
    Classify an HTTP response into FOUND, NOT FOUND, or UNKNOWN.
    Rate limits, blocks, and server errors are always classified as UNKNOWN.
    """
    if status_code in (429, 500, 502, 503, 504):
        return STATUS_UNKNOWN, f"Server/Rate-limit HTTP {status_code}"

    if status_code in (401, 403):
        return STATUS_UNKNOWN, f"Access restricted (HTTP {status_code})"

    body_lower = body_text.lower()

    for indicator in spec.unknown_indicators:
        if indicator.lower() in body_lower:
            return STATUS_UNKNOWN, "Blocked or verification required"

    if status_code in spec.not_found_status:
        return STATUS_NOT_FOUND, f"HTTP {status_code}"

    for indicator in spec.not_found_indicators:
        if indicator.lower() in body_lower:
            return STATUS_NOT_FOUND, "Profile not found in response"

    if status_code in spec.found_status:
        if spec.found_indicators:
            if any(ind.lower() in body_lower for ind in spec.found_indicators):
                return STATUS_FOUND, f"Verified (HTTP {status_code})"
            return STATUS_UNKNOWN, "Ambiguous response content"
        return STATUS_FOUND, f"HTTP {status_code}"

    return STATUS_UNKNOWN, f"Unhandled HTTP {status_code}"


async def check_platform(
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    spec: PlatformSpec,
    username: str,
    cancel_event: Optional[asyncio.Event] = None,
) -> ScanResult:
    """Check a single platform asynchronously under the concurrency semaphore."""
    profile_url = spec.profile_url(username)
    check_url = spec.check_url(username)

    if cancel_event and cancel_event.is_set():
        return ScanResult(
            platform=spec.name,
            category=spec.category,
            username=username,
            status=STATUS_UNKNOWN,
            profile_url=profile_url,
            http_status=None,
            response_time=0.0,
            method=spec.method,
            note="Scan cancelled",
        )

    async with semaphore:
        start = time.perf_counter()
        try:
            headers = {**DEFAULT_HEADERS, **spec.headers}
            response = await client.get(
                check_url,
                headers=headers,
                follow_redirects=spec.follow_redirects,
            )
            elapsed = time.perf_counter() - start
            status, note = _classify_response(spec, response.status_code, response.text[:16384])
            return ScanResult(
                platform=spec.name,
                category=spec.category,
                username=username,
                status=status,
                profile_url=profile_url,
                http_status=response.status_code,
                response_time=elapsed,
                method=spec.method,
                note=note,
            )
        except httpx.TimeoutException:
            elapsed = time.perf_counter() - start
            return ScanResult(
                platform=spec.name,
                category=spec.category,
                username=username,
                status=STATUS_UNKNOWN,
                profile_url=profile_url,
                http_status=None,
                response_time=elapsed,
                method=spec.method,
                note="Request timed out",
            )
        except httpx.RequestError as exc:
            elapsed = time.perf_counter() - start
            return ScanResult(
                platform=spec.name,
                category=spec.category,
                username=username,
                status=STATUS_UNKNOWN,
                profile_url=profile_url,
                http_status=None,
                response_time=elapsed,
                method=spec.method,
                note=f"Connection error: {type(exc).__name__}",
            )


async def run_scan(
    username: str,
    platforms: List[PlatformSpec],
    max_concurrency: int = 15,
    timeout: float = 10.0,
    on_result: Optional[Callable[[ScanResult], None]] = None,
    cancel_event: Optional[asyncio.Event] = None,
) -> ScanReport:
    """
    Execute a concurrent scan across all provided platforms.
    Calls on_result(result) as each platform finishes.
    """
    start_time = time.perf_counter()
    semaphore = asyncio.Semaphore(max_concurrency)
    results: List[ScanResult] = []
    cancelled = False

    limits = httpx.Limits(
        max_connections=max_concurrency + 5,
        max_keepalive_connections=max_concurrency,
    )

    async with httpx.AsyncClient(timeout=timeout, limits=limits) as client:
        tasks = [
            asyncio.create_task(
                check_platform(client, semaphore, spec, username, cancel_event)
            )
            for spec in platforms
        ]

        try:
            for coro in asyncio.as_completed(tasks):
                if cancel_event and cancel_event.is_set():
                    cancelled = True
                    break
                result = await coro
                results.append(result)
                if on_result:
                    on_result(result)
        except asyncio.CancelledError:
            cancelled = True
        finally:
            if cancelled:
                for task in tasks:
                    if not task.done():
                        task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)

    duration = time.perf_counter() - start_time
    found_count = sum(1 for r in results if r.status == STATUS_FOUND)
    not_found_count = sum(1 for r in results if r.status == STATUS_NOT_FOUND)
    unknown_count = sum(1 for r in results if r.status == STATUS_UNKNOWN)

    return ScanReport(
        username=username,
        timestamp=utc_timestamp(),
        total_checked=len(results),
        found_count=found_count,
        not_found_count=not_found_count,
        unknown_count=unknown_count,
        duration=duration,
        results=results,
        cancelled=cancelled,
    )
