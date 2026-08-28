# ADR-0004: Merge authority for `develop` and `main`, and the Delivery Controller role

- **Date:** 2026-08-28
- **Status:** **Accepted** — decided on 2026-08-28; **confirmed by the Human
  Owner (`Shalom2935`) the same day** as the Owner's own decision (see
  [Decision authority: recorded, escalated, and confirmed](#decision-authority-recorded-escalated-and-confirmed)).
  The *installation* of the Delivery Controller role is deferred to **BOOT-002**
  (see [Implementation status](#implementation-status)); the decision itself is
  in force from this record.
- **Decision owner:** **Human Owner (`Shalom2935`)**, confirmed directly on
  2026-08-28, verbatim: "I confirm those are my decision." The **Product Owner
  (ChatGPT Work)** is the **relaying / originating party** — the decision
  reached this repository through the Product Owner on 2026-08-28 and was
  recorded that day under a "PO DECISION" heading. In the decided model the
  Human Owner is **Informed** for `develop` and is both Responsible and
  Accountable for `main`; that is the *content* of the decision and is
  unchanged by this attribution correction.
- **Linked work order / issue:** BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- **Linked evidence:**
  - [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md)
    — **FR-08**, the finding that established the dead end, and its cycle-3
    re-verification (§20.1: "Still correctly escalated, blocking")
  - [`docs/requirements/open-questions.md`](../requirements/open-questions.md)
    — `OQ-0008`, now **Resolved by this record**
  - [`docs/governance/raci.md`](../governance/raci.md) — the row that carried
    the defect
  - Branch `wo/BOOT-001-governance` (uncommitted; no PR exists yet)

## Context

`OQ-0008` recorded a governance dead end found by **FR-08** and carried,
unresolved, through three review cycles:

- `docs/governance/raci.md` had a "Merge PR into `develop`" row with **no `A`
  and no `R`** — every cell read `I`, which violates that document's own legend
  ("A = Accountable … exactly one per row").
- `CLAUDE.md` section 9 forbids **any** agent from merging into `develop`.
- Issue #1 section 5.G deliberately declines `CODEOWNERS`, precisely so the
  Human Owner is not pulled into every internal PR.

Taken together, every work order terminated in a pull request that **nobody was
both authorized and assigned to merge**. That is not a detail to settle later:
it is the terminal step of the entire work-order lifecycle.

The Scribe recorded the question and its plausible answers unranked, and
declined to fill the row in by assumption. The answer arrived on 2026-08-28 via
the Product Owner and is the **Human Owner's**, confirmed directly the same day.

## Decision authority: recorded, escalated, and confirmed

**Added 2026-08-28 as a dated correction; the original Status-history row is
preserved below rather than rewritten.**

`OQ-0008` was addressed to "Owner / Product Owner", and the answer was recorded
on 2026-08-28 under a "PO DECISION" heading — so this record initially named the
**Product Owner** as decision owner. Two roles then did their jobs rather than
resolving the ambiguity by assumption:

- the **Project Scribe** raised the authority delta as a recorded fact and
  explicitly declined to adjudicate it;
- the **Engineering Lead** escalated it.

It was **closed by the Human Owner**, who confirmed directly and verbatim:
**"I confirm those are my decision."**

**Why this is load-bearing and not bookkeeping.** `CLAUDE.md` section 2 places
Owner decisions captured in an approved artifact at **rank 1** of the
source-of-truth hierarchy, above requirements, ADRs, and work orders, and
section 1 reserves material scope, risk, and architecture authority to the
Owner. **The Owner's confirmation is what makes this record's `Accepted` status
legitimate rather than self-certified** — which is precisely the failure mode
**FR-09** was filed against (nine artifacts self-declaring an approval no Owner
artifact supported). The status did not change on the Scribe's judgement that
the decision was sound; it is `Accepted` because the authorized decision owner
said so, on a date, in words that are quoted here.

## Decision

**Merge authority is split by target branch, and a named Delivery Controller
carries the `develop` responsibility.**

### Merge to `develop`

| RACI | Party |
|---|---|
| **Accountable** | **Product Owner** |
| **Responsible** | **ACET Engineering Lead, acting as Delivery Controller** |
| **Consulted** | Independent QA reviewer, Security reviewer, Failure reviewer |
| **Informed** | Human Owner (`Shalom2935`) |

### Merge to `main`

| RACI | Party |
|---|---|
| **Responsible and Accountable** | **Human Owner (`Shalom2935`)** |

### Two rules stated as absolutes in the decision (Owner-confirmed)

1. **Agents may never merge `main`.** No delegation, no exception, no
   Delivery Controller involvement. `main` is merged by the Human Owner, via a
   release PR from `develop`, and by nobody else.
2. **The Human Owner must not be required for routine `develop`
   integration.** Requiring the Owner in the routine path was one of the two
   plausible answers `OQ-0008` recorded; it is the one the decision
   **rejected**. This is why the Delivery Controller exists at all.

### What "Delivery Controller" means

The Delivery Controller is **a named hat worn by the ACET Engineering Lead**,
not a new agent or a new account. Wearing it means:

- being **Responsible** for merging a work order's PR into `develop` once the
  three independent reviewers have been consulted and their verdicts are of
  record;
- doing so **under the Product Owner's accountability** — the Product Owner
  answers for whether integration into `develop` was correct, not the Human
  Owner;
- **never** touching `main`, in any capacity;
- remaining subject to every other prohibition in `CLAUDE.md` section 9
  (no repository administration, no deployment, no force-push, no history
  rewrite).

The Delivery Controller is a *delivery* authority, not a *product* authority:
it decides that an authorized, reviewed work order may be integrated, and
decides nothing about scope, requirements, risk acceptance, or architecture.
Those remain where `CLAUDE.md` section 1 puts them.

## Implementation status

**This decision is recorded and in force; the role is not yet installed.**

- **Installed by BOOT-002.** The mechanism that lets the Delivery Controller
  actually merge — the role definition, the tool grant, the hook allowance, the
  identity check, and the fixtures asserting all of it — is **out of BOOT-001's
  authorized scope** and belongs to a separately approved work order,
  **BOOT-002**.
- **Until BOOT-002 lands, direct PR merge stays denied.** `CLAUDE.md` section 9
  and the local guard continue to deny `gh pr merge` and merge-equivalent API
  calls to every agent, including the Engineering Lead wearing this hat. That
  denial is deliberate and is **not** a defect to be worked around: an
  accountability decision on paper does not confer a capability, and conferring
  it silently in BOOT-001 would be exactly the scope expansion `CLAUDE.md`
  section 9 prohibits.
- **Practical consequence for BOOT-001 itself.** BOOT-001's own PR is still
  merged by a human. This ADR removes the *governance* dead end; it does not
  change who can press the button today.

## Alternatives considered

| Option | Why not chosen |
|---|---|
| The Human Owner merges internal `develop` PRs after all | Explicitly rejected by the decision (Owner-confirmed): "the Owner must not be required for routine `develop` integration." It also re-creates the load that issue #1 section 5.G declined `CODEOWNERS` to avoid. |
| Leave the row unresolved and merge nothing | The status quo through three cycles. It makes the work-order lifecycle non-terminating and was filed as FR-08 for exactly that reason. |
| Give the Engineering Lead both `R` and `A` for `develop` | Not what was decided. Splitting them keeps the reviewer-independence property: the party that plans and coordinates the work is not the party that answers for whether it should have been integrated. |
| Give the Delivery Controller a scoped `main` authority for release PRs | Rejected by the decision itself — "agents may never merge `main`" is stated without qualification, and `CLAUDE.md` section 1 reserves `main` to the Owner as the sole human production authority. |
| Install the Delivery Controller capability inside BOOT-001 | Out of BOOT-001's authorized scope (issue #1 section 7). Deferred to BOOT-002 rather than smuggled in. |

## Consequences

- **Positive:** `OQ-0008` is closed, `docs/governance/raci.md` no longer
  violates its own legend, and the work-order lifecycle terminates. The
  Human Owner is removed from routine integration without being removed from
  production authority.
- **Positive:** the split of `A` (Product Owner) from `R` (Engineering Lead as
  Delivery Controller) means a bad integration has a named accountable party
  who is not the party that performed it.
- **Negative / risk — a documented authority without a mechanism is its own
  failure mode.** Between this record and BOOT-002, `docs/governance/raci.md`
  will name a Responsible party that the tooling denies. That gap is stated
  here and in the RACI itself rather than left for a reader to discover; the
  mitigation is that BOOT-002 is named, not "to be scheduled".
- **Negative / risk:** the Delivery Controller is a hat on an existing role, so
  the Engineering Lead now coordinates a work order *and* is Responsible for
  integrating it. The Consulted reviewers are the control on that, and their
  independence is a prompt-level and human-review control, not a technical one
  ([ADR-0002](ADR-0002-local-enforcement-policy.md) §3 limit 6).
- **Follow-up — BOOT-002:** define the Delivery Controller's tool grant, the
  conditions under which a `develop` merge is permitted (all three verdicts of
  record; no unresolved Blocker/High; work order's acceptance criteria met),
  and the fixtures asserting that `main` remains denied. Amend
  [ADR-0002](ADR-0002-local-enforcement-policy.md) §1 item 4 and §4 explicitly
  when that allowance lands, rather than introducing it silently in code.
- **Follow-up:** `CLAUDE.md` sections 1, 3 and 9 were amended in this same
  change to stop asserting the pre-decision position. Those edits are limited
  to what this decision requires.

## Traceability

- Requirement ID(s): none — this is a governance/process decision, not a
  product requirement.
- Quality attribute ID(s): `QA-0005` (privacy, security, recovery, and
  auditability), as it applies to the repository's change control.
- Work order: BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1);
  installation deferred to **BOOT-002** (not yet created).
- Open questions resolved: `OQ-0008` →
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).
- Findings addressed: `FR-08` (cycle 1, re-verified as correctly escalated in
  cycles 2 and 3). Recording the answer does not close the finding — the
  `failure-reviewer` role closes its own findings.
- Related decisions: [ADR-0002](ADR-0002-local-enforcement-policy.md) (the
  local guard that currently denies the merge this record authorizes in
  principle).
- Superseded ADR (if any): none.

## Status history

| Date | Status | Changed by | Why |
|---|---|---|---|
| 2026-08-28 | **Accepted** | Recorded by the Project Scribe; **decided by the Product Owner** | First external decision received by BOOT-001. Closes `OQ-0008` / FR-08. The Scribe records the decision and does not make it. |
| 2026-08-28 | **Accepted — decision owner corrected to the Human Owner (`Shalom2935`)** | Recorded by the Project Scribe; **confirmed by the Human Owner** | The row above named the Product Owner, because that is how the decision reached the repository. The **Human Owner confirmed directly, verbatim: "I confirm those are my decision."** Decision owner is therefore the **Human Owner**; the Product Owner is the relaying/originating party. **The decision's content is unchanged** — the RACI split, the two absolutes, and the BOOT-002 deferral all stand exactly as recorded. What changed is the attribution, and with it the basis of the `Accepted` status: it now rests on a rank-1 Owner decision (`CLAUDE.md` §2) rather than on a relay, which is what distinguishes it from the FR-09 self-certification failure mode. Previous row preserved, not rewritten. |
