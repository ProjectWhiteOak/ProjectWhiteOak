# Taylor | ProjectWhiteOak

I work in substation construction and build software around problems I’ve seen in the field: safety paperwork, reliable handoffs, and tools that still work when a service goes down.

## Selected projects

| Project | What I built | What I verified |
| --- | --- | --- |
| **CrewGuard** | A mobile-first app for drafting job hazard analyses and other field safety paperwork. It saves drafts and can recover from interrupted device setup. | 251 tests passed in a local regression run; two PostgreSQL integration tests were skipped. Drafts are intended for human review. |
| **CryptoShark** | A paper-trading platform with order limits, a kill switch, and an audit trail for order attempts. | The PaperReady build passed 60 backend safety tests and 23 web app tests. This is paper-trading evidence, not live performance. |
| **RAVEN Research Engine** | A desktop research tool that checks employer career sites, caches recent searches, and backs off when a provider rate-limits requests. | 21 tests passed. A live check reached five of six employer boards, with partial coverage on one. |
| **ARK** | An offline reference library with searchable, source-linked excerpts and a standalone browser version that doesn’t require a model or internet access. | Indexed 23 official references and verified the standalone search and browsing workflow. |

## Demos and code samples

- **[CrewGuard: 60-second walkthrough](crewguard-demo/README.md)** — a fictional-data recreation of the draft, save, reopen, and review workflow.
- **[RAVEN: runnable Python sample](raven-search-sample/README.md)** — a standalone example of caching and respecting rate limits, with fake responses and tests. No accounts, API keys, or network access required.
