# ADR-0004: Merge authority for `develop` and `main`, and the Delivery Controller role

- **Date:** 2026-08-28 (original record) · **amended 2026-08-28** by a
  superseding Owner correction — see
  [Superseding amendment — 2026-08-28](#superseding-amendment--2026-08-28-the-delivery-controller-merges-develop-now).
- **Status:** **Accepted, and amended 2026-08-28.** Decided on 2026-08-28 and
  **confirmed by the Human Owner (`Shalom2935`) the same day** as the Owner's own
  decision (see
  [Decision authority: recorded, escalated, and confirmed](#decision-authority-recorded-escalated-and-confirmed)).
  **Two parts of the original record were superseded later the same day by the
  Human Owner** — the `develop` RACI split and the deferral of the role's
  installation. **The Delivery Controller is active now**, and merges `develop`
  gated only on the required checks and independent reviews passing. The
  superseded text is preserved below, marked as superseded, and was not
  rewritten.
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
  - Branch `wo/BOOT-001-governance`, checkpoint commit
    `3193032a252e87b97d9dd531085521265bfb57af`, pushed; draft PR
    [#2](https://github.com/Shalom2935/finora/pull/2) open to `develop`
    (evidence for the amendment below)

## Superseding amendment — 2026-08-28: the Delivery Controller merges `develop` now

**Added 2026-08-28 as a dated superseding section. Nothing below it was
rewritten; the superseded passages are marked in place and kept as history.**

**Source of the correction.** The **Human Owner (`Shalom2935`)**, directly in
session on 2026-08-28, after the original record above was written. Recorded by
the Project Scribe, who did not make it.

**What it supersedes.** Two parts of the original decision, and only those two:

1. the `develop` RACI split — **Accountable = Product Owner, Responsible =
   Engineering Lead as Delivery Controller**;
2. the deferral of the role's *installation* to **BOOT-002**, and the
   consequence drawn from it that "until BOOT-002 lands, direct PR merge stays
   denied" and "BOOT-001's own PR is still merged by a human".

**What it does not touch.** The two absolutes stand exactly as recorded and are
strengthened rather than weakened by this correction:

- **Agents may never merge `main`.** No delegation, no exception, no Delivery
  Controller involvement, not even with a work order. Unchanged, unwaivable.
- **The Human Owner must not be required for routine `develop` integration.**
  The correction makes this operational rather than aspirational.

### The corrected decision

**Pull requests targeting `develop` are internal. They must never require Human
Owner review or Human Owner merge.**

| RACI for a merge into `develop` | Party |
|---|---|
| **Accountable** | **ACET Delivery Controller** (the ACET Engineering Lead acting in that capacity) |
| **Responsible** | **ACET Delivery Controller** — the same party performs it |
| **Consulted** | Independent QA reviewer, Security reviewer, Failure reviewer |
| **Informed** | **Human Owner (`Shalom2935`) — informed only; explicitly not a gate.** The Product Owner is likewise Informed for the integration act. |

The `main` row is unchanged: **Responsible and Accountable = Human Owner
(`Shalom2935`)**, via a production release PR from `develop`, and **no agent may
ever merge `main`**.

### The Delivery Controller's obligation once reviews and checks PASS

After all applicable independent reviews and required checks **PASS**, the
Delivery Controller **must**, in order:

1. update the PR body with the final evidence;
2. mark the PR ready for review;
3. merge it into `develop` using the repository-approved merge method;
4. verify that `develop` advanced to the expected result;
5. verify that `main` remains unchanged;
6. report the completed internal integration.

This is an obligation, not a permission: a reviewed, passing internal PR left
sitting for a human is the dead end `OQ-0008` / FR-08 was filed against.

### The single gate

The merge is gated on **reviews and checks passing** — nothing else. It is not
gated on a human, not on BOOT-002, and not on any further authorization. The
Delivery Controller is **active now**.

### Why `A` and `R` are now the same party

The original record split them deliberately, so that "the party that plans and
coordinates the work is not the party that answers for whether it should have
been integrated". The Owner's correction collapses the split for `develop` on
purpose: an internal integration whose accountability sits with a role that is
not in the loop is exactly what produced a PR nobody would merge. The control
that remains is unchanged and is the one the correction leans on — **the three
independent reviewers are Consulted, and their PASS is the gate.** The
accountability that was moved is *delivery* accountability for an internal
branch; **product** and **production** accountability are untouched and still sit
with the Product Owner and the Human Owner respectively (`CLAUDE.md` §1).

### Consequences of this amendment

- **Positive:** the work-order lifecycle now terminates in fact, not only on
  paper. A recorded authority and a granted capability are the same thing here,
  which removes the "documented authority without a mechanism" risk the original
  record listed as its own main negative.
- **Positive:** the Human Owner's attention is reserved for production. The
  Owner reviews and merges **release PRs from `develop` to `main`**, and nothing
  else in the routine path.
- **Negative / risk:** `A` and `R` for `develop` are now the same role, so the
  reviewer independence is the only remaining control on an internal
  integration. That is why the Consulted reviewers' PASS is stated as the gate,
  and why the six-step obligation above requires the Delivery Controller to
  verify **and report** the resulting state of both `develop` and `main`.
- **Negative / risk:** the local guard must be changed to match, or the
  documented obligation is unperformable. That change is the
  `platform-engineer`'s, is concurrent with this record, and is subject to the
  same independent re-review as everything else. **The guard's `main` denial is
  not in scope for that change and stays absolute.**

### Traceability for this amendment

- Supersedes: the `develop` RACI split and the BOOT-002 installation deferral in
  this record's own `Decision` and `Implementation status` sections, both marked
  in place below.
- Also amends: [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §2 is
  superseded by the **continuous-integration lifecycle** correction recorded the
  same day — see that record's own dated amendment. ADR-0005's disclosure
  clauses (§1, §3, §4, §5) remain fully in force.
- Evidence: draft PR [#2](https://github.com/Shalom2935/finora/pull/2) to
  `develop`; checkpoint commit
  `3193032a252e87b97d9dd531085521265bfb57af` on `wo/BOOT-001-governance`.
- Consequential edits: `CLAUDE.md` §1/§3/§4/§9,
  [`raci.md`](../governance/raci.md),
  [`operating-model.md`](../governance/operating-model.md),
  [`team-charter.md`](../governance/team-charter.md),
  [`escalation-policy.md`](../governance/escalation-policy.md),
  [`definition-of-done.md`](../governance/definition-of-done.md),
  [`docs/work-orders/README.md`](../work-orders/README.md),
  [`WORK-ORDER-TEMPLATE.md`](../work-orders/WORK-ORDER-TEMPLATE.md),
  [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md),
  [`open-questions.md`](../requirements/open-questions.md) (`OQ-0008`
  re-decided), [`traceability.md`](../requirements/traceability.md),
  [`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md), and the root
  `README.md`.

---

**Everything below this line is the record as originally written on 2026-08-28,
kept as history. Where the amendment above supersedes a passage, the passage
says so in place.**

## Context

`OQ-0008` recorded a governance dead end found by **FR-08** and carried,
unresolved, through three review cycles:

- `docs/governance/raci.md` had a "Merge PR into `develop`" row with **no `A`
  and no `R`** — every cell read `I`, which violates that document's own legend
  ("A = Accountable … exactly one per row").
- `CLAUDE.md` section 9 forbade **any** agent from merging into `develop` (true
  when this record was written; removed by the 2026-08-28 amendment, which
  leaves the `main` prohibition absolute).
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

### Merge to `develop` — **SUPERSEDED 2026-08-28**

> **Superseded by the Human Owner on 2026-08-28.** The split below is no longer
> the decision; see
> [Superseding amendment — 2026-08-28](#superseding-amendment--2026-08-28-the-delivery-controller-merges-develop-now),
> where the **ACET Delivery Controller is both Accountable and Responsible**,
> the reviewers are Consulted, and the **Human Owner is Informed only**. The
> table is kept as filed because the reasoning it was decided against is part of
> the audit trail.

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
- ~~doing so **under the Product Owner's accountability** — the Product Owner
  answers for whether integration into `develop` was correct, not the Human
  Owner~~ — **superseded 2026-08-28: the Delivery Controller is now itself
  Accountable as well as Responsible for a `develop` merge**;
- **never** touching `main`, in any capacity;
- remaining subject to every other prohibition in `CLAUDE.md` section 9
  (no repository administration, no deployment, no force-push, no history
  rewrite).

The Delivery Controller is a *delivery* authority, not a *product* authority:
it decides that an authorized, reviewed work order may be integrated, and
decides nothing about scope, requirements, risk acceptance, or architecture.
Those remain where `CLAUDE.md` section 1 puts them.

## Implementation status — **SUPERSEDED IN FULL 2026-08-28**

> **Superseded by the Human Owner on 2026-08-28.** This entire section is
> history. **The Delivery Controller is active now**; there is no BOOT-002 gate,
> no waiting period, and no human in the routine `develop` path. The current
> statement is
> [Superseding amendment — 2026-08-28](#superseding-amendment--2026-08-28-the-delivery-controller-merges-develop-now).
> Do not cite anything in this section as current. It is preserved, unrewritten,
> because the deferral was a real decision that a later Owner correction
> reversed, and the reversal is only legible next to it.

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
| Give the Engineering Lead both `R` and `A` for `develop` | ~~Not what was decided. Splitting them keeps the reviewer-independence property: the party that plans and coordinates the work is not the party that answers for whether it should have been integrated.~~ **Superseded 2026-08-28 — this is now what is decided.** The Human Owner collapsed the split for `develop`; the reviewers' PASS is the control that remains. See the amendment. |
| Give the Delivery Controller a scoped `main` authority for release PRs | Rejected by the decision itself — "agents may never merge `main`" is stated without qualification, and `CLAUDE.md` section 1 reserves `main` to the Owner as the sole human production authority. **Still rejected after the 2026-08-28 amendment, which strengthens rather than touches this absolute.** |
| Install the Delivery Controller capability inside BOOT-001 | ~~Out of BOOT-001's authorized scope (issue #1 section 7). Deferred to BOOT-002 rather than smuggled in.~~ **Superseded 2026-08-28: the Human Owner activated the Delivery Controller directly.** The capability is no longer deferred, and it was not smuggled in — it was granted by a rank-1 Owner decision (`CLAUDE.md` §2), recorded here on the date it was made. |

## Consequences

- **Positive:** `OQ-0008` is closed, `docs/governance/raci.md` no longer
  violates its own legend, and the work-order lifecycle terminates. The
  Human Owner is removed from routine integration without being removed from
  production authority.
- ~~**Positive:** the split of `A` (Product Owner) from `R` (Engineering Lead as
  Delivery Controller) means a bad integration has a named accountable party
  who is not the party that performed it.~~ **Superseded 2026-08-28** — `A` and
  `R` for `develop` are now the same party, and the reviewers' PASS is the
  control (see the amendment's own Consequences).
- ~~**Negative / risk — a documented authority without a mechanism is its own
  failure mode.** Between this record and BOOT-002, `docs/governance/raci.md`
  will name a Responsible party that the tooling denies. That gap is stated
  here and in the RACI itself rather than left for a reader to discover; the
  mitigation is that BOOT-002 is named, not "to be scheduled".~~ **Superseded
  2026-08-28 — this risk was realised and then removed at source.** The gap it
  described is what the Owner's correction closed: the authority and the
  capability now land together.
- **Negative / risk:** the Delivery Controller is a hat on an existing role, so
  the Engineering Lead now coordinates a work order *and* is Responsible for
  integrating it. The Consulted reviewers are the control on that, and their
  independence is a prompt-level and human-review control, not a technical one
  ([ADR-0002](ADR-0002-local-enforcement-policy.md) §3 limit 6).
- ~~**Follow-up — BOOT-002:** define the Delivery Controller's tool grant …~~
  **Superseded 2026-08-28.** The follow-up is no longer a future work order; it
  is the concurrent guard change the amendment names. What the follow-up asked
  for still applies to that change, and is restated here as the current
  requirement: the `develop` merge is permitted only when **all applicable
  independent reviews and required checks PASS**, and **fixtures must assert
  that `main` remains denied**. Any local-guard allowance is recorded in
  [ADR-0002](ADR-0002-local-enforcement-policy.md) rather than introduced
  silently in code.
- **Follow-up:** `CLAUDE.md` sections 1, 3 and 9 were amended in this same
  change to stop asserting the pre-decision position. Those edits are limited
  to what this decision requires.

## Traceability

- Requirement ID(s): none — this is a governance/process decision, not a
  product requirement.
- Quality attribute ID(s): `QA-0005` (privacy, security, recovery, and
  auditability), as it applies to the repository's change control.
- Work order: BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1).
  ~~Installation deferred to BOOT-002 (not yet created).~~ **Superseded
  2026-08-28: the role is active now**; no separate installing work order is
  required or awaited.
- Open questions resolved: `OQ-0008` →
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).
- Findings addressed: `FR-08` (cycle 1, re-verified as correctly escalated in
  cycles 2 and 3). Recording the answer does not close the finding — the
  `failure-reviewer` role closes its own findings.
- Related decisions: [ADR-0002](ADR-0002-local-enforcement-policy.md) (the
  local guard, being changed concurrently to match the 2026-08-28 amendment);
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) (whose §2 push
  gate was superseded the same day by the continuous-integration lifecycle
  correction, its disclosure clauses unaffected).
- Superseded ADR (if any): none. **This record supersedes two parts of
  itself**, by the dated amendment above, rather than by a new ADR — the change
  is a correction to this decision's own content by its own decision owner, and
  splitting it into a second record would separate the two halves of one
  decision.

## Status history

| Date | Status | Changed by | Why |
|---|---|---|---|
| 2026-08-28 | **Accepted** | Recorded by the Project Scribe; **decided by the Product Owner** | First external decision received by BOOT-001. Closes `OQ-0008` / FR-08. The Scribe records the decision and does not make it. |
| 2026-08-28 | **Accepted — decision owner corrected to the Human Owner (`Shalom2935`)** | Recorded by the Project Scribe; **confirmed by the Human Owner** | The row above named the Product Owner, because that is how the decision reached the repository. The **Human Owner confirmed directly, verbatim: "I confirm those are my decision."** Decision owner is therefore the **Human Owner**; the Product Owner is the relaying/originating party. **The decision's content is unchanged** — the RACI split, the two absolutes, and the BOOT-002 deferral all stand exactly as recorded. What changed is the attribution, and with it the basis of the `Accepted` status: it now rests on a rank-1 Owner decision (`CLAUDE.md` §2) rather than on a relay, which is what distinguishes it from the FR-09 self-certification failure mode. Previous row preserved, not rewritten. |
| 2026-08-28 | **Accepted — amended by a superseding Owner correction** | Recorded by the Project Scribe; **corrected by the Human Owner (`Shalom2935`)**, directly in session | Two parts of this record are superseded: (1) the `develop` RACI split — the **ACET Delivery Controller** is now **both Accountable and Responsible**, the three independent reviewers are **Consulted**, and the **Human Owner is Informed only, explicitly not a gate**; (2) the **BOOT-002 installation deferral** — the Delivery Controller is **active now**, gated only on the required checks and independent reviews passing, and must merge internal `develop` PRs itself. **PRs targeting `develop` must never require Human Owner review or merge.** The two absolutes are untouched: **no agent may ever merge `main`**, and the Owner is not required for routine `develop` integration. Evidence: draft PR [#2](https://github.com/Shalom2935/finora/pull/2), checkpoint commit `3193032a252e87b97d9dd531085521265bfb57af`. Prior rows and the superseded passages are preserved, marked in place, and were **not** rewritten. |

**Reading the rows above.** The middle row says the "BOOT-002 deferral … stand[s]
exactly as recorded". That was accurate when written and is **no longer
current** — the final row supersedes it, and the
[Superseding amendment](#superseding-amendment--2026-08-28-the-delivery-controller-merges-develop-now)
is the operative text. Earlier rows are never rewritten
([`docs/decisions/README.md`](README.md), "Changing a recorded decision"); they
are superseded by later ones.
