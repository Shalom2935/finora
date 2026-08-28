# Decisions (ADRs)

Architecture and governance decision records for Finora. Every material
decision — architecture boundary, governance/process change, or a
significant deferred/rejected option — gets one file here, owned by the
Project Scribe.

## Index

| ID | Title | Status | Date |
|---|---|---|---|
| [ADR-0001](ADR-0001-monorepo-boundary.md) | Monorepo boundary: apps/client, apps/api, packages/contracts, packages/domain | Proposed | 2026-08-28 |
| [ADR-0002](ADR-0002-local-enforcement-policy.md) | Local enforcement policy for Claude Code hooks | Proposed (amended 2026-08-28 after the cycle-2 **and** cycle-3 reviews; §6 records the move to a fail-closed command allowlist — see its Amendment history) | 2026-08-28 |
| [ADR-0003](ADR-0003-github-identity-escalation-risk.md) | An admin-capable GitHub identity is reachable from the agent shell | **Accepted** (Human Owner, 2026-08-28) — **scoped to the credential-boundary decision only**; residual risk class **reduced, not eliminated**; `OQ-0007` **resolved pending cycle-4 reviewer confirmation** | 2026-08-28 |
| [ADR-0004](ADR-0004-merge-authority-delivery-controller.md) | Merge authority for `develop` and `main`, and the Delivery Controller role | **Accepted** (Human Owner, 2026-08-28) — **amended the same day by a superseding Owner correction**: the **ACET Delivery Controller is both A and R for `develop` and is active now**; the Human Owner is Informed only. `main` unchanged | 2026-08-28 |
| [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) | Finora stays public; what may and may not be published in it | **Accepted** (Human Owner, 2026-08-28) — **§2 (push gate) superseded the same day** by the continuous-integration lifecycle; **§1, §3, §4 and §5 fully in force** | 2026-08-28 |

Add new rows as ADRs are created; keep the table in ID order.

**ADR-0003 carried a second, separate question** — whether it is published as
written in this **public** repository (`OQ-0011`). That question is **Resolved**
by [ADR-0005](ADR-0005-public-repository-disclosure-policy.md); it was about
disclosure, not about the risk, and answering it did **not** answer `OQ-0007`.
`OQ-0007` was answered separately, by the Owner, on the same date — and is
**resolved pending cycle-4 reviewer confirmation**, not closed.

**Three ADRs are now Accepted, and it matters exactly why.** ADR-0003, ADR-0004
and ADR-0005 record decisions **made by the Human Owner (`Shalom2935`)** on
2026-08-28 — the first genuine external decisions this repository has received.
They reached the repository through the **Product Owner** and were first
recorded as Product Owner decisions; the Owner **confirmed the same day**, in
so many words, that they are the Owner's own. They are Accepted because a
decision owner with authority actually decided, not because a record
self-certified. **ADR-0001 and ADR-0002 are not Accepted** — both still await
the Owner's merge. **ADR-0003's acceptance is deliberately narrow:** what is
accepted is the **credential-boundary decision**, and the **residual risk class
is reduced, not eliminated**; `OQ-0007` is **resolved pending confirmation by
the three independent cycle-4 reviewers**, not closed. See "Approval status"
below.

## Creating a new ADR

1. Copy [`ADR-TEMPLATE.md`](ADR-TEMPLATE.md) to `ADR-XXXX-short-slug.md`,
   using the next sequential ID.
2. Fill in date, status, decision owner, rationale, alternatives
   considered, consequences, and linked evidence (issue/PR/commit).
3. Add a row to the index above.
4. Status starts at `Proposed`, moves to `Accepted` once the decision owner
   confirms it (or `Rejected` / `Superseded by ADR-YYYY` as applicable).

## Statuses

- **Proposed** — drafted, not yet confirmed by its decision owner.
- **Proposed — UNACCEPTED, requires Owner decision** — a risk or choice that is
  recorded so it is visible and attributable, and that **nobody has accepted**.
  Recording it is not accepting it. Used when the decision owner is the Owner
  and the Owner has not yet answered.
- **Decided — UNACCEPTED pending verification** — a direction *has* been decided
  by an authorized role, but acceptance is conditional on a stated verification
  that has not been performed. **The decision and the acceptance are recorded
  separately and neither stands in for the other.** A decided direction does not
  change an environment. Used by
  [ADR-0003](ADR-0003-github-identity-escalation-risk.md) until 2026-08-28,
  when the Owner acted and it moved to a **scoped** `Accepted`; the status
  itself remains available for future records.
- **Accepted (scoped)** — accepted for a **stated, narrower subject** than the
  record's title, with what is *not* accepted named explicitly in the same
  record. [ADR-0003](ADR-0003-github-identity-escalation-risk.md) is the
  worked example: the **credential-boundary decision** is accepted; the
  **residual risk class is reduced, not eliminated**, and the supporting
  verification is **attestation plus corroboration, not independent proof**.
  Never cite a scoped acceptance without its scope.
- **Accepted** — in effect.
- **Rejected** — considered and declined; kept for traceability.
- **Superseded** — replaced by a later ADR; both are linked to each other.

## Approval status and self-certification

A record does not approve itself. An ADR moves to `Accepted` only when its
decision owner confirms it — in an approved GitHub artifact, or by an explicit
decision from an authorized role recorded with its date and attribution. Until
then it stays `Proposed`, however confident its author is.

**What changed on 2026-08-28.** ADR-0004 and ADR-0005 are `Accepted` because
they were decided externally, not by the record's author. They were first
recorded as **Product Owner** decisions, since that is how they reached the
repository. Each carries a Status history row naming the decider and the date.

**And what changed again, later the same day.** `OQ-0007` and `OQ-0011` had been
addressed to the **Human Owner** but answered under a "PO DECISION" heading. The
**Scribe recorded that authority delta as a fact without adjudicating it**, the
**Engineering Lead escalated it**, and the **Human Owner closed it** by
confirming directly, verbatim: **"I confirm those are my decision."** The
decision owner on ADR-0003, ADR-0004 and ADR-0005 is therefore the **Human
Owner**, with the Product Owner as the relaying/originating party, recorded in
each file as a **new dated Status-history row** — no earlier row was rewritten.

**Why that correction is load-bearing rather than cosmetic.** `CLAUDE.md`
section 2 ranks Owner decisions captured in an approved artifact **first**, and
section 1 reserves risk, privacy, and material scope authority to the Owner.
Without the Owner's confirmation, these `Accepted` statuses would have rested on
a relay of a decision addressed to the Owner — the shape **FR-09** was filed
against. **The confirmation is what makes them legitimate rather than
self-certified.**

**And what is still deliberately narrow.** ADR-0003 is `Accepted` **only for the
credential-boundary decision**. The **residual risk class is reduced, not
eliminated**; the verification behind it is the Owner's **attestation plus
read-only corroboration, not independent filesystem proof**; and `OQ-0007` is
**resolved pending confirmation by the three independent cycle-4 reviewers**,
who may return it to blocking. Accepting a boundary policy is still not the same
as proving a risk gone.

**And what changed once more on 2026-08-28.** The Human Owner issued two further
corrections directly: (A) the **continuous-integration lifecycle** — reviews gate
the **merge**, not the commit, the push, or the draft PR — recorded as a dated
amendment superseding **ADR-0005 §2** and nothing else; and (B) **merge
authority for `develop`** — the **ACET Delivery Controller** is both Accountable
and Responsible, the reviewers are Consulted, the **Human Owner is Informed only
and is not a gate**, and the role is **active now** — recorded as a dated
superseding section in ADR-0004. In both records the superseded text is **marked
in place and preserved**, and a new Status-history row names the date, the
decider and what changed. **`main` is untouched by either correction: only the
Human Owner merges it, and no agent ever may.**

The same rule governs the `**Status:**` header on the governance, secrets, and
evidence documents. They read **"Draft — pending BOOT-001 integration (proposed
as part of BOOT-001; in force once BOOT-001 is merged into `develop`)"**, which
means exactly that: proposed, not approved. They flip in a dated follow-up Scribe
change once BOOT-001 is actually merged into `develop` by the ACET Delivery
Controller — never pre-emptively.

This convention was introduced to remediate **FR-09** in
[`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md),
which found nine artifacts self-declaring an approval no Owner artifact
supports.

## Changing a recorded decision

Never rewrite a recorded decision in place. Add a dated **Status history** row
(ADR-0001 and ADR-0003 show the pattern), or write a new ADR that explicitly
supersedes the old one and link both. Silent edits break the decision trail
that `CLAUDE.md` section 5 exists to protect.
