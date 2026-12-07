import math
import time
from collections import deque

WINDOW = 60.0
MAX_CLIENTS = 10_000


class FailureLimiter:
    """Counts events per client in a sliding window, in this process only."""

    def __init__(self, limit: int, window: float = WINDOW):
        self.limit, self.window = limit, window
        self._events: dict[str, deque[float]] = {}

    def _recent(self, client: str, now: float) -> deque[float]:
        events = self._events.get(client)
        if events is None:
            return deque()
        while events and events[0] <= now - self.window:
            events.popleft()
        if not events:
            del self._events[client]
        return events

    def retry_after(self, client: str) -> int | None:
        # seconds until the client may try again, or None while it is under the limit
        if self.limit <= 0:
            return None
        now = time.monotonic()
        events = self._recent(client, now)
        if len(events) < self.limit:
            return None
        return max(1, math.ceil(events[0] + self.window - now))

    def record(self, client: str) -> None:
        if self.limit <= 0:
            return
        now = time.monotonic()
        if len(self._events) >= MAX_CLIENTS and client not in self._events:
            for other in list(self._events):
                self._recent(other, now)
            if len(self._events) >= MAX_CLIENTS:
                # a flood from many addresses: drop the oldest entry rather than grow
                del self._events[next(iter(self._events))]
        self._events.setdefault(client, deque()).append(now)

    def hit(self, client: str) -> int | None:
        # records an event and returns retry_after, for limits that count every call
        wait = self.retry_after(client)
        if wait is None:
            self.record(client)
        return wait


def client_ip(request) -> str:
    return request.client.host if request.client else "unknown"
