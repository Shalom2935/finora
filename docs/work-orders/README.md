# Work Orders

A work order is the unit of authorized work in Finora: nothing gets
implemented without one. Each work order is a GitHub issue (using
`.github/ISSUE_TEMPLATE/work-order.md`) mirrored here as a file, and a work
branch `wo/<WORK-ORDER-ID>-<slug>` created from `origin/develop`.

## Index

| ID | Title | Status | Issue | File |
|---|---|---|---|---|
| BOOT-001 | Finora governance and Claude Code operating system | In review — three review cycles run, all three reviews **FAIL** in cycle 3; Owner decisions received and Owner-confirmed 2026-08-28; **cycle 4 in progress**; not merge-ready and not push-permitted | [#1](https://github.com/Shalom2935/finora/issues/1) | [`BOOT-001-governance.md`](BOOT-001-governance.md) |
| BOOT-002 | Install the Delivery Controller merge capability | **Not created.** Named as the installing work order by [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md); until it exists and is approved, PR merge stays denied to every agent | — | — |

The `Status` column is the **local execution state**. The GitHub issue is the
authoritative record of a work order's approval status; the file under
`docs/work-orders/` is a convenience mirror carrying a `last synced` date. On
any discrepancy, the issue wins, and the Project Scribe re-syncs the mirror
(`docs/governance/raci.md`).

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

`Draft` → `Approved` → `In progress` → `In review` → `PR open` →
`Merged to develop` → `Released`.

- **`Merged to develop`** — Accountable: Product Owner. Responsible: ACET
  Engineering Lead acting as **Delivery Controller**. Consulted: the three
  independent reviewers. Informed: the Human Owner, who is **deliberately not
  required** for routine integration
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)).
  The capability is installed by **BOOT-002**; until then PR merge is denied to
  every agent and a human performs it.
- **`Released`** — only via a separate release PR to `main`, merged by the
  **Human Owner**, who is both Responsible and Accountable. **No agent may ever
  merge `main`.**
