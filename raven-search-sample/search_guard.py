"""A bounded search policy. All I/O lives in the caller-supplied transport."""
from collections import OrderedDict
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
import math
import re
import time
from typing import Callable


@dataclass(frozen=True)
class Reply:
    status: int
    rows: tuple[str, ...] = ()
    retry_after: str | None = None


@dataclass(frozen=True)
class Outcome:
    mode: str
    rows: tuple[str, ...] = ()
    retry_in: int = 0


def retry_seconds(value: str | None, wall_now: float, minimum: int) -> int:
    """Parse seconds or an HTTP date; never shorten a valid server delay."""
    if value is None:
        return minimum
    try:
        if re.fullmatch(r"[0-9]+", value.strip()):
            delay = int(value)
        else:
            when = parsedate_to_datetime(value)
            if when.tzinfo is None:
                return minimum
            delay = math.ceil(when.timestamp() - wall_now)
        return max(minimum, delay)
    except (ValueError, TypeError, OverflowError, OSError):
        return minimum


class SearchGuard:
    """One provider, one process, synchronous calls; no automatic retry."""

    def __init__(
        self,
        fetch: Callable[[str], Reply],
        *,
        clock: Callable[[], float] = time.monotonic,
        wall_clock: Callable[[], float] = time.time,
        ttl: int = 900,
        minimum_wait: int = 180,
        capacity: int = 128,
    ):
        if min(ttl, minimum_wait, capacity) < 1:
            raise ValueError("ttl, minimum_wait and capacity must be positive")
        self.fetch, self.clock, self.wall_clock = fetch, clock, wall_clock
        self.ttl, self.minimum_wait, self.capacity = ttl, minimum_wait, capacity
        self.cache: OrderedDict[str, tuple[float, tuple[str, ...]]] = OrderedDict()
        self.blocked_until: float | int = -math.inf

    def search(self, query: str) -> Outcome:
        query = query.strip()
        if not query:
            raise ValueError("query must not be empty")
        now = math.floor(self.clock())
        if query in self.cache:
            expires, rows = self.cache[query]
            if expires > now:
                self.cache.move_to_end(query)
                return Outcome("cache", rows)
            del self.cache[query]
        if now < self.blocked_until:
            return Outcome("cooldown", retry_in=math.ceil(self.blocked_until - now))

        reply = self.fetch(query)
        now = math.ceil(self.clock())
        if reply.status == 429:
            delay = retry_seconds(reply.retry_after, self.wall_clock(), self.minimum_wait)
            # Store a whole-second deadline without rounding the wait down.
            self.blocked_until = now + delay
            return Outcome("rate_limited", retry_in=delay)
        if reply.status != 200:
            return Outcome("upstream_error")
        if reply.rows:
            self.cache[query] = (now + self.ttl, reply.rows)
            if len(self.cache) > self.capacity:
                self.cache.popitem(last=False)
        return Outcome("fresh", reply.rows)
