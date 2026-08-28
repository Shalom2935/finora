# Status: <WORK-ORDER-ID> — <short title>

- **Work order:** <issue link>
- **Branch:** `wo/<ID>-<slug>`
- **PR:** <link, once opened>
- **Phase:** planned | in progress | in review | PR open | merged to develop | released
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
| YYYY-MM-DD | Implementation complete |
| YYYY-MM-DD | QA / security / failure review complete |
| YYYY-MM-DD | Draft PR opened |

## Blockers / open questions

- <link to open question or decision request, or "none">

## Evidence

- Changed-file list: <link to PR diff, or the exact command to reproduce it>
- Validation results: <the exact command, whether it exited 0, and a link to
  the suite/report — not a frozen pass-count numerator>

Only Git artifacts count as evidence here. If the evidence lives in a chat
transcript, it is not evidence yet (`docs/quality/evidence-policy.md`).
