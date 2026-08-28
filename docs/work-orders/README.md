# Work Orders

A work order is the unit of authorized work in Finora: nothing gets
implemented without one. Each work order is a GitHub issue (using
`.github/ISSUE_TEMPLATE/work-order.md`) mirrored here as a file, and a work
branch `wo/<WORK-ORDER-ID>-<slug>` created from `origin/develop`.

## Index

| ID | Title | Status | Issue | File |
|---|---|---|---|---|
| BOOT-001 | Finora governance and Claude Code operating system | In review — three review cycles run, all three reviews **FAIL** in cycle 3; **cycle 4 in progress**. Branch pushed at checkpoint commit `3193032a252e87b97d9dd531085521265bfb57af`; **draft PR [#2](https://github.com/Shalom2935/finora/pull/2) open to `develop`**. **Not merge-ready** — the merge waits on all required checks and independent reviews passing, then the ACET Delivery Controller performs it | [#1](https://github.com/Shalom2935/finora/issues/1) | [`BOOT-001-governance.md`](BOOT-001-governance.md) |

The `Status` column is the **local execution state**. The GitHub issue is the
authoritative record of a work order's approval status; the file under
`docs/work-orders/` is a convenience mirror carrying a `last synced` date. On
any discrepancy, the issue wins, and the Project Scribe re-syncs the mirror
(`docs/governance/raci.md`).

> **A row was removed from this index on 2026-08-28, and the removal is recorded
> rather than silent.** A placeholder row for **BOOT-002 — "Install the Delivery
> Controller merge capability"** stood here while
> [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)
> deferred that installation. The **Human Owner superseded the deferral the same
> day**: the ACET Delivery Controller is **active now**, so no such work order
> exists, is planned, or is awaited. The history lives in ADR-0004's dated
> superseding section and Status history.

## Creating a new work order

1. The Product Owner drafts the issue using
   [`.github/ISSUE_TEMPLATE/work-order.md`](../../.github/ISSUE_TEMPLATE/work-order.md).
2. Once approved by the Owner, mirror its content into
   `docs/work-orders/<ID>-<slug>.md`, using
   [`WORK-ORDER-TEMPLATE.md`](WORK-ORDER-TEMPLATE.md).
3. Add a row to the index above.
4. The Engineering Lead confirms the Definition of Ready
   (`docs/governance/definition-of-ready.md`) before branching.

## Lifecycle

`Draft` → `Approved` → `In progress` (committing and pushing continuously) →
`PR open` (draft, kept updated) → `In review` (on the PR, re-running after every
fix) → `Merged to develop` → `Released`.

The execution loop, decided by the **Human Owner on 2026-08-28**:

1. **Commit frequently and push the work branch continuously.** No review gates
   a commit, a push, or the creation of a draft PR.
2. **Open a draft PR to `develop` after the first meaningful push** (`Closes
   #N`), and keep its body updated. The PR is a living artifact.
3. **QA, Security and Failure review the PR.** A failed review generates
   findings **assigned to the responsible implementation agents**.
4. Those agents correct, commit and push to the same branch. **The reviews then
   rerun**, and each finding is closed only by the role that filed it.
5. **The ACET Delivery Controller merges into `develop`** once all required
   checks and independent reviews PASS.
6. **`main`** is merged only by the Human Owner, through a production release
   PR.

- **`Merged to develop`** — **Accountable and Responsible: the ACET Delivery
  Controller** (the ACET Engineering Lead acting in that capacity). Consulted:
  the three independent reviewers. Informed: the Human Owner and the Product
  Owner — **the Human Owner is not a gate, and an internal PR must never require
  Owner review or Owner merge**
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), as
  amended 2026-08-28). On PASS the Delivery Controller updates the PR body with
  final evidence, marks the PR ready, merges with the repository-approved merge
  method, verifies that `develop` advanced as expected and that **`main` is
  unchanged**, and reports the completed integration.
- **`Released`** — only via a separate production release PR to `main`, merged
  by the **Human Owner**, who is both Responsible and Accountable. **No agent
  may ever merge `main`** — absolute, and not waivable by any work order.
