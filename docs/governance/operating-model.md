# Finora Operating Model

**Status:** Draft — pending BOOT-001 merge (proposed as part of BOOT-001; in
force once the Owner merges BOOT-001) · **Owner of this document:** Project
Scribe

This is the process detail behind `docs/governance/team-charter.md`: how a
work order actually moves from an owner intent to a merged change.

## 1. Source-of-truth hierarchy

1. Owner decisions captured in an approved GitHub artifact.
2. Approved product requirements and architecture decision records.
3. An approved GitHub work order.
4. Implementation and verification evidence in commits and pull requests.

If two sources conflict, work stops and a decision request is opened
(`docs/governance/escalation-policy.md`). No agent resolves a material
ambiguity by assumption.

## 2. Work-order lifecycle

```mermaid
flowchart LR
    A[Owner intent] --> B[Product Owner drafts work order]
    B --> C[Work order issue approved]
    C --> D[Engineering Lead reads work order + CLAUDE.md]
    D --> E[Branch wo/ID-slug from origin/develop]
    E --> F[Implementer(s) make authorized changes]
    F --> G[QA + Security + Failure review]
    G -->|findings| F
    G -->|clean| H[Draft PR to develop, Closes #N]
    H --> I[Reviewers consulted; Delivery Controller merges, Product Owner accountable]
    I -->|merged to develop| J[develop]
    J -->|separate release PR| K[Human Owner merges to main]
```

Every work order is one GitHub issue using
`.github/ISSUE_TEMPLATE/work-order.md` and one file under
`docs/work-orders/`, using `docs/work-orders/WORK-ORDER-TEMPLATE.md`.

## 3. Branch and PR rules

- `main` — production; **only the Human Owner merges here**, via a release PR
  from `develop`. The Human Owner is both Responsible and Accountable.
  **Agents may never merge `main`** — no delegation, no exception.
- `develop` — integration; no direct commits or pushes from any agent. A PR is
  the only route in.
- `wo/<WORK-ORDER-ID>-<slug>` — one branch per work order, created from
  `origin/develop`.
- Internal work ends in a **draft** pull request to `develop` referencing
  `Closes #N`.
- No force-push, history rewrite, or destructive cleanup on `main` or
  `develop`.

### Who merges into `develop` (decided 2026-08-28)

| RACI | Party |
|---|---|
| Accountable | **Product Owner** |
| Responsible | **ACET Engineering Lead acting as Delivery Controller** |
| Consulted | independent QA, Security and Failure reviewers |
| Informed | Human Owner |

Recorded in
[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md),
closing `OQ-0008`. **Decided by the Human Owner** — relayed by the Product Owner
on 2026-08-28 and confirmed by the Owner the same day. The stated intent is that
**the Human Owner must not be required for routine `develop` integration**.

**Delivery Controller** is a named hat worn by the Engineering Lead, not a new
agent or account. It is a *delivery* authority: it decides that an authorized,
reviewed work order may be integrated. It decides nothing about scope,
requirements, risk acceptance, or architecture, and it never touches `main`.

**Installed by BOOT-002; denied until then.** `CLAUDE.md` section 9 and the
local guard continue to deny PR merge to every agent, so between now and
BOOT-002 a `develop` merge is still performed by a human. A documented
accountability is not a granted capability.

### What actually protects `main` and `develop`

Stated here because the distinction is load-bearing and has been mis-read:

- **`main` and `develop` are `protected: true` on GitHub, enforced
  server-side.** That is the real boundary. It is outside this repository's
  content and no work branch can change it.
- **The local hook is client-side defence-in-depth and is bypassable.** It runs
  in the same trust domain as the agent it guards. It catches mistakes early and
  explains them; it guarantees nothing.

See [ADR-0002](../decisions/ADR-0002-local-enforcement-policy.md) §0 for the
full statement, and
[ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) for the one
condition under which the server-side layer is *not* independent of the local
one.

## 4. Review protocol

QA, security, and failure review run **after** implementation is complete,
from a role/context independent of the implementer (`docs/quality/`
templates). Findings return to an implementer for a fix, then are
re-verified by the same reviewer role — a reviewer never silently rewrites
the implementation it is assessing.

## 5. Decision and status recording

The Project Scribe records every material decision as an ADR
(`docs/decisions/`) and every work order's progress as a status entry
(`docs/status/`), each with date, owner, rationale, and linked evidence.
Nothing is "decided" until it is in Git and reviewed.

## 6. Escalation

See `docs/governance/escalation-policy.md` for concrete thresholds. In
short: anything touching `main`, production, CI/deployment, repository
administration, or unresolved scope/cost/privacy/risk stops and escalates
instead of proceeding.

## 7. Definition of Ready / Done

See `docs/governance/definition-of-ready.md` and
`docs/governance/definition-of-done.md` for the checklists a work order
must satisfy before it starts and before it is reported complete.
