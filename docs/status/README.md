# Status

One dated status entry per work order, owned by the Project Scribe. Status
entries are the durable record of what happened — chat transcripts are not
the source of truth until they are written here.

## Index

| Work order | File | Latest status | Date |
|---|---|---|---|
| BOOT-001 | [`BOOT-001-status.md`](BOOT-001-status.md) | **In review / remediation — three cycles complete; cycle 4 in progress. Not merge-ready.** Committed and pushed at checkpoint `3193032a252e87b97d9dd531085521265bfb57af`; **draft PR [#2](https://github.com/Shalom2935/finora/pull/2) open to `develop`**; `develop` and `main` both unchanged at `84b6a42`. All three independent reviews returned **FAIL** in cycle 3, each on a different narrow High (`QA-20`, `SEC-25`, `FR-31`). **Two further Human Owner corrections, 2026-08-28:** (A) the **continuous-integration lifecycle** — commit and push continuously, draft PR early, reviews run **on the PR** and rerun after each fix, **only the merge into `develop` is gated** (supersedes ADR-0005 §2 only; its disclosure clauses §1/§3/§4/§5 stay fully in force); (B) **merge authority** — the **ACET Delivery Controller** is both Accountable and Responsible for `develop`, reviewers Consulted, **Human Owner Informed only and not a gate**, role **active now** (supersedes ADR-0004's split and its BOOT-002 deferral). **`main` unchanged: Human Owner only, and no agent may ever merge it.** Earlier the same day the Owner closed `OQ-0008` (ADR-0004) and `OQ-0011` (ADR-0005) and **decided and acted on** the `OQ-0007` credential boundary — ADR-0003 `Accepted` **for the boundary decision only**, residual risk class **reduced not eliminated**, `OQ-0007` **resolved pending confirmation by the three cycle-4 reviewers** — and authorized one final architecture-remediation cycle (ADR-0002 §6). `OQ-0009` and `OQ-0010` remain unaddressed; `OQ-0012` opened, non-blocking. | 2026-08-28 |

Verdicts are quoted from the reports indexed in
[`docs/quality/README.md`](../quality/README.md); the reports themselves are
their authors' record and are not edited here. Where a report has run for more
than one cycle, the row above carries the **current** cycle's verdict and says
how many cycles have run — an undated verdict lets a superseded one stand in for
the live one.

## Creating a new status entry

1. Copy [`STATUS-TEMPLATE.md`](STATUS-TEMPLATE.md) to `<WORK-ORDER-ID>-status.md`.
2. Update it at each material milestone (branch created, first push, draft PR
   opened, each review cycle, findings routed, merge into `develop`) rather than
   only once at the end.
3. Add/update the row in the index above.

## What belongs in a status entry

- Current phase (planned / in progress and pushing continuously / PR open and
  under review / merged to develop / released).
- The current head commit of the work branch, the PR number, and the current
  SHAs of `develop` and `main` where a merge has happened or is pending.
- **Who merges next**: an internal PR to `develop` is merged by the **ACET
  Delivery Controller** on PASS, never by the Human Owner; only a release PR to
  `main` goes to the Owner.
- What changed since the last update.
- Blockers or open questions, with a link to the relevant decision request.
- Links to the work-order issue, branch, and PR.
- Review verdicts, quoted from the committed reports under `docs/quality/` and
  linked — never "see the completion report in this session's message". Chat
  context is not a Git artifact (QA report finding QA-4).

## What must not go in a status entry

- **A phase or milestone the work-order issue does not define.** Inventing a
  decomposition lets partial completion be argued later (FR-16).
- **A frozen test-count numerator** (`45/45`) as headline evidence. Cite the
  command, whether the suite exits 0, and a link — a count goes stale and may
  not reproduce in another environment (FR-06,
  [`docs/quality/evidence-policy.md`](../quality/evidence-policy.md)).
- **A claim that a review passed, or has not run, that the files under
  `docs/quality/` contradict.** A status entry and a filed report disagreeing
  is itself a source-of-truth conflict under `CLAUDE.md` section 2 (FR-17).
- **A statement of present fact that a later remediation cycle has falsified.**
  Re-read the entry at the end of every cycle and correct what has gone stale;
  keep the superseded rows as dated history rather than deleting them
  (FR-28(c), QA report finding QA-8). "It was true when written" is not a
  defence for a record the Owner reads as current.
