"""Replay a fictional provider with simulated time and no network."""
from search_guard import Reply, SearchGuard


def main():
    now = 0
    calls = []

    def fetch(query):
        calls.append(query)
        return next(replies)

    replies = iter((
        Reply(200, ("Fictional equipment installation posting",)),
        Reply(429, retry_after="240"),
        Reply(200, ("Fictional maintenance posting",)),
    ))
    guard = SearchGuard(fetch, clock=lambda: now, wall_clock=lambda: now)
    for now, query in (
        (0, "installation"),
        (5, "installation"),
        (10, "maintenance"),
        (11, "installation"),
        (189, "maintenance"),
        (249, "maintenance"),
        (250, "maintenance"),
    ):
        out = guard.search(query)
        print(f"t={now:>3}  query={query:<12} mode={out.mode:<12} "
              f"rows={len(out.rows)}  wait={out.retry_in:>3}s  upstream_calls={len(calls)}")


if __name__ == "__main__":
    main()
