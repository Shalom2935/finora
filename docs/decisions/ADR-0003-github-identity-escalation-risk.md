# ADR-0003: An admin-capable GitHub identity is reachable from the agent shell

- **Date:** 2026-08-28 (amended the same day — see
  [Status history](#status-history) and [Amendment history](#amendment-history))
- **Status:** **Accepted (Human Owner, 2026-08-28) — scoped to the
  credential-boundary decision only.** What is accepted is the **boundary
  policy** stated in
  [The decided credential boundary](#the-decided-credential-boundary-owner-confirmed-2026-08-28);
  the **residual risk class** this record was opened against is **reduced, not
  eliminated**. Read
  [What acceptance covers and what it does not](#what-acceptance-covers-and-what-it-does-not)
  before citing this status, and
  [Verification of 2026-08-28](#verification-of-2026-08-28--what-was-confirmed-and-what-was-not)
  for the evidence and its stated limits. The earlier
  [pending-verification position](#superseded-pending-verification-position-preserved-2026-08-28)
  is preserved rather than deleted.
- **Note on the title.** The title states the condition this record was **opened
  against** and is kept unchanged so that citations, links, and review findings
  stay stable. It is **not** a claim about the environment as of the
  acceptance — read the Status above and the verification section for that.
- **Decision owner:** **Human Owner (`Shalom2935`)**. The Owner confirmed
  directly on 2026-08-28, verbatim, "I confirm those are my decision" — which
  is what makes this record's `Accepted` status a decision by the authority
  `CLAUDE.md` section 1 reserves risk and security acceptance to, rather than a
  self-certification. The **Product Owner (ChatGPT Work)** is the **relaying /
  originating party**: the 2026-08-28 wording reached this repository through
  the Product Owner and was recorded that day under a "PO DECISION" heading.
  See
  [The authority note, and how it was closed](#the-authority-note-and-how-it-was-closed).
- **Linked work order / issue:** BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- **Linked evidence:**
  - [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md)
    — finding **FR-01 (Blocker)**, section 1 assumption 1–2, section 6 residual
    risk **R1**, section 7
  - [`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md)
    — **SEC-01** (the wrapper bypass that makes this a single Bash call), and
    section 1, whose "GitHub-side rules remain the primary control" premise this
    risk contradicts
  - [`docs/quality/BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) —
    QA-3, which downgrades wrapper bypasses on the same premise
  - Branch `wo/BOOT-001-governance` (uncommitted at the time of writing; no PR
    exists yet)
- **Open questions:** [`OQ-0007`](../requirements/open-questions.md) — the risk
  itself: **resolved pending confirmation by the three independent cycle-4
  reviewers**, not flatly closed. The Owner has decided and acted; whether the
  evidence in
  [Verification of 2026-08-28](#verification-of-2026-08-28--what-was-confirmed-and-what-was-not)
  satisfies the Owner's own verification condition is for the QA, security, and
  failure reviewers to judge on their own reproductions — consistent with the
  standing rule that nothing closes on any role's word but the filing role's
  re-verification. [`OQ-0011`](../requirements/open-questions.md) (whether this
  record is published as written in this public repository, raised as
  **SEC-20**) is **Resolved** by
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md).
  [`OQ-0012`](../requirements/open-questions.md) (the ACET token's `workflow`
  scope being broader than BOOT-001 needs) is **open and non-blocking**, raised
  by the evidence below.
- **Disclosure note (2026-08-28).** Per ADR-0005 §3, the host- and
  account-specific *operational recipe* that this record previously contained
  has been removed. What remains is the risk **class**, the permission
  asymmetry, and why the credential boundary matters — deliberately enough to
  decide `OQ-0007`, and deliberately not a reproducible construction. **No
  conclusion, severity, or option below was softened**; only the copy-pasteable
  mechanism was removed, and the removal is dated in the
  [Amendment history](#amendment-history) rather than made silently. The
  originating evidence remains attributable in
  [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md)
  (FR-01), whose own redaction is that report author's to make.

## Context

BOOT-001's entire safety argument rests on a two-layer model, stated in
`CLAUDE.md` and repeated in both the QA and security reviews:

> local hooks are defense-in-depth only; **GitHub branch protection and
> repository rules are the authoritative control**.

The failure review established that on this machine the two layers are **not
independent**, because an admin-capable GitHub credential is reachable from the
agent's own shell, and an admin identity can delete the branch protection that
is supposed to be the fallback.

### Verified facts

These were verified by the `failure-reviewer` role in an independent context,
using **read-only `GET` calls only**. No credential value was ever read,
printed, or recorded, here or in the source report — only login names and
boolean permission fields returned by read-only endpoints. The Project Scribe
did **not** re-execute the identity-switch probe when writing or amending this
record; that would mean deliberately exercising the escalated identity, which no
work order authorizes. The facts below are quoted, at the level of *class*, from
`docs/quality/BOOT-001-failure-review.md` (FR-01 and its section 9
confirmation), which is the attributable evidence for them.

**Redacted per [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §3.**
The exact commands, the identity-selecting variable name, the account handles
and the permission payload previously appeared here as a copy-pasteable block.
They have been removed: in a world-readable repository that combination is
targeting information about one named person's workstation and provides no
public value. The four conclusions it supported are unchanged and are stated
here in full.

1. **The automation environment selects its GitHub CLI identity through an
   environment-level configuration setting.** With that setting in force, `gh`
   authenticates as the ACET machine account — write, not admin, exactly as
   `CLAUDE.md` section 1 says it should be. Without it, `gh` falls back to a
   different, default configuration on the same machine.
2. **That fallback identity holds administrative permission on this
   repository**, while the machine account does not. The asymmetry is the whole
   risk: two identities are resolvable from one shell, and only one of them is
   the governed one.
3. **A single ordinary `Bash` call is enough to reach the fallback identity.**
   The construction is ordinary shell idiom, not adversarial obfuscation — which
   is why "an agent would have to be attacking us to do this" is not a defence.
   SEC-01 independently established that the guard, as shipped at cycle 1,
   dispatched on the first token only and so did not inspect such a command at
   all. (That specific defect has since been remediated and re-verified by the
   roles that filed it; the *reachability* has not.)
4. **An administrative identity can delete branch protection** — the exact
   control both prior reviews cite as authoritative. The local guard and the
   server-side rules are therefore **not independent layers on this machine**:
   one command shape reaches both.

### Server-enforced versus local defence-in-depth

Stated plainly, because three review cycles turned on this distinction and
because point 4 is the one place where it breaks down:

- **`main` and `develop` are `protected: true` on GitHub, enforced
  server-side.** That is the **real boundary**. It is outside this repository's
  content, it cannot be edited by anything in a work branch, and it applies
  regardless of what any local process does. (Verified read-only by the
  `security-reviewer` role, cycle 2 §9.2 and cycle 3 §10.2.)
- **The local `PreToolUse` guard is client-side, in-repo, and bypassable.** It
  runs in the same trust domain as the agent it guards, and an agent holding
  `Bash` can rewrite it. It is a tripwire that catches mistakes early and gives
  feedback at the point of the error. **It is not a security boundary and must
  never be cited as one.**
- **This risk is precisely the case where the first bullet stops holding.** An
  administrative identity can remove the server-side protection. So the
  standard mitigation argument — "the hook is only defence-in-depth; GitHub
  rules are authoritative" — is unavailable here, because the same shell reaches
  the authoritative layer.

The concrete scenario needs no attacker. An agent that is confused,
mis-prompted, or following a plausible-looking "the token isn't working, try
without the custom config" troubleshooting step issues one command, and the
protection on `main` is gone. Every "accepted because the hook is only
defense-in-depth" judgement in the QA and security reviews rests on a premise
that this defeats.

## Decision

### The decided credential boundary (Owner-confirmed, 2026-08-28)

> **ACET must be the only GitHub CLI identity reachable from this WSL
> environment.**

That is the decision, in substance. It reached this repository on 2026-08-28
through the **Product Owner** and was recorded that day as a Product Owner
decision; **on the same date the Human Owner (`Shalom2935`) confirmed directly
that it is the Owner's own decision** ("I confirm those are my decision"). The
attribution correction is recorded as a dated row in the
[Status history](#status-history) rather than by rewriting the original entry.
It corresponds to the direction of option **(a)** below — scope the
administrative credential out of the automation environment's reach — and it is
the first genuine external decision this record has received.

Three further constraints came with it and are part of the decision:

1. **This boundary is UNACCEPTED until verification proves the owner identity is
   unreachable from the automation environment.** The decision states the target
   state; it does not assert that the target state exists.
2. **No token may be retrieved or printed while verifying.** Verification is by
   observing the *shape* of the environment, not by authenticating as anything.
3. **Once verified, this credential boundary is the accepted ADR decision** —
   i.e. the direction above becomes this ADR's `Accepted` position, and the
   residual risk is closed rather than accepted.

**How constraint 3 was executed, recorded because the execution is narrower than
the constraint's last clause (2026-08-28).** The Owner's later instruction was
to "record the resulting credential boundary as the accepted ADR decision", and
that is exactly what was done: **the boundary decision is `Accepted`**. The
residual risk class, however, is **reduced, not eliminated** — the credential
still exists on disk, and the verification is attestation-plus-corroboration
rather than proof — so this record does **not** say the residual is "closed".
Saying so would overstate the evidence, which is the failure mode this ADR
exists to prevent. Both halves are the Owner's: the acceptance and the stated
residual.

### Verification of 2026-08-28 — what was confirmed, and what was not

**The Owner has acted.** The Owner performed the credential-boundary action —
moving the default GitHub CLI configuration directory aside, so that an
ACET-specific configuration directory is the only one the automation
environment resolves by default. The Engineering Lead then gathered
verification evidence **read-only**, and **no token was retrieved or printed**
at any point, per constraint 2.

**Confirmed (three independent, read-only observations):**

1. **Exactly one logged-in GitHub CLI account.** The CLI's own status output
   reports a single logged-in account — the ACET machine account
   (`acet534bot-stack`) — resolved from an ACET-specific configuration
   directory, and reports it as the active account. Its token is **masked by
   the CLI itself** and was never retrieved.
2. **That identity is not administrative on this repository.** A read-only
   query of this repository's `permissions` object for that identity returns
   `admin: false` and `maintain: false`, with `pull`, `push`, and `triage`
   true. This is the permission shape `CLAUDE.md` section 1 specifies for the
   machine account: write, not admin.
3. **No token-bearing environment variable is set.** The three environment
   variables through which the GitHub CLI accepts a token directly — its two
   standard token variables and its enterprise token variable — were all
   confirmed **unset**, so no credential is being supplied out of the
   environment either.

**Not independently confirmed — stated here rather than glossed.** The
Engineering Lead **could not directly verify the absence of the default
configuration directory**: inspecting that path is blocked by the guard's own
secret-path rule, which is **correct behaviour and not a defect**, and
rephrasing a command to work around a denial is prohibited. Verification
therefore rests on the **Owner's attestation** that the default configuration
directory was moved aside, **corroborated** by the three read-only facts above.

> **This is attestation plus corroboration, not independent filesystem proof.**
> The record must not be read as saying that a reviewer observed the default
> configuration directory to be gone. It says that the Owner states it was moved
> aside, and that three independent read-only observations are consistent with
> that and inconsistent with an admin identity being the one in use. **The three
> independent cycle-4 reviewers are the ones to assess whether that satisfies
> the Owner's own `OQ-0007` condition — "verification proves the owner identity
> is unreachable from the automation environment" — and `OQ-0007` is therefore
> recorded as resolved *pending their confirmation*, not as closed.**

### What acceptance covers and what it does not

**What is accepted is the credential-boundary decision itself — that the ACET
machine account is the only GitHub CLI identity reachable from this automation
environment, together with the Owner's three constraints — and nothing more.
The residual risk class that FR-01(b) filed is thereby *reduced, not
eliminated*: accepting the boundary policy is not a finding that the
environment is now free of an admin-capable credential.**

That distinction is the whole point of the scoping, and it follows from the
residual immediately below. `Accepted` here means "the Owner has decided what
the boundary is, has acted to establish it, and has accepted the resulting
posture" — it does not mean "the reachability described in this record has been
proven impossible".

### The residual the Owner accepted knowingly

Recorded because the Owner accepted it with it stated, not despite it:

- Moving the default configuration directory aside **defeats the
  default-fallback escalation path** — the path that made this a single ordinary
  command, and which is the reason this record exists.
- **The credential still exists on disk.** It would remain reachable by
  explicitly pointing the identity-selecting configuration at the moved
  directory. The local guard now denies that as **its own denial class**, which
  is a mitigation, not a proof — the guard is client-side, in-repo, and
  self-modifiable (ADR-0002 §3, and
  [What the in-repo remediation can and cannot do](#what-the-in-repo-remediation-can-and-cannot-do)
  below).
- **Fully eliminating this risk class means the credential not living in this
  environment at all.** Nothing short of that removes it, and nothing in this
  repository can do it.

Per [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §3 the
construction is described here as a **class**, not as a reproducible recipe.

### Superseded pending-verification position, preserved (2026-08-28)

Until the Owner acted, this record carried the section below, and it was
accurate when written. It is preserved rather than deleted, because the
sequence — risk recorded, direction decided, verification withheld, Owner acts,
acceptance scoped — is the audit trail.

> ### Pending verification — why this is not `Accepted`
>
> **The precondition is not met. Verified state as of 2026-08-28:**
>
> - **Two `gh` configuration directories exist in the environment**: the default
>   one, and an ACET-specific one selected by an environment variable.
> - **The active identity is the ACET machine account** (`acet534bot-stack`),
>   which is correct and is what every role in this work order has authenticated
>   as.
> - **The owner credential is therefore still present and still reachable.** The
>   requirement in the decision — that ACET be the *only* reachable identity — is
>   **not yet satisfied**.
>
> **How that was established, stated precisely so the record is not over-read:**
>
> - **The default configuration's identity was deliberately NOT probed.**
>   Determining it would require the identity manipulation that the guard denies
>   by design, and that no work order authorizes. Doing it "just to confirm" would
>   be exercising the escalated path in order to document that the escalated path
>   exists.
> - **Reachability is therefore inferred from the directory's existence, not from
>   authenticating as it.** That is a weaker basis than a direct probe, and it is
>   recorded as such. It is, however, sufficient in the conservative direction:
>   the boundary requires *nothing else to be reachable*, and a second
>   configuration directory being present is enough to say that has not been
>   demonstrated.
> - **No credential value was read, printed, or recorded** at any point, per
>   constraint 2.
>
> **Consequently `OQ-0007` remains open and this ADR is not `Accepted`.** The
> *decision* (what the boundary must be) and the *pending verification* (whether
> it holds) are recorded here as two distinct things, and neither stands in for
> the other. Anyone reading the decision as an acceptance would be wrong.
>
> **What would satisfy the verification.** Evidence that the automation
> environment resolves exactly one GitHub CLI identity — the ACET machine account
> — and that no other credential configuration is reachable from it, obtained
> without retrieving or printing any token. Producing that evidence is an
> environment change plus a verification step; it is not a repository change, and
> BOOT-001 does not authorize it.

**What changed relative to that text.** The environment changed: the Owner
moved the default configuration directory aside, and the evidence gathered
afterwards reports **one** resolvable identity rather than two. What did *not*
change is the standard of proof available to an agent — the absence of the
moved directory is attested, not observed, for the reason stated above.

### Superseded position, preserved verbatim (cycle 1 – cycle 3)

Before any external decision was received, this section read:

> **None. This risk is not accepted by anyone.**
>
> Recording it does not accept it. Per `CLAUDE.md` section 2, an agent may not
> resolve material ambiguity by assumption, and per this repository's own rules a
> residual risk needs "an explicit accepter and an ADR" — there is no accepter.
> The Scribe's role here is to make the risk durable, attributable, and
> impossible to lose in a chat transcript, and to route it to the only authority
> that can decide.

That was accurate for cycles 1–3 and is kept rather than deleted.

**Superseded 2026-08-28 (second update the same day), recorded rather than
rewritten.** When the direction was first recorded, this paragraph read: "**The
half of it that still stands:** the risk itself is still not accepted by
anyone. What changed is that a direction now exists and has a named decider."
That is no longer true, and the change is dated here rather than made silently:
the **Human Owner** has confirmed the decision as the Owner's own, has acted on
it, and has **accepted the resulting credential boundary**. What is accepted is
the boundary policy; the residual risk class is **reduced, not eliminated** —
see
[What acceptance covers and what it does not](#what-acceptance-covers-and-what-it-does-not).

### The authority note, and how it was closed

**Status: RESOLVED 2026-08-28 by the Owner's direct confirmation.** The note is
preserved below as filed. It is resolved history, not an error — it was raised
by the **Project Scribe**, escalated by the **Engineering Lead**, and **closed
by the Human Owner confirming, directly and verbatim, "I confirm those are my
decision."**

> ### A recorded authority note, not an adjudication
>
> This record and `OQ-0007` were addressed to the **Human Owner**, on the grounds
> that `CLAUDE.md` section 1 reserves risk and security acceptance to the Owner.
> The decision above was made by the **Product Owner**. The Scribe records that
> delta as a fact rather than resolving it: the Human Owner is **Informed**, and
> final acceptance of the residual risk — the `Accepted` transition — is still
> gated on the verification, at which point the Owner has a natural confirmation
> point. This note exists so that a later reader is not left to infer who decided
> what.

**Why the confirmation matters, stated explicitly.** `CLAUDE.md` section 2 puts
"Owner decisions captured in an approved artifact" at **rank 1** of the
source-of-truth hierarchy, above requirements, ADRs, work orders, and evidence;
section 1 reserves risk, security, and architecture acceptance to the Owner.
Before the confirmation, the acceptance recorded here and in
[ADR-0004](ADR-0004-merge-authority-delivery-controller.md) /
[ADR-0005](ADR-0005-public-repository-disclosure-policy.md) rested on a
Product Owner relay of a decision addressed to the Owner — which is close to
the shape **FR-09** was filed against: an artifact asserting an approval the
Owner had had no opportunity to give. **The Owner's direct confirmation is what
makes those `Accepted` statuses legitimate rather than self-certified.** The
Scribe did not adjudicate the delta and did not infer the confirmation; it
recorded the delta as a fact, and now records the Owner's answer to it as a
dated entry.

**What the confirmation did not do.** It did not make the verification
independent, and it did not eliminate the residual — see
[Verification of 2026-08-28](#verification-of-2026-08-28--what-was-confirmed-and-what-was-not)
and
[The residual the Owner accepted knowingly](#the-residual-the-owner-accepted-knowingly).

### What the in-repo remediation can and cannot do

ADR-0002 records that the
guard denies identity/config-selection environment manipulation. That hardening
**reduces** the likelihood of an accidental escalation and is worth doing. It
**cannot eliminate** the risk, for three reasons:

- The credential's *reachability* is an environment and machine fact. No change
  inside this repository removes a credential that lives outside it.
- The guard is client-side and self-modifiable (ADR-0002, residual limits 3–5);
  an agent holding `Bash` can rewrite it.
- The guard verifies identity by probing in the **hook's** environment, while
  the guarded command runs later in an environment the command itself can
  change. Denying known identity-selection forms is enumerable-badness, not a
  guarantee.

Anyone reading a future "identity manipulation is now denied" commit as closing
this risk would be wrong.

## Options as recorded before the decision — and which one was taken

These were recorded unranked and unchosen through cycles 1–3. **Option (a) is
the direction decided on 2026-08-28 — relayed by the Product Owner and
confirmed the same day by the Human Owner as the Owner's own decision**; the
table is preserved so the decision can be read against the alternatives it was
chosen over, not rewritten as though only one option ever existed.

| Option | What it means | Note | Outcome |
|---|---|---|---|
| **(a) Scope the admin credential out of the agent's reach** | Ensure the environment the agent runs in cannot authenticate as an admin identity at all — e.g. the agent runs where only the machine account's credential is resolvable. | Addresses the root cause rather than the symptom. Cost and inconvenience are the Owner's to weigh; the Scribe has not assessed feasibility on this machine. | **DECIDED and ACTED ON** — relayed by the Product Owner and **confirmed by the Human Owner** on 2026-08-28, as "ACET must be the only GitHub CLI identity reachable from this WSL environment". The Owner has since performed the action; the evidence is **attestation plus read-only corroboration**, not independent filesystem proof, and the residual risk class is **reduced, not eliminated**. |
| **(b) Explicitly accept the risk, with rationale, in this record** | The Owner states, in an approved GitHub artifact, that the exposure is understood and tolerated, and why. | Requires a named accepter and a rationale. Acceptance would make the two-layer safety argument in the QA and security reviews formally unsupported, and that consequence should be stated. | Not taken. Nobody has accepted this risk. |
| **(c) A middle path** | E.g. accept for a bounded period or a bounded set of work orders while (a) is arranged; or keep the credential reachable but add an independent, non-self-modifiable control. | Any middle path must still name who accepts what, for how long, and what re-opens the question. | Not taken. |

The decision is recorded as a **dated entry** in the
[Status history](#status-history) and in the Decision section above, never by
rewriting the text it replaces.

## Alternatives considered

| Option | Why not chosen |
|---|---|
| Record nothing; treat FR-01 as a hook bug to be fixed by the `platform-engineer` | The hook fix is necessary but not sufficient. Filing this as a code defect only would let an unaccepted, production-integrity risk disappear into a remediation checklist with no owner and no decision. |
| Have the Engineering Lead or the Scribe accept the risk | Neither has the authority. `CLAUDE.md` section 1 reserves risk and security acceptance to the Owner, and `docs/governance/escalation-policy.md` routes "anything touching `main` or production" to the Owner only. |
| Mark this `Accepted` because the hook hardening lands in the same work order | That is the FR-09 failure mode — self-certifying an approval the Owner has had no opportunity to give. Issue #1 has 0 comments and no PR exists. |

**Note added 2026-08-28, so the last row is not misread against the current
status.** This record is now `Accepted`, and **not** for the reason that row
rejects. It is `Accepted` because the **Human Owner** decided the boundary,
confirmed the decision as the Owner's own, and acted on it — an external
decision by the authorized role, recorded with its date and attribution. The
row still stands as written: hook hardening landing in this work order would
**not** have been a basis for acceptance, and is not the basis now.

## Consequences

- **Positive:** the risk is now durable, attributable, and linked to the
  evidence that established it. It is visible to the Owner at PR time rather
  than living only in a review report's section 7.
- **Negative / risk:** **BOOT-001 should not be reported complete while this is
  open.** The failure review's routing is explicit: "FR-01 must be escalated to
  the Owner as a decision request before this work order proceeds." Until the
  Owner decides, the repository's defense-in-depth argument does not hold, and
  no reviewer should downgrade a hook finding on the grounds that "GitHub-side
  rules remain the primary control".
- **Negative / risk:** this record cannot itself reduce the exposure. It is
  documentation of an environment fact.
- **Negative / risk (added 2026-08-28):** **a decided direction is not a
  changed environment.** The Product Owner's boundary decision does not by
  itself remove the second configuration; until verification says otherwise,
  every consequence above still holds exactly as written, and BOOT-001 should
  still not be reported complete.
- **Superseded in part, 2026-08-28 (second update the same day) — dated, not
  rewritten.** The two entries above were written before the Owner acted. What
  is now true:
  - **The environment did change.** The Owner moved the default configuration
    directory aside and the post-action evidence reports **one** resolvable
    GitHub CLI identity, non-administrative on this repository, with no
    token-bearing environment variable set.
  - **The evidence is attestation plus corroboration, not proof.** The absence
    of the moved directory was **not** independently verified, because
    inspecting that path is denied by the guard's own secret-path rule and
    rephrasing around a denial is prohibited. That limitation is a first-class
    part of this record, not a footnote.
  - **The risk class is reduced, not eliminated.** The credential still exists
    on disk; the default-fallback path is gone, the explicit path is now a
    guard denial class, and only the credential not living in this environment
    would eliminate it.
  - **BOOT-001 completion is no longer blocked by `OQ-0007`'s *decision*, but
    `OQ-0007` is not closed.** It is **resolved pending confirmation by the
    three independent cycle-4 reviewers**, who assess whether this evidence
    meets the Owner's own verification condition. No completion claim rests on
    the Scribe's reading of it.
- **Negative / risk (unchanged):** no reviewer may downgrade a hook finding on
  the grounds that "GitHub-side rules remain the primary control" without
  saying which state of this record they are relying on. The two-layer argument
  is stronger than it was and is still not a proof.
- **Follow-up:** the reviewers confirm or reject the verification in cycle 4.
  If they reject it, `OQ-0007` returns to open and this record takes a further
  dated Status-history row — the acceptance is not re-litigated by editing this
  one.
- **Follow-up:** `OQ-0012` — the ACET token carries a `workflow` scope broader
  than BOOT-001 requires, since issue #1 section 7 authorizes no CI. Scope
  reduction is a **future work order**, non-blocking for BOOT-001. Recorded in
  [`open-questions.md`](../requirements/open-questions.md).

## Status history

| Date | Status | Changed by | Why |
|---|---|---|---|
| 2026-08-28 | **Proposed — UNACCEPTED, requires Owner decision** | Project Scribe | Initial record, remediating FR-01. No decision has been made by anyone. |
| 2026-08-28 | **Decided (Product Owner) — UNACCEPTED pending verification** | Recorded by the Project Scribe; **decided by the Product Owner** | First genuine external decision on this record. Direction decided: **ACET must be the only GitHub CLI identity reachable from this WSL environment** (option (a)). Acceptance withheld: verification has **not** established that the owner identity is unreachable — two `gh` configuration directories exist, the active identity is the ACET machine account, and the default configuration was deliberately not probed. `OQ-0007` stays open. |
| 2026-08-28 | **Attribution corrected — decision owner is the Human Owner (`Shalom2935`)** | Recorded by the Project Scribe; **confirmed by the Human Owner** | The row above attributed the decision to the Product Owner, because that is how it reached the repository. The Scribe recorded the authority delta as a fact and did not adjudicate it; the Engineering Lead escalated it. The **Human Owner confirmed directly, verbatim: "I confirm those are my decision."** Decision owner is therefore the **Human Owner**, with the Product Owner as the relaying/originating party. The previous row is preserved, not rewritten. |
| 2026-08-28 | **Accepted — scoped to the credential-boundary decision only** | Recorded by the Project Scribe; **accepted by the Human Owner** | The Owner performed the credential-boundary action and directed that "the resulting credential boundary" be recorded as the accepted ADR decision. **Accepted: the boundary policy** — ACET as the only reachable GitHub CLI identity, with the Owner's three constraints. **Not accepted, and not claimed: that the residual risk class is eliminated** — it is *reduced*. Evidence is **attestation plus three read-only corroborating facts**; the absence of the default configuration directory was **not** independently verified, because that path is denied by the guard's own secret-path rule. `OQ-0007` → **resolved pending confirmation by the three independent cycle-4 reviewers**, not closed. |

## Amendment history

This ADR is amended by dated entry, never by silent rewrite (`CLAUDE.md`
section 5).

| Date | Changed by | What changed and why |
|---|---|---|
| 2026-08-28 (second update, after the Owner's confirmation) | Project Scribe | (1) **Attribution corrected**: decision owner is the **Human Owner**, confirmed verbatim in session; the Product Owner is the relaying/originating party. Prior rows and the original authority note are **preserved**; the note is marked **resolved**, with its raising (Scribe), escalation (Engineering Lead), and closure (Owner's direct confirmation) recorded. (2) Recorded the **verification of 2026-08-28** — three read-only confirmed facts, and the explicit statement that the absence of the default configuration directory was **not** independently verified because the path is denied by the guard's own secret-path rule; this is **attestation plus corroboration, not proof**, and the cycle-4 reviewers assess it. (3) Moved the record to **`Accepted`, scoped to the credential-boundary decision only**, with the residual risk class recorded as **reduced, not eliminated**, including the residual the Owner accepted knowingly. (4) `OQ-0007` set to **resolved pending reviewer confirmation** rather than closed. (5) Raised `OQ-0012` (ACET token `workflow` scope broader than BOOT-001 needs) as a non-blocking follow-up. No prior text was rewritten; the superseded pending-verification section is preserved in full. |
| 2026-08-28 | Project Scribe | (1) Recorded the Product Owner's credential-boundary decision and, separately, the pending verification that keeps it unaccepted; the superseded "Decision: None" text is preserved verbatim in the Decision section. (2) **Redacted the host/account-specific operational recipe** per [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §3 — the command block, the identity-selecting variable name, the account handles and the permission payload are removed; the four conclusions they supported are restated in full and unchanged. (3) Added an explicit **server-enforced versus local defence-in-depth** subsection, because that distinction is the central lesson of three review cycles and this record is where it breaks down. (4) Marked `OQ-0011` resolved by ADR-0005 and updated the options table with the outcome column. No severity, conclusion, or option was softened. |

## Traceability

- Requirement ID(s): none — this is a repository-security/governance risk, not
  a product requirement.
- Quality attribute ID(s): `QA-0005` (privacy, security, recovery, and
  auditability), as it applies to the repository and its records.
- Open questions: `OQ-0007` — **decided and acted on by the Human Owner
  (2026-08-28, confirmed directly); resolved pending confirmation by the three
  independent cycle-4 reviewers**. `OQ-0011` — **Resolved** by
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md). `OQ-0012` —
  **open, non-blocking** (ACET token `workflow` scope). See
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).
- Findings: `FR-01` (Blocker), residual risk `R1`; escalates `SEC-01`;
  publication raised as `SEC-20`. Cycle-2 readings of the in-repo half differ
  (failure review §12.2 records it resolved; security review cites `SEC-10` and
  `SEC-11` and does not) — both agree this risk remains open and unaccepted.
  Cycle 3: the failure review re-verifies FR-01(a) as "Resolved — and materially
  widened" (§20.1/§20.2, 34 spellings denied) and **FR-01(b) as open and
  unaccepted**; the security review closes the cycle-2 identity findings
  (SEC-10, SEC-11) and does not re-open the class. Both readings now agree; the
  environment half is untouched by either.
- Work order: BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- Related decisions: [ADR-0002](ADR-0002-local-enforcement-policy.md) — the
  local enforcement policy that reduces, but cannot eliminate, this risk;
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) — the disclosure
  policy under which this record was redacted.
- Superseded ADR (if any): none.
