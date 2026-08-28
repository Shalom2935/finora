# Architecture

Finora's architecture is recorded as decisions (ADRs), not as scaffolded
code. This page indexes what is actually decided; everything else is
explicitly open.

## Proposed (nothing about the *application* architecture is Accepted yet)

- **Repository shape:** single monorepo. See
  [ADR-0001](../decisions/ADR-0001-monorepo-boundary.md) for the intended
  `apps/client`, `apps/api`, `packages/contracts`, `packages/domain`
  boundary. **Status: `Proposed`** — the boundary is stated by the Owner in
  issue #1 section 2, but the ADR recording it has not been confirmed in an
  approved GitHub artifact (FR-09). It becomes `Accepted` when the Owner
  merges BOOT-001.

Governance decisions are recorded in the same place:

- [ADR-0002](../decisions/ADR-0002-local-enforcement-policy.md) — local
  enforcement policy. **§0 states the distinction that governs every security
  claim in this repository:** `main` and `develop` are `protected: true`
  server-side and that is the real boundary; the local hook is client-side,
  in-repo and bypassable, and is never a security boundary. **§6** records the
  move to a fail-closed command allowlist with explicit argv grammars.
- [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) — a
  repository-security risk decided and acted on by the **Human Owner** on
  2026-08-28 (relayed by the Product Owner, Owner-confirmed the same day).
  **Accepted for the credential-boundary decision only**; the **residual risk
  class is reduced, not eliminated**, and `OQ-0007` is **resolved pending
  confirmation by the three independent cycle-4 reviewers**.
- [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) —
  **Accepted, amended 2026-08-28**: merge authority for `develop` and `main`.
  The **ACET Delivery Controller** is both Accountable and Responsible for
  `develop` and is **active now**; the Human Owner is Informed only. **`main` is
  the Human Owner's alone, and no agent may ever merge it.**
- [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) —
  **Accepted**: Finora stays public; what may and may not be published. **§2's
  push gate was superseded 2026-08-28** by the continuous-integration lifecycle;
  **§1, §3, §4 and §5 remain fully in force**.

## Explicitly open (not decided by BOOT-001 or any ADR yet)

- Frontend framework / UI stack.
- Backend framework / runtime.
- Database and data-persistence approach.
- Cloud provider / hosting.
- Authentication provider/approach.
- Package manager and monorepo tooling (workspaces, build orchestration).
- Runtime versions.
- Synchronization / offline-consistency mechanism.
- Deployment topology.

Each of these requires its own explicit work order and ADR before
implementation begins. No implementer should infer a choice from an
example, a dependency left over from experimentation, or a default in a
generator — see `docs/governance/definition-of-ready.md`.

## How to propose an architecture decision

1. Confirm the deciding work order actually authorizes this specific
   choice (`docs/governance/definition-of-ready.md`).
2. `solution-architect` drafts the ADR from
   `docs/decisions/ADR-TEMPLATE.md`.
3. `project-scribe` records it once accepted; this page's "Decided" list is
   updated in the same change.
