# Status: <WORK-ORDER-ID> — <short title>

- **Work order:** <issue link>
- **Branch:** `wo/<ID>-<slug>` — current head commit `<sha>`
- **PR:** <link, opened as a draft after the first meaningful push and kept updated>
- **Phase:** planned | in progress (pushing continuously) | PR open, under review | merged to develop | released
- **Merge-ready:** yes/no — the single gate is that all required checks and independent reviews PASS
- **Who merges next:** ACET Delivery Controller (internal PR to `develop`) — **never the Human Owner**; only a release PR to `main` goes to the Owner, and **no agent may ever merge `main`**
- **`develop` / `main` SHAs:** `<sha>` / `<sha>` (state whether either changed)
- **Last updated:** YYYY-MM-DD by <role>

## Summary

One or two sentences: what this work order is delivering and where it
stands right now.

## Review verdicts

| Report | Role | Verdict | Findings |
|---|---|---|---|
| <link to the committed report under `docs/quality/`> | qa-engineer / security-reviewer / failure-reviewer | <verdict, quoted> | <count> |

Quote the verdict from the committed report and link it. Do not summarize a
review from memory, and do not record a review as "not run" once its report
exists.

## Timeline

| Date | Event |
|---|---|
| YYYY-MM-DD | Work order approved |
| YYYY-MM-DD | Branch created |
| YYYY-MM-DD | First meaningful push |
| YYYY-MM-DD | Draft PR opened to `develop` |
| YYYY-MM-DD | Review cycle N — QA / security / failure verdicts; findings routed to implementers |
| YYYY-MM-DD | Fixes pushed; reviews rerun |
| YYYY-MM-DD | All checks and reviews PASS; ACET Delivery Controller merged into `develop`; `main` verified unchanged |

## Blockers / open questions

- <link to open question or decision request, or "none">

## Evidence

- Changed-file list: <link to PR diff, or the exact command to reproduce it>
- Validation results: <the exact command, whether it exited 0, and a link to
  the suite/report — not a frozen pass-count numerator>

Only Git artifacts count as evidence here. If the evidence lives in a chat
transcript, it is not evidence yet (`docs/quality/evidence-policy.md`).
