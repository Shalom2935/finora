# QA Report: <WORK-ORDER-ID>

- **Reviewer:** <role/context — must be independent of the implementer>
- **Date:** YYYY-MM-DD
- **Work order / issue:** <link>
- **PR reviewed:** <link, or branch + commit SHA if pre-PR>
- **Verdict:** Pass | Pass with notes | Fail
- **Finding IDs:** use the `QAF-XXXX` prefix registered in
  `docs/requirements/traceability.md`. Do **not** use `QA-XXXX` — that prefix is
  reserved for quality attributes (`docs/product/quality-attributes.md`) and
  reusing it makes a citation like "QA-2" ambiguous.

## Scope of this review

What was checked, and explicitly what was NOT checked (e.g. "security
review is separate — see the security-reviewer report").

## Acceptance-criteria check

| Criterion (from the work order) | Checked how | Result |
|---|---|---|
| <criterion 1> | <command/method used> | Pass / Fail / Not verifiable |

## Findings

| ID | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| QAF-0001 | <blocker/major/minor> | <what's wrong> | <how it was confirmed> | Open |

If there are no findings, state that explicitly rather than leaving the
table empty with no comment.

## Re-verification (fill in after a fix is returned)

| Finding ID | Fix commit/PR | Re-checked how | Result |
|---|---|---|---|
| QAF-0001 | <link> | <method> | Pass / Fail |

## Evidence policy compliance

Confirm this report follows `docs/quality/evidence-policy.md`: reproducible
commands, no secrets, no fabricated results.
