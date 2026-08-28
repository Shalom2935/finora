# Failure Review: <WORK-ORDER-ID>

- **Reviewer:** <role/context — must be independent of the implementer>
- **Date:** YYYY-MM-DD
- **Work order / issue:** <link>
- **PR reviewed:** <link, or branch + commit SHA if pre-PR>
- **Verdict:** No unresolved residual risk | Residual risk accepted | Fail (must return to implementer)
- **Finding IDs:** use the `FR-XXXX` prefix registered in
  `docs/requirements/traceability.md`; enumerate residual risks as `R1`, `R2`, …
  Do not reuse `QA-XXXX` (quality attributes).

## What could make this wrong

Reasoning about assumptions the implementation depends on, and what happens
if each is false. Not a restatement of QA's acceptance-criteria check —
this is about gaps the acceptance criteria didn't anticipate.

| ID | Assumption / failure mode | Concrete scenario | Impact | Status |
|---|---|---|---|---|
| FR-0001 | <assumption that could be wrong> | <inputs/state that break it> | <what actually happens> | Open |

If there are no residual risks found, state that explicitly.

## Hook/config-specific review (when applicable)

For changes to `.claude/settings.json` or `.claude/hooks/`:

- Bypass paths considered (e.g. command substitution, unlisted binaries,
  quoting tricks) and whether they're acknowledged as known limitations.
- Fail-open vs. fail-closed behavior for each new/changed rule, and whether
  that's the intended direction.
- Whether a denial reason is specific enough to be actionable.

## Resolution / acceptance

| Finding ID | Resolution | Accepted by (if residual risk kept) | Recorded where |
|---|---|---|---|
| FR-0001 | Fixed in <commit> / Accepted as residual risk | <Owner/role> | <ADR link> |

An accepted residual risk needs an explicit accepter and an ADR — it cannot
just be left unaddressed in this report.

## Evidence policy compliance

Confirm this report follows `docs/quality/evidence-policy.md`: reproducible
scenarios, no secrets, no fabricated results.
