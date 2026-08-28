# Finora Operating Model

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:**
Project Scribe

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
    E --> F[Implementers commit frequently, push continuously]
    F --> G[Draft PR to develop after first meaningful push, kept updated]
    G --> H[QA + Security + Failure review the PR]
    H -->|findings to the responsible implementers| F
    H -->|all required checks and reviews PASS| I[ACET Delivery Controller: final evidence, ready, merge]
    I -->|merged to develop; main verified unchanged| J[develop]
    J -->|separate production release PR| K[Human Owner merges to main]
```

**Read the diagram in the right order.** Nothing before step `I` is gated by a
review: implementers commit and push continuously, and the draft PR exists early
precisely so the reviews have a living artifact to review. The one gate is
between `H` and `I`. The Human Owner appears only at `K`.

Every work order is one GitHub issue using
`.github/ISSUE_TEMPLATE/work-order.md` and one file under
`docs/work-orders/`, using `docs/work-orders/WORK-ORDER-TEMPLATE.md`.

## 3. Branch and PR rules

- `main` — production; **only the Human Owner merges here**, via a production
  release PR from `develop`. The Human Owner is both Responsible and
  Accountable. **Agents may never merge `main`** — no delegation, no exception,
  not waivable by any work order.
- `develop` — integration; no direct commits or pushes from any agent. A PR is
  the only route in.
- `wo/<WORK-ORDER-ID>-<slug>` — one branch per work order, created from
  `origin/develop`. **Commit frequently; push continuously.** No review gates a
  commit, a push, or the creation of a draft PR.
- A **draft** pull request to `develop` (`Closes #N`) is opened after the first
  meaningful push and **kept updated** as the work proceeds. It is the artifact
  the reviews are performed against, not a report written at the end.
- No force-push, history rewrite, or destructive cleanup on `main` or
  `develop`.

### The continuous-integration lifecycle (Human Owner, 2026-08-28)

1. Implementers **commit frequently and push the work branch continuously**.
2. After the first meaningful push, a **draft PR to `develop`** is opened or
   updated.
3. **QA, Security and Failure review the PR.** A failed review generates
   findings assigned to the responsible implementation agents.
4. Those agents correct, commit and push again to the same branch. **The reviews
   then rerun.**
5. **`develop` merges after all required checks and independent reviews PASS.**
6. **`main` is merged only by the Human Owner**, through a production release PR.

Recorded as a dated amendment to
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md), whose
§2 push gate this supersedes. **That record's disclosure clauses (§1, §3, §4,
§5) remain fully in force**, and §3 — no host/account-specific operational
detail — now binds at **every** push rather than at one final one.

### Who merges into `develop` (decided 2026-08-28, corrected the same day)

| RACI | Party |
|---|---|
| Accountable | **ACET Delivery Controller** |
| Responsible | **ACET Delivery Controller** (the ACET Engineering Lead acting in that capacity) |
| Consulted | independent QA, Security and Failure reviewers |
| Informed | **Human Owner — informed only, explicitly not a gate**; Product Owner |

Recorded in
[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), closing
`OQ-0008`, and **corrected by the Human Owner later on 2026-08-28**. **PRs
targeting `develop` are internal and must never require Human Owner review or
Human Owner merge.**

**ACET Delivery Controller** is the Engineering Lead acting in that capacity —
not a new agent or account. It is a *delivery* authority: it decides that an
authorized, reviewed work order may be integrated. It decides nothing about
scope, requirements, risk acceptance, or architecture, and it never touches
`main`.

**Active now.** Once all required checks and independent reviews PASS, the
Delivery Controller **must**: (1) update the PR body with final evidence;
(2) mark the PR ready; (3) merge into `develop` using the repository-approved
merge method; (4) verify `develop` advanced to the expected result; (5) verify
`main` remains unchanged; (6) report the completed internal integration. There is
no installing work order to wait for, and a passing internal PR is never left for
a human.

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

QA, security, and failure review run **against the pull request**, from a
role/context independent of the implementer (`docs/quality/` templates).
Findings return to the responsible implementation agent for a fix, which is
committed and pushed to the same branch; the **reviews then rerun** on the
updated PR, and each finding is re-verified by the role that filed it — a
reviewer never silently rewrites the implementation it is assessing, and no
other role closes its findings.

Reviews gate the **merge into `develop`**. They do not gate a commit, a push, or
the creation of a draft PR.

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
