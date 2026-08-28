# ADR-0005: Finora stays public; what may and may not be published in it

- **Date:** 2026-08-28 (original record) · **amended 2026-08-28** — §2 only, see
  [Amendment — 2026-08-28](#amendment--2026-08-28-2-is-superseded-the-disclosure-clauses-are-not).
- **Status:** **Accepted; §2 superseded 2026-08-28.** Decided on 2026-08-28 and
  **confirmed by the Human Owner (`Shalom2935`) the same day** as the Owner's own
  decision (see
  [Decision authority: recorded, escalated, and confirmed](#decision-authority-recorded-escalated-and-confirmed)).
  Closes `OQ-0011`. **The disclosure clauses — §1 (Finora stays public), §3
  (remove host/account-specific operational detail), §4 (keep the controls and
  regression tests public) and §5 (security never depends on hiding the hook
  implementation) — remain fully in force.** Only §2's "no push before final
  independent PASS" is superseded.
- **Decision owner:** **Human Owner (`Shalom2935`)**, confirmed directly on
  2026-08-28, verbatim: "I confirm those are my decision." The **Product Owner
  (ChatGPT Work)** is the **relaying / originating party** — the decision
  reached this repository through the Product Owner on 2026-08-28 and was
  recorded that day under a "PO DECISION" heading. Repository *visibility*
  remains a repository-administration action reserved to the Human Owner
  (`CLAUDE.md` section 9) — this decision keeps the current setting rather
  than changing it, so no administrative action is required or taken.
- **Linked work order / issue:** BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- **Linked evidence:**
  - [`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md)
    — **SEC-20** (cycle 2, which raised the question) and **§10.6** (cycle 3,
    the security analysis of the options, explicitly not a recommendation)
  - [`docs/quality/BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md)
    — §C2.0, which independently recorded the repository as public
  - [`docs/requirements/open-questions.md`](../requirements/open-questions.md)
    — `OQ-0011`, now **Resolved by this record**
  - Branch `wo/BOOT-001-governance`, checkpoint commit
    `3193032a252e87b97d9dd531085521265bfb57af`, **pushed 2026-08-28** under the
    amendment below; draft PR [#2](https://github.com/Shalom2935/finora/pull/2)
    open to `develop`

## Amendment — 2026-08-28: §2 is superseded; the disclosure clauses are not

**Added 2026-08-28 as a dated amendment. Section 2 below is kept as filed and
marked in place; nothing was rewritten.**

**Source of the correction.** The **Human Owner (`Shalom2935`)**, directly in
session on 2026-08-28. Recorded by the Project Scribe, who did not make it.

**What is superseded — §2 only.** The rule that "no push is permitted before
final independent PASS" is replaced by a **continuous-integration lifecycle**:

- builders **commit frequently and push the work branch continuously**;
- after the first meaningful push, a **draft PR to `develop`** is opened or
  updated;
- QA, Security and Failure review **the PR**, and failed reviews produce
  findings assigned to the responsible implementation agents;
- those agents correct, commit and push again to the same branch, and the
  **reviews rerun**;
- **`develop` merges only after all required checks and independent reviews
  PASS**, performed by the ACET Delivery Controller
  ([ADR-0004](ADR-0004-merge-authority-delivery-controller.md), as amended);
- **`main` is merged only by the Human Owner**, through a production release PR.

**Reviews therefore gate the merge, not the commit, the push, or the draft-PR
creation.** The gate moved from the publication event to the integration event.

**What is not superseded, and is explicitly reaffirmed.** Every disclosure
clause of this record stands, unchanged and unweakened:

- **§1** — Finora remains public; visibility is not changed by this amendment
  either.
- **§3** — host/account-specific operational detail that provides no public
  value is removed. **This now binds continuously rather than at a single
  pre-push moment**: because the branch is pushed as work proceeds, §3
  compliance must hold at **every** push, not just before a final one. The
  dependency recorded below — that each reviewer redacts its **own** report, and
  that the Scribe may not do it for them — is unchanged and is now more urgent,
  not less.
- **§4** — the guard, the fixtures, the denial classes, the governance rules and
  the evidence policy stay public.
- **§5** — **no security property of this repository may depend on hiding the
  hook implementation.** Unchanged, and still forecloses "redact the guard".

**What this amendment costs, recorded rather than glossed.** §2 existed because
the push is the irreversible publication event in a public repository, and the
security review's §10.6.2 judged a partial redaction "security theatre". Under
continuous push, publication happens **before** the reviewers have redacted
their own reports, so the host/account-specific detail those three reports carry
is public from the first push that includes them. That consequence is the
Owner's to accept, and the Owner has taken the decision knowing it; the Scribe
records it and does not soften it. The mitigation that remains is §3 applied at
every push, and the reviewer-owned redaction tracked in
[`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md).

## Context

`Shalom2935/finora` is a **public** repository. Both the cycle-2 security
review (§9.1) and the QA report (§C2.0) established that independently with
read-only `GET` calls, and the cycle-3 security review re-verified that the work
branch has **not** been pushed (§10.6.3) — so publication had not yet occurred
and the decision window was genuinely still open.

`OQ-0011` recorded the resulting question: BOOT-001's change set contains
[ADR-0003](ADR-0003-github-identity-escalation-risk.md), a record describing how
an admin-capable GitHub identity is reachable from the automation environment on
the Owner's workstation. Publishing it to a world-readable repository is
**irreversible** — public GitHub events are mirrored by third-party archives
within minutes.

Two facts sharpened the question and both are the reviewers', not the Scribe's:

- **This is not a credential leak.** The security review re-verified across all
  60 changes that there is **zero** token, key, password, or credential value
  anywhere in the change set (§10.5). Nothing here is about secrets hygiene.
- **The sensitive increment is targeting information, not the command.** The
  security review's §10.6.1 is explicit: the environment-variable step "is not
  the sensitive part"; the genuinely sensitive content is the combination of
  *this repository, this owner account, this machine account, and the assertion
  that an admin-capable credential sits on one named person's workstation,
  reachable by an autonomous agent.*

The question was recorded with three unranked options and no answer chosen. The
answer arrived on 2026-08-28 via the Product Owner and is the **Human Owner's**,
confirmed directly the same day. It is not any of the three options verbatim: it
keeps the repository public, gates the push, and scopes the redaction to a
*category* of content rather than to a file.

## Decision authority: recorded, escalated, and confirmed

**Added 2026-08-28 as a dated correction; the original Status-history row is
preserved below rather than rewritten.**

`OQ-0011` was addressed to the **Human Owner only** — publishing a description
of a weakness in the Owner's own environment to a world-readable repository is
irreversible, and `CLAUDE.md` section 1 reserves risk and privacy decisions to
the Owner. The answer, however, arrived under a "PO DECISION" heading, so this
record initially named the **Product Owner** as decision owner. Two roles then
did their jobs rather than resolving the ambiguity by assumption:

- the **Project Scribe** raised the authority delta as a recorded fact and
  explicitly declined to adjudicate it;
- the **Engineering Lead** escalated it.

It was **closed by the Human Owner**, who confirmed directly and verbatim:
**"I confirm those are my decision."**

**Why this is load-bearing and not bookkeeping.** `CLAUDE.md` section 2 places
Owner decisions captured in an approved artifact at **rank 1** of the
source-of-truth hierarchy. A disclosure decision relayed by a role that does not
hold privacy authority would have left this record `Accepted` on a basis its own
governance does not support — the **FR-09** failure mode, self-certifying an
approval the Owner had had no opportunity to give. **The Owner's direct
confirmation is what makes the `Accepted` status legitimate.** It also matters
operationally: the §2 push gate and the §3 redaction are being applied to the
Owner's own environment information, and only the Owner can consent to that.

## Decision

**Finora remains a public repository. Publication is gated on a final
independent PASS, and what is published is scoped by content category, not by
artifact.**

### 1. Finora remains public

Visibility is not changed. Option (d) from the security review's §10.6.5 —
temporarily making the repository private — is **not** taken. No
repository-administration action is authorized or performed by this record.

### 2. No push is permitted before final independent PASS — **SUPERSEDED 2026-08-28**

> **Superseded by the Human Owner on 2026-08-28**, by the continuous-integration
> lifecycle recorded in
> [Amendment — 2026-08-28](#amendment--2026-08-28-2-is-superseded-the-disclosure-clauses-are-not).
> **Commits, pushes and draft-PR creation on a `wo/*` branch are not gated by
> reviews; only the merge into `develop` is.** The text below is preserved as
> filed, unrewritten, because the reasoning it was decided against is part of the
> audit trail — and because the cost of superseding it is stated in the
> amendment. **§1, §3, §4 and §5 of this record are untouched and in force.**

`git push` of `wo/BOOT-001-governance` is the publication event, not PR
creation and not merge (security review §10.6.3). Therefore **the branch is not
pushed until the independent QA, security, and failure reviews have each
returned a final PASS.** This makes "publish as written" a decision that is
taken deliberately, at a known moment, rather than by default at the first push.

This is a **push gate**, and it is stricter than the merge gate. Nothing in this
work order may be pushed on the grounds that a PR "is only a draft".

### 3. Remove host/account-specific operational details that provide no public value

Content that describes **how to operate against this specific workstation or
this specific account pair** is removed from the artifacts the Scribe owns. That
means, concretely:

- the reproducible construction of the escalation — the identity-selecting
  environment variable named together with the account names and the
  `admin`-permission payload — as a copy-pasteable recipe;
- machine-specific absolute paths;
- step-by-step sequences whose only use is against *this* workstation.

The test applied is the decision's own (Owner-confirmed): **does this detail
provide public value?** Targeting information does not. A description of the
risk class does.

### 4. Keep generic security controls and regression tests public

The controls themselves stay public and stay legible:

- the **class** of risk and why a credential boundary matters;
- the local guard's denial classes, its fail directions, and its accepted
  residual limits ([ADR-0002](ADR-0002-local-enforcement-policy.md));
- the hook implementation and the fixture/regression suite;
- the governance rules, the RACI, the escalation policy, and the evidence
  policy.

None of these is redacted. A control that cannot be reviewed cannot be trusted.

### 5. Security must never depend on hiding the hook implementation

Stated as a standing rule for Finora, not just for BOOT-001: **no security
property of this repository may rest on the hook implementation being secret.**
If a denial only works because an attacker has not read the guard, it does not
work. This forecloses "redact the guard" as a future mitigation and it is the
reason §4 above is not in tension with §3 — §3 removes *targeting* data, not
*mechanism* description.

### 6. What this decision does not do

- It does not touch the three review reports (see below).
- It does not weaken `docs/security/secrets-policy.md`; that policy is about
  credential values and continues to apply unchanged.
- It does not resolve `OQ-0007`. The disclosure question and the risk question
  remain distinct, exactly as `OQ-0011` recorded.

## Dependency: the three review reports are not redacted by this change

**The same host/account-specific detail appears in all three independent review
reports**, and the Project Scribe may not edit them — a reviewer's filed record
is not rewritten by anyone else (FR-14, `CLAUDE.md` section 7). The security
review's §10.6.2 enumerates the files that carry the mechanism and notes that
"a partial redaction of ADR-0003 alone would be security theatre."

Accordingly:

- **Each reviewer redacts its own report during the next review cycle.** That is
  the only route by which those three files can be brought into line with §3.
  ~~It is a precondition of the §2 push gate having its intended effect.~~
  **Amended 2026-08-28:** §2 is superseded, so this redaction no longer has a
  push gate standing behind it — the branch is now pushed continuously. The
  obligation is **unchanged and more urgent**, because §3 must hold at every
  push.
- **This is tracked in
  [`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md)** so it is
  not forgotten between cycles.
- **`.claude/` artifacts are the `platform-engineer`'s.** The guard's source
  comment and its user-facing denial string also name the mechanism. Per §5
  above, the denial string's *explanatory* value is a security property and is
  not to be gutted; whether it needs the account-specific half is the
  implementer's call under §3, re-verified by the reviewers.

## Alternatives considered

| Option | Why not chosen |
|---|---|
| **(a) Publish ADR-0003 exactly as written** (`OQ-0011` option a) | Not chosen as stated. It has no integrity cost, but it publishes the targeting information the security review identified as the real residual, and — critically — it would have been reached **by default** at the first push. The decision kept publication but removed the recipe and gated the push. |
| **(b) Reduce the in-repo record to a minimal pointer, convey specifics privately** (`OQ-0011` option b) | Not chosen. The security review showed it is only coherent as "redact everywhere", which reaches reviewer-owned reports and the guard's own denial message; partial execution costs the Owner clarity and removes approximately none of the exposure. The chosen policy redacts a *category* while keeping the record decidable. |
| **(c) Hold the push until the credential is scoped** (`OQ-0011` option c) | ~~Partially chosen, on a different trigger. The push **is** held — but the gate is a final independent PASS, not the resolution of `OQ-0007`.~~ **Superseded 2026-08-28: the push is no longer held at all.** Coupling the push to `OQ-0007` would have left BOOT-001 uncommitted indefinitely, which `CLAUDE.md` section 5 identifies as its own failure mode — and the Owner's continuous-integration correction removes the remaining hold for the same class of reason. |
| **(d) Make the repository private for the life of BOOT-001** (security review §10.6.5) | Not chosen. "Finora remains public" is decided explicitly. Visibility is also a repository-administration action reserved to the Human Owner. |
| Redact the hook implementation or the fixture suite | Explicitly foreclosed by §5. Security that depends on hiding the implementation is not security. |

## Consequences

- **Positive:** `OQ-0011` is closed with a policy that is applicable beyond
  BOOT-001 — future work orders have a rule ("no targeting data, full
  mechanism") rather than a per-artifact argument.
- ~~**Positive:** the push gate converts an irreversible default into a
  deliberate act. Reversibility has option value under uncertainty (security
  review §10.6.5), and this preserves it until the reviews say the work is
  sound.~~ **Superseded 2026-08-28.** The Owner took the publication decision
  deliberately, in advance, for the whole work order rather than at a single
  moment: publication now happens continuously and knowingly, and the
  reversibility option value is spent. The deliberateness §2 was buying is
  supplied instead by the Owner's explicit correction.
- **Positive:** §5 removes an entire class of future bad mitigation from the
  table before anyone proposes it.
- **Negative / risk — the redaction is currently partial, and that is visible.**
  Until the three reviewers redact their own reports, the change set still
  carries the detail §3 removes from the Scribe-owned records. Anyone reading
  the repository between now and then will find the mechanism in the reports.
  This is a sequencing consequence, recorded rather than hidden.
- **Negative / risk:** ADR-0003 is now less reproducible than it was. The
  security review warned that the Owner "cannot decide `OQ-0007` without the
  mechanism"; the mitigation is that ADR-0003 still states the risk **class**,
  the permission asymmetry, and why the credential boundary matters — enough to
  decide `OQ-0007` — while the exact construction lives in the reviewers'
  evidence and in the environment itself, not in a copy-pasteable block.
- ~~**Negative / risk:** the push gate means BOOT-001 cannot reach `develop`
  through the sanctioned channel until three independent PASSes exist, and no
  cycle has yet produced one.~~ **Superseded 2026-08-28** — that is precisely
  the coupling the continuous-integration correction removes. Reaching `develop`
  still requires all required checks and independent reviews to PASS; reaching a
  pushed branch and a draft PR does not.
- **Negative / risk (2026-08-28, new):** under continuous push the branch is
  published **before** the three reviewers have redacted their own reports, so
  the host/account-specific detail they carry is public in the interim. Stated
  in the amendment above, accepted by the Owner, and not softened here.
- **Follow-up:** each reviewer redacts its own report in the next cycle
  (tracked in the status entry). ~~When all three reviews PASS, the push may
  occur; this record is then updated with a dated entry naming the push.~~
  **Superseded 2026-08-28:** the branch was pushed at checkpoint commit
  `3193032a252e87b97d9dd531085521265bfb57af` under the amended lifecycle, and
  draft PR [#2](https://github.com/Shalom2935/finora/pull/2) is open to
  `develop`.

## Traceability

- Requirement ID(s): none — governance/disclosure decision.
- Quality attribute ID(s): `QA-0005` (privacy, security, recovery, and
  auditability), as it applies to the repository's public posture.
- Work order: BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- Open questions resolved: `OQ-0011` →
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).
  **`OQ-0007` is not resolved by this record.**
- Findings addressed: `SEC-20` (cycle 2), and the analysis in the cycle-3
  security review §10.6. Recording the answer does not close the finding — the
  `security-reviewer` role closes its own.
- Related decisions:
  [ADR-0003](ADR-0003-github-identity-escalation-risk.md) (the record whose
  publication was in question, redacted per §3 in this same change);
  [ADR-0002](ADR-0002-local-enforcement-policy.md) (§5 above constrains what
  may ever be proposed as a hook mitigation);
  [ADR-0004](ADR-0004-merge-authority-delivery-controller.md) (amended the same
  day — the ACET Delivery Controller merges `develop` once reviews and checks
  PASS, which is the gate §2 gave up).
- Superseded ADR (if any): none. **§2 of this record is superseded by the
  2026-08-28 amendment above**, by its own decision owner; §1, §3, §4 and §5 are
  in force.

## Status history

| Date | Status | Changed by | Why |
|---|---|---|---|
| 2026-08-28 | **Accepted** | Recorded by the Project Scribe; **decided by the Product Owner** | Closes `OQ-0011`, which had been blocking since cycle 2 (SEC-20). The Scribe records the decision and does not make it. |
| 2026-08-28 | **Accepted — decision owner corrected to the Human Owner (`Shalom2935`)** | Recorded by the Project Scribe; **confirmed by the Human Owner** | The row above named the Product Owner, because that is how the decision reached the repository; `OQ-0011` was addressed to the Owner only. The **Human Owner confirmed directly, verbatim: "I confirm those are my decision."** Decision owner is therefore the **Human Owner**; the Product Owner is the relaying/originating party. **The policy content is unchanged** — Finora stays public, the push gate stands, §3 redaction and §4/§5 publication rules stand. What changed is the attribution, and with it the basis of the `Accepted` status: a rank-1 Owner decision (`CLAUDE.md` §2) rather than a relay, which is what distinguishes it from the FR-09 self-certification failure mode. Previous row preserved, not rewritten. |
| 2026-08-28 | **Accepted — §2 superseded; disclosure clauses unchanged** | Recorded by the Project Scribe; **corrected by the Human Owner (`Shalom2935`)**, directly in session | The **continuous-integration lifecycle** replaces §2's "no push before final independent PASS": builders commit and push continuously, a draft PR to `develop` is opened after the first meaningful push and kept updated, the three independent reviews run **on the PR**, findings route to the responsible implementation agents, reviews rerun after each fix, and **only the merge into `develop` is gated** — performed by the ACET Delivery Controller once all required checks and independent reviews PASS. `main` remains the Human Owner's, through a production release PR. **§1, §3, §4 and §5 are untouched and fully in force**, and §3 now binds at every push rather than once. The cost — publication precedes the reviewer-owned redactions — is stated in the amendment and accepted by the Owner. Evidence: checkpoint commit `3193032a252e87b97d9dd531085521265bfb57af`, draft PR [#2](https://github.com/Shalom2935/finora/pull/2). Prior rows and the superseded §2 text are preserved, marked in place, and were **not** rewritten. |
