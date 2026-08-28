# ADR-0001: Monorepo boundary: apps/client, apps/api, packages/contracts, packages/domain

- **Date:** 2026-08-28 (status corrected 2026-08-28 — see "Status history")
- **Status:** Proposed
- **Decision owner:** Shalom2935 (the boundary is stated by the Owner in issue
  #1 section 2; the Owner has not yet confirmed *this record* of it)
- **Linked work order / issue:** BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- **Linked evidence:** `wo/BOOT-001-governance` branch (uncommitted at the time
  of writing; no PR exists yet)

## Status history

| Date | Status | Changed by | Why |
|---|---|---|---|
| 2026-08-28 | Accepted (as originally written) | Engineering Lead, bootstrap session | Original record. |
| 2026-08-28 | **Proposed** | Project Scribe | Remediates FR-09 in [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md). `docs/decisions/README.md` states that status moves to `Accepted` "once the decision owner confirms it". Independently verifiable at the time of this change: issue #1 has 0 comments, `gh pr list --state all` returns `[]`, and the work branch has never been pushed — so the Owner has had no opportunity to confirm anything, and `CLAUDE.md` section 2 rank 1 requires Owner decisions "captured in an approved GitHub artifact". The *content* below is unchanged and remains defensible (issue #1 section 2 states the boundary); only the self-certified status and the implied Owner confirmation are corrected. |

This entry is added rather than rewritten: per `CLAUDE.md` section 5 and the
Scribe's own prohibitions, a recorded decision is never silently edited.

## Context

BOOT-001 confirms Finora is a single monorepo and names the intended
top-level boundaries, without authorizing any framework, runtime, or
package-manager selection. This ADR records that boundary decision only, so
future work orders have a stable place to implement against without
re-litigating where code lives.

## Decision

Finora's repository is a single monorepo with four intended top-level
boundaries:

- `apps/client` — the user-facing application.
- `apps/api` — the backend/service layer.
- `packages/contracts` — shared API/data contracts between client and API.
- `packages/domain` — shared domain logic/types.

None of these directories are created by this ADR or by BOOT-001. This
records the *boundary*, not a scaffold.

## Alternatives considered

| Option | Why not chosen |
|---|---|
| Multiple separate repositories (polyrepo) | Not proposed by the Owner; a monorepo was explicitly confirmed in BOOT-001, so this wasn't evaluated as a live alternative. |
| A single undivided app without contracts/domain packages | Would blur the client/API boundary and make shared type/contract drift more likely; the Owner's stated boundary already separates these concerns. |

## Consequences

- **Positive:** Future work orders that create `apps/client`, `apps/api`,
  `packages/contracts`, or `packages/domain` have a settled location to
  target instead of re-deciding structure.
- **Negative / risk:** None of the technology inside these boundaries
  (framework, database, cloud provider, auth provider, package manager,
  runtime version, sync mechanism, deployment topology) is decided yet;
  treating this ADR as authorizing any of that would be scope creep.
- **Follow-up:** Each of the technology choices listed above needs its own
  explicit work order and ADR before implementation begins in that area.
- **Follow-up:** This ADR moves from `Proposed` to `Accepted` in a dated
  follow-up Scribe entry once the Owner actually merges BOOT-001 (or
  otherwise confirms it in an approved GitHub artifact). Until then, no agent
  may cite it as a rank-1 Owner decision under `CLAUDE.md` section 2.

## Traceability

- Requirement ID(s): see `docs/requirements/product-requirements.md`
  (product-boundary context).
- Quality attribute ID(s): N/A (structural decision, not a quality
  attribute).
- Superseded ADR (if any): none.
