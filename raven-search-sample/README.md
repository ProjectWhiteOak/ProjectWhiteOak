# RAVEN: search that backs off

A standalone, offline adaptation of RAVEN Research Engine's search guard.
It demonstrates a design decision from the full desktop tool: repeat queries
can use a cache, but a provider's rate limit is a reason to stop making
requests, not to switch providers or disguise traffic.

## Run it

From this directory, use Python 3.10 or later. No installation, account,
credentials, or network access is needed.

```sh
python3 demo.py
python3 -m unittest -v
```

The demo uses a fictional provider and a simulated clock. Watch the
`upstream_calls` column: the first lookup makes one request, its repeat makes
none, an HTTP 429 starts a 240-second wait, and the guard serves a fresh cache
hit without asking the provider. A different lookup stays blocked until the
retry window ends. At the boundary, the next explicit lookup is allowed.
An upstream error is reported separately from a successful empty search.

## What to review

- [Policy implementation](search_guard.py): bounded exact-query cache,
  one call per lookup, and an HTTP `Retry-After` delay or date.
- [Deterministic replay](demo.py): canned responses and request count.
- [Behavior tests](test_search_guard.py): no extra requests during cooldown,
  cached reads during cooldown, expiry, capacity, and header fallback.

This sample is intentionally synchronous and keeps its cache in memory.
It does not ship the private tool's live transport, multi-process lock,
disk cache, provider integrations, configuration, or logs.
