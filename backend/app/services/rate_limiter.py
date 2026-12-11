"""Public traffic protection for shared Gemini API credentials."""

import asyncio
from collections import deque
from contextlib import asynccontextmanager
import time
from typing import AsyncIterator
from app.services.providers.base import ProviderQuotaError


class GeminiTrafficGuard:
    """Enforces sliding-window rate limits and bounded concurrency for live Gemini calls."""

    def __init__(
        self,
        max_concurrent: int = 3,
        max_requests: int = 20,
        window_seconds: int = 60,
    ) -> None:
        self.max_concurrent = max(max_concurrent, 1)
        self.max_requests = max(max_requests, 1)
        self.window_seconds = max(window_seconds, 1)
        self._semaphore = asyncio.Semaphore(self.max_concurrent)
        self._timestamps: deque[float] = deque()
        self._lock = asyncio.Lock()

    async def _check_and_record_rate(self) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        async with self._lock:
            while self._timestamps and self._timestamps[0] <= cutoff:
                self._timestamps.popleft()

            if len(self._timestamps) >= self.max_requests:
                raise ProviderQuotaError(
                    "Live AI rate limit reached for shared Gemini capacity. "
                    "Please wait a moment or use Mock Analysis."
                )

            self._timestamps.append(now)

    @asynccontextmanager
    async def limit(self) -> AsyncIterator[None]:
        """Acquire a concurrency slot and verify rate limit before calling Gemini."""
        try:
            await asyncio.wait_for(self._semaphore.acquire(), timeout=0.25)
        except (asyncio.TimeoutError, TimeoutError) as exc:
            raise ProviderQuotaError(
                "Live AI is currently busy handling other requests. "
                "Please try again shortly or use Mock Analysis."
            ) from exc

        try:
            await self._check_and_record_rate()
            yield
        finally:
            self._semaphore.release()


_guards_by_config: dict[tuple[int, int, int], GeminiTrafficGuard] = {}


def get_gemini_traffic_guard(
    max_concurrent: int,
    max_requests: int,
    window_seconds: int,
) -> GeminiTrafficGuard:
    """Return a shared GeminiTrafficGuard instance for the given limits."""
    key = (max_concurrent, max_requests, window_seconds)
    guard = _guards_by_config.get(key)
    if guard is None:
        guard = GeminiTrafficGuard(
            max_concurrent=max_concurrent,
            max_requests=max_requests,
            window_seconds=window_seconds,
        )
        _guards_by_config[key] = guard
    return guard
