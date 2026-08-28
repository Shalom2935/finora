# Open Questions

Owned by the Project Scribe. An open question stays here, unresolved by
assumption, until the Owner or Product Owner answers it and the answer is
recorded (as a requirement update and/or an ADR).

> **2026-08-28 — the first genuine external decisions on this list.** The
> **Product Owner** answered `OQ-0008` and `OQ-0011` (both now **Resolved**) and
> decided the direction of `OQ-0007` (which stays **open**, because its
> acceptance is gated on a verification that has not been performed). Recorded
> in [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md),
> [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) and
> [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md)
> respectively. **`OQ-0009` and `OQ-0010` were not addressed and remain open** —
> silence is not an answer, and the Scribe has not inferred one.

> **2026-08-28, later the same day — two corrections to the note above, from
> the Human Owner directly. The note above is preserved as filed; it is
> resolved history, not an error.**
>
> 1. **Attribution.** Those are **Owner decisions**, not Product Owner
>    decisions. `OQ-0007` and `OQ-0011` were addressed to the **Human Owner**
>    and answered under a "PO DECISION" heading; the Scribe recorded that
>    authority delta as a fact and declined to adjudicate it, and the
>    Engineering Lead escalated it. The **Human Owner closed it by confirming
>    directly, verbatim: "I confirm those are my decision."** Decision owner for
>    `OQ-0007`, `OQ-0008` and `OQ-0011` is therefore the **Human Owner
>    (`Shalom2935`)**, with the Product Owner as the relaying/originating party.
>    This is what makes ADR-0004's and ADR-0005's `Accepted` status a rank-1
>    Owner decision (`CLAUDE.md` §2) rather than the **FR-09** self-certification
>    failure mode.
> 2. **`OQ-0007` — the Owner has acted.** The credential-boundary action has
>    been performed and verification evidence recorded. `OQ-0007` moves to
>    **resolved pending confirmation by the three independent cycle-4
>    reviewers** — **not** closed. The evidence is **attestation plus read-only
>    corroboration, not independent filesystem proof**; see
>    [OQ-0007 below](#oq-0007--credential-boundary-decided-acted-on-and-resolved-pending-reviewer-confirmation).
>
> **`OQ-0009` and `OQ-0010` are still not addressed.** `OQ-0012` is newly
> opened, non-blocking.

> **2026-08-28, later still — two further corrections from the Human Owner
> directly. Both notes above are preserved as filed; neither is rewritten.**
>
> 1. **`OQ-0008` is RE-DECIDED, not merely resolved.** The answer recorded in
>    [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)
>    was corrected by the Owner the same day. The **ACET Delivery Controller**
>    (the ACET Engineering Lead acting in that capacity) is now **both
>    Accountable and Responsible** for merging an internal PR into `develop`;
>    the three independent reviewers are **Consulted**; the **Human Owner is
>    Informed only and is explicitly not a gate**. **A PR targeting `develop`
>    must never require Human Owner review or Human Owner merge.** The Delivery
>    Controller is **active now** — the deferral to a "BOOT-002" is superseded
>    and no such work order exists or is awaited. **`main` is unchanged: the
>    Human Owner merges it, and no agent ever may.** See
>    [OQ-0008 below](#oq-0008--no-accountable-merger-for-develop--resolved-2026-08-28-re-decided-the-same-day).
> 2. **`OQ-0011`'s answer is partly superseded.** ADR-0005 **§2** — "no push
>    before final independent PASS" — is replaced by a **continuous-integration
>    lifecycle**: commit frequently, push continuously, open the draft PR early,
>    review **the PR**, rerun the reviews after each fix, and gate **only the
>    merge into `develop`**. **ADR-0005's disclosure clauses (§1, §3, §4, §5)
>    remain fully in force**, and §3 now binds at **every** push. See
>    [OQ-0011 below](#oq-0011--publishing-adr-0003-in-a-public-repository--resolved-2026-08-28-2-of-the-answer-superseded-the-same-day).

| ID | Question | Addressed to | Raised by | Raised in | Status |
|---|---|---|---|---|---|
| OQ-0001 | Is Finora single-user only, or should household/multi-user use be considered? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0002 | Single currency only, or multi-currency support? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0003 | Is multi-device/multi-session use in scope for the MVP, and if so, what consistency guarantees are expected? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0004 | What distinguishes a "subscription" from a general "recurring expense" for tracking purposes? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0005 | What does "avoid reckless decisions" concretely mean — a warning, a hard block, a spending limit, something else? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0006 | What target platform(s) (web, mobile, desktop) is the MVP expected to run on? | Product Owner | Requirements Engineer | BOOT-001 | Open |
| OQ-0007 | An admin-capable GitHub identity is reachable from the agent's shell via a single ordinary `Bash` call, and an admin identity can delete the branch protection that the QA and security reviews both rely on as the authoritative control. Does the Owner (a) scope that credential out of the agent's reach, (b) explicitly accept the risk with rationale, or (c) take some middle path? | **Owner only** — relayed by the Product Owner 2026-08-28, **confirmed by the Human Owner the same day** | Failure Reviewer (FR-01), recorded by Project Scribe | BOOT-001 | **Resolved 2026-08-28 by the Human Owner — PENDING confirmation by the three independent cycle-4 reviewers.** Boundary decided (option (a)) **and acted on**; recorded as `Accepted` in [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) **for the boundary decision only** — residual risk class reduced, not eliminated. Evidence is attestation plus read-only corroboration, **not** independent filesystem proof. |
| OQ-0008 | Who is Accountable for merging a PR into `develop`? The RACI row has no `A` and no `R`, `CLAUDE.md` section 9 forbade any agent from merging there, and issue #1 section 5.G deliberately declines `CODEOWNERS` so the Owner is not pulled into every internal PR — so every work order then terminated in a PR nobody was both authorized and assigned to merge. | Owner / Product Owner | Failure Reviewer (FR-08), recorded by Project Scribe | BOOT-001 | **Resolved 2026-08-28 by the Human Owner, then RE-DECIDED by the Human Owner the same day.** Current answer: **ACET Delivery Controller = A and R**, reviewers Consulted, **Human Owner Informed only and not a gate**, role **active now** — [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), superseding amendment. |
| OQ-0009 | Should the independent security review be folded into the work-order acceptance criteria? The Definition of Done mandates it, but issue #1 section 8 criterion 14 asks only for a QA report and a failure-review report, so security findings map to no acceptance criterion. | Product Owner | Failure Reviewer (FR-15), recorded by Project Scribe | BOOT-001 | Open |
| OQ-0010 | The `work-order` and `decision-request` GitHub labels declared by the issue templates do not exist in the repository. Does the Owner create them, or does a follow-up work order authorize an agent to? | Owner | Failure Reviewer (FR-19), recorded by Project Scribe | BOOT-001 | Open |
| OQ-0011 | `Shalom2935/finora` is a **public** repository. Committing and pushing BOOT-001 therefore publishes [`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md) — a description of a weakness in the Owner's own workstation configuration — to anyone on the internet. Does the Owner (a) publish it as written, (b) reduce the in-repo record to a minimal pointer and convey the specifics privately, or (c) hold the push until the credential is scoped out of the agent's reach? | **Owner only** — relayed by the Product Owner 2026-08-28, **confirmed by the Human Owner the same day** | Security Reviewer (SEC-20), recorded by Project Scribe | BOOT-001 | **Resolved 2026-08-28 by the Human Owner** — [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md). **Partly superseded the same day:** §2's push gate is replaced by the continuous-integration lifecycle; **§1, §3, §4 and §5 remain fully in force**, with §3 now binding at every push. |
| OQ-0012 | The ACET machine account's GitHub token carries a `workflow` scope. BOOT-001 needs no CI — issue #1 section 7 authorizes none — so the scope is broader than the work order requires. Should a future work order reduce the token's scope to the minimum the automation actually needs? | Owner | Engineering Lead (credential-boundary verification, 2026-08-28), recorded by Project Scribe | BOOT-001 | **Open — non-blocking.** Not a BOOT-001 blocker; a scope-reduction candidate for a future work order. See [below](#oq-0012--acet-token-scope-is-broader-than-boot-001-requires). |

## Blocking questions

**No question on this list is currently blocking.** `OQ-0007`, `OQ-0008` and
`OQ-0011` were all blocking until 2026-08-28 and were all resolved by the
**Human Owner** on that date. `OQ-0007` is **resolved pending confirmation by
the three independent cycle-4 reviewers** — the reviewers can return it to
blocking, and until they have confirmed it, no completion claim may lean on it.
All three sections are kept below, with the answers recorded, rather than
deleted.

A blocking question is not a "detail to settle later", and no agent may resolve
one by assumption (`CLAUDE.md` section 2).

### The authority note — RESOLVED 2026-08-28 by the Owner's direct confirmation

Preserved as filed, because it is resolved history rather than an error:

> **A recorded authority note.** `OQ-0007` and `OQ-0011` were addressed to the
> **Human Owner**. They were answered by the **Product Owner**. The Scribe records
> that delta as a fact and does not adjudicate it: the Human Owner is Informed,
> and in `OQ-0007`'s case the pending verification leaves a natural point at which
> the Owner can confirm.

**How it was closed.** Raised by the **Project Scribe** (recorded, not
adjudicated), escalated by the **Engineering Lead**, and **closed by the Human
Owner**, who confirmed directly and verbatim: **"I confirm those are my
decision."** Decision owner for `OQ-0007`, `OQ-0008` and `OQ-0011` is the
**Human Owner (`Shalom2935`)**; the Product Owner is the relaying/originating
party.

**Why it mattered.** `CLAUDE.md` section 2 ranks Owner decisions captured in an
approved artifact **first**, above requirements, ADRs, work orders, and
evidence, and section 1 reserves risk, privacy, and material scope authority to
the Owner. Without the confirmation, ADR-0004's and ADR-0005's `Accepted`
statuses would have rested on a relay of a decision addressed to the Owner —
the shape **FR-09** was filed against. **The confirmation is what makes those
statuses legitimate rather than self-certified.** See
[ADR-0003 §"The authority note, and how it was closed"](../decisions/ADR-0003-github-identity-escalation-risk.md#the-authority-note-and-how-it-was-closed),
[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md#decision-authority-recorded-escalated-and-confirmed)
and
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md#decision-authority-recorded-escalated-and-confirmed).

### OQ-0007 — credential boundary: decided, acted on, and resolved pending reviewer confirmation

Recorded in full as
[`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md), status
**Accepted (Human Owner, 2026-08-28) — scoped to the credential-boundary
decision only**. Source evidence: **FR-01 (Blocker)** and residual risk **R1**
in
[`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md);
it escalates **SEC-01** in
[`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md).

**What the Human Owner decided, 2026-08-28** (relayed by the Product Owner,
confirmed by the Owner the same day as the Owner's own decision):

> **ACET must be the only GitHub CLI identity reachable from this WSL
> environment.**

with three constraints that are part of the decision: it is **UNACCEPTED until
verification proves the owner identity is unreachable from the automation
environment**; **no token may be retrieved or printed while verifying**; and the
resulting credential boundary becomes the **accepted** ADR position **once
verified**. That is option (a) from ADR-0003's table.

**The Owner has since acted.** The default GitHub CLI configuration directory
was moved aside, so that an ACET-specific configuration directory is the only
one the automation environment resolves by default. The Engineering Lead
gathered the evidence **read-only**; **no token was retrieved or printed**.

**Confirmed:**

1. The CLI reports **exactly one** logged-in account — the ACET machine account
   (`acet534bot-stack`) — resolved from an ACET-specific configuration
   directory, and reports it as the **active** account. Its token is masked by
   the CLI itself and was never retrieved.
2. A read-only query of this repository's `permissions` object for that
   identity returns **`admin: false`** and `maintain: false`, with `pull`,
   `push` and `triage` true — write, not admin, exactly as `CLAUDE.md`
   section 1 specifies.
3. **No token-bearing environment variable is set** — the three environment
   variables through which the GitHub CLI accepts a token directly were all
   confirmed unset.

**Not independently confirmed, and stated rather than glossed.** The Engineering
Lead **could not directly verify the absence of the default configuration
directory**: inspecting that path is blocked by the guard's own secret-path
rule — **correct behaviour, not a defect** — and rephrasing around a denial is
prohibited. Verification therefore rests on the **Owner's attestation** plus the
three confirmed facts above.

> **This is attestation plus corroboration, not independent filesystem proof.**
> Nobody observed the default configuration directory to be gone. **The three
> independent cycle-4 reviewers must assess whether this satisfies the Owner's
> own `OQ-0007` condition — "verification proves the owner identity is
> unreachable from the automation environment".** That is why this question is
> **resolved pending their confirmation** and not flatly closed: nothing here
> closes on any role's word but the filing role's re-verification.

**A residual the Owner accepted knowingly.** Moving the directory aside defeats
the **default-fallback** escalation path — the one that made this a single
ordinary command. The credential **still exists on disk** and would be reachable
by explicitly pointing the identity-selecting configuration at the moved
directory; the local guard now denies that as **its own denial class**, which is
a mitigation and not a proof (the guard is client-side, in-repo, and
self-modifiable — [`ADR-0002`](../decisions/ADR-0002-local-enforcement-policy.md)
§3). **Fully eliminating the risk class means the credential not living in this
environment at all.** What ADR-0003 records as `Accepted` is therefore the
**boundary decision itself**, with the residual risk class **reduced, not
eliminated**.

**Superseded position, preserved (2026-08-28, earlier the same day).** Before
the Owner acted, this section read as follows. It was accurate when written and
is kept as history rather than deleted:

> **Why this question is still open.** The precondition is not met. As of
> 2026-08-28 the environment contains **two `gh` configuration directories** — the
> default one, and an ACET-specific one selected by an environment variable. The
> active identity is the ACET machine account. **The owner credential is therefore
> still present and still reachable**, so "ACET is the only reachable identity" is
> not yet true.
>
> **How that was established, and what it does not claim.** The default
> configuration's identity was **deliberately not probed**: doing so requires the
> identity manipulation the guard denies by design and that no work order
> authorizes. Reachability is inferred from **the directory's existence**, not
> from authenticating as it. No credential value was read or printed. That is a
> weaker basis than a direct probe and is recorded as such — but it is sufficient
> in the conservative direction, because the decision requires that *nothing else*
> be reachable, and a second configuration being present means that has not been
> demonstrated.
>
> **The decision and the verification are two different things and neither stands
> in for the other.** A decided direction does not change an environment. Until
> the verification is of record, nobody has accepted this risk, ADR-0003 is not
> `Accepted`, and BOOT-001 should not be reported complete. The in-repo hook
> hardening recorded in
> [`ADR-0002`](../decisions/ADR-0002-local-enforcement-policy.md) reduces the
> likelihood of an accidental escalation but cannot eliminate it: the credential's
> reachability is an environment fact that no repository change removes.

**What is still true from that text:** the in-repo hook hardening reduces but
cannot eliminate this risk class, and no repository change removes a credential
that lives outside the repository.

**Cycle-2 note (2026-08-28), recorded because the two reports read the in-repo
half differently — now superseded by cycle 3, and kept as history.** The failure
review recorded FR-01(a) as **Resolved** (§12.2) while the security review judged
the in-repo half **not fixed**, citing SEC-10 (Critical) and SEC-11 (High). In
cycle 3 that divergence closed: the security review closes SEC-10 and SEC-11
(§10.2) and the failure review re-verifies FR-01(a) as "Resolved — and materially
widened" (§20.2). **Both now agree on the in-repo half, and both still record
FR-01(b) — the environment half — as open and unaccepted.** The Scribe records
both readings and adjudicates neither; the divergences are listed in
[`ADR-0002` §5](../decisions/ADR-0002-local-enforcement-policy.md#5-verified-divergences-between-this-policy-and-the-shipped-guard).

**Separate question, same ADR:** whether ADR-0003 is *published as written* in
this public repository was `OQ-0011`, below. It is now **Resolved** by
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) —
which does **not** resolve this question.

### OQ-0008 — no accountable merger for `develop` — **RESOLVED 2026-08-28, RE-DECIDED the same day**

> **Re-decided 2026-08-28 by the Human Owner, directly.** The answer first
> recorded below is **no longer the answer**. It is preserved unrewritten,
> because a question that was decided one way and then re-decided by the same
> authority is exactly the kind of thing a record must not quietly flatten.
>
> **The current answer:**
>
> | Target | Accountable | Responsible | Consulted | Informed |
> |---|---|---|---|---|
> | Merge to `develop` | **ACET Delivery Controller** | **ACET Delivery Controller** (the ACET Engineering Lead acting in that capacity) | independent QA, Security and Failure reviewers | **Human Owner — informed only, explicitly NOT a gate**; Product Owner |
> | Merge to `main` | **Human Owner** | **Human Owner** | — | — |
>
> - **PRs targeting `develop` are internal and must never require Human Owner
>   review or Human Owner merge.**
> - Once all required checks and independent reviews **PASS**, the Delivery
>   Controller **must** update the PR body with final evidence, mark the PR
>   ready, merge into `develop` with the repository-approved merge method,
>   verify `develop` advanced as expected, verify `main` is unchanged, and report
>   the completed integration.
> - **The Delivery Controller is active now.** The "installed by BOOT-002"
>   deferral recorded below is superseded; no such work order exists or is
>   awaited.
> - **`main` is untouched by the correction:** the Human Owner merges it via a
>   production release PR, and **no agent may ever merge `main`** — absolute and
>   unwaivable.
>
> Recorded in
> [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)'s
> dated superseding section and Status history. **The text below is the record
> as first filed on 2026-08-28.**

Source evidence: **FR-08** in the failure review, which also corrects a factual
error in [`docs/quality/BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md)
— that report's acceptance-criterion-2 check asserts "RACI has exactly one 'A'
per row", and the "Merge PR into `develop`" row had none. Correcting the QA
report is its author's call, not the Scribe's; the discrepancy is noted here so
the two records do not silently disagree.

**Answered by the Human Owner on 2026-08-28** — relayed by the Product Owner
and confirmed by the Owner the same day ("I confirm those are my decision") —
recorded in
[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md):

| Target | Accountable | Responsible | Consulted | Informed |
|---|---|---|---|---|
| Merge to `develop` | **Product Owner** | **ACET Engineering Lead acting as Delivery Controller** | independent QA, Security and Failure reviewers | Human Owner |
| Merge to `main` | **Human Owner** | **Human Owner** | — | — |

with two absolutes: **agents may never merge `main`**, and **the Owner must not
be required for routine `develop` integration**. The second is the explicit
rejection of one of the two answers this question recorded as plausible.

~~**The Delivery Controller is installed by BOOT-002, not by BOOT-001.** Until
then, direct PR merge stays **denied** to every agent — `CLAUDE.md` section 9
and the local guard are unchanged on that point. An accountability decision on
paper does not confer a capability, and conferring it inside BOOT-001 would be
the scope expansion `CLAUDE.md` section 9 prohibits.~~
**Superseded 2026-08-28 by the Human Owner** — see the callout at the top of
this section. The Delivery Controller is **active now**; there is no BOOT-002 and
nothing is awaited. [`docs/governance/raci.md`](../governance/raci.md) carries
the corrected rows.

### OQ-0011 — publishing ADR-0003 in a public repository — **RESOLVED 2026-08-28, §2 of the answer superseded the same day**

> **Amended 2026-08-28 by the Human Owner, directly.** **ADR-0005 §2 — "no push
> is permitted before final independent PASS" — is superseded** by a
> continuous-integration lifecycle: builders commit frequently and push
> continuously, a draft PR to `develop` is opened after the first meaningful
> push and kept updated, QA/Security/Failure review **the PR**, findings route to
> the responsible implementation agents, the reviews rerun after each fix, and
> **only the merge into `develop` is gated**.
>
> **The disclosure clauses are untouched and remain fully in force:** §1 (Finora
> stays public), §3 (remove host/account-specific operational detail), §4 (keep
> the controls and regression tests public) and §5 (security never depends on
> hiding the hook implementation). **§3 now binds at every push**, not once
> before a final one — and the dependency below, that each reviewer redacts its
> **own** report, is correspondingly more urgent. The cost of the change —
> publication precedes those redactions — is recorded in ADR-0005's amendment
> and was accepted by the Owner.
>
> **Point 2 in the numbered list below is therefore history.** It is preserved
> unrewritten; points 1 and 3–5 are current.

**Answered by the Human Owner on 2026-08-28** — relayed by the Product Owner
and confirmed by the Owner the same day ("I confirm those are my decision") —
recorded in
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md). The
answer is not any of the three options below verbatim:

1. **Finora remains public.** Visibility is not changed.
2. ~~**No push is permitted before final independent PASS.** The push, not the
   PR and not the merge, is the publication event — so the push is gated on all
   three independent reviews returning PASS.~~ **Superseded 2026-08-28** — see
   the callout above. Reviews gate the **merge into `develop`**, not the commit,
   the push, or the draft PR.
3. **Remove host/account-specific operational details that provide no public
   value** — the reproducible construction, machine paths, and step-by-step
   sequences whose only use is against this workstation.
4. **Keep generic security controls and regression tests public** — the guard,
   the fixtures, the denial classes, the governance rules.
5. **Security must never depend on hiding the hook implementation.**

**What was actually redacted, and what was deliberately kept.** In
[ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) the command
block, the identity-selecting variable name, the account handles and the
permission payload are gone; the risk **class**, the permission asymmetry, the
"single ordinary `Bash` call" property and the reason the credential boundary
matters are all kept, unchanged and unsoftened, so `OQ-0007` stays decidable.
Nothing was removed from the guard, the fixture suite, or any policy document.

**A dependency this question leaves behind.** The same detail appears in all
three review reports, which **the Scribe may not edit**. Each reviewer redacts
its own report in the next review cycle; until that happens the redaction is
partial and the change set still carries the mechanism. This is tracked in
[`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md) so it is not
forgotten between cycles. ~~It is a precondition of the push gate in point 2
having its intended effect.~~ **Since 2026-08-28 there is no push gate behind
it** — the branch is pushed continuously, so the detail is already public and
the redaction is owed at the next cycle rather than before a future push.

**The record below is preserved as filed**, because the reasoning the decision
was taken against is part of the audit trail.

---

Source evidence: **SEC-20** in
[`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md)
(cycle 2). The repository facts are recorded independently in two reports, both
from read-only `GET` calls: the security review's section 9.1
(`gh api repos/Shalom2935/finora --jq '{visibility,private}'` →
`{"visibility":"public","private":false}`, and both `main` and `develop`
`protected: true`) and the QA report's section C2.0 (same `visibility: public`).
**The Project Scribe did not re-run these probes**; they are quoted from the
reports that ran them.

**What is at stake.** SEC-20 confirms that ADR-0003 contains **no token, key,
password, or credential value** — it is compliant with
[`docs/security/secrets-policy.md`](../security/secrets-policy.md) on that
point, and the security review calls it "the right artifact, well made". The
question is not secret leakage. It is that ADR-0003 accurately describes, in a
world-readable repository, how an admin-capable GitHub identity is reachable
from a shell on the Owner's workstation. Exploiting it requires local access to
that machine, so this is not remotely exploitable — but `CLAUDE.md` section 6
aims at exactly this category ("never commit … private environment dumps"), and
publication is effectively irreversible once pushed to a public repository.

**A timing point the Owner should see, flagged by the Scribe and not by a
reviewer.** SEC-20's own recommended disposition is to keep the ADR and "make
the publication explicit in the PR body so the Owner decides knowingly" — but
in a public repository the text is readable as soon as the branch is **pushed**,
which is before any PR body is read. So option (a) is effectively taken by
default the moment the work branch is pushed, whereas options (b) and (c)
require a decision *beforehand*. That ordering is why this question is marked
BLOCKING rather than "answer at merge time". It is an observation about
sequence, not an argument for any option.

**Options, presented unranked — this is the Owner's call.** Choosing here would
be the self-certification failure FR-09 was filed against, so no option below is
recommended.

| Option | What it means | Consequence the Owner should weigh |
|---|---|---|
| **(a) Publish ADR-0003 as written** | The record stays exactly as filed, in the public repository, and the PR body says plainly that merging publishes it. | Maximum reviewability and the strongest audit trail; the mechanism is legible to anyone who reads the repository, including people the Owner did not intend to inform. |
| **(b) Reduce the in-repo record to a minimal pointer** | The repository keeps a dated, unaccepted record that *an* admin-capable credential is reachable from the agent's shell and that OQ-0007 is open, with the mechanism, the variable name, and the permission payload conveyed to the Owner through a private channel. | **This does not remove the mechanism from the change set.** The same facts appear in [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) (FR-01) and [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) (SEC-01, SEC-10, SEC-20), which are their authors' records and are **not** edited by the Scribe or an implementer. Choosing (b) therefore also requires deciding what happens to those reports, and that decision is not the Scribe's. The security review also warns that the Owner "cannot decide OQ-0007 without the mechanism", so (b) must not reduce the record below what makes OQ-0007 decidable. |
| **(c) Hold the push until the credential is scoped** | Nothing is pushed until OQ-0007 has been answered along the lines of its option (a) — the agent's environment can no longer resolve an admin identity — after which the disclosure describes a condition that no longer exists. | Couples this question to OQ-0007 and delays the draft PR, which is currently the only channel by which the Owner sees any of this. Both the failure review (§12.7) and the security review (§9.8) judge that a draft PR creates no new exposure and is the correct escalation channel. Note precisely what the security review asks for: not that publication be avoided, but that the PR "disclose that the repository is public and that merging publishes ADR-0003 (SEC-20)" — it routes the choice to the Owner rather than making it. Neither report treats (c) as excluded, and neither recommends it. |

**Relationship to OQ-0007.** They are distinct questions and must not be
collapsed. OQ-0007 asks what to do about the *risk*; OQ-0011 asks what to do
about *publishing the description of it*. Answering one does not answer the
other, except under option (c), which deliberately sequences them.

**What the Scribe had not done, at the time this question was open.** ADR-0003's
substance was unchanged: no option pre-empted, no wording softened, no
cross-reference added that implied a choice. Recording a question is not
answering it. **That position ended on 2026-08-28, when the answer arrived — via
the Product Owner, and confirmed the same day by the Human Owner as the Owner's
own decision.** The redaction ADR-0003 has now received is the *execution of the
answer*, dated and recorded in that file's Amendment history — not an
anticipation of it.

## Non-blocking questions the Scribe must not answer

**Neither `OQ-0009` nor `OQ-0010` was addressed by the 2026-08-28 decisions.
Both remain open.** Silence on a question is not an answer to it, and the Scribe
has inferred nothing from the fact that other questions were answered in the
same message. `OQ-0012` was opened on 2026-08-28 and is likewise unanswered.

### OQ-0009 — the security review formally blocks nothing

Source evidence: **FR-15** in the failure review. The Definition of Done
mandates an independent security review, but issue #1 section 5.H defines no
security-report template and section 8 criterion 14 asks only for "an
independent QA report and failure-review report" — so the findings in
[`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md)
map to no acceptance criterion. That is now three cycles of findings: two
**Critical** in cycle 1; one **Critical** plus three **High** in cycle 2; and
one **High** (`SEC-25`) in cycle 3, which is the finding the cycle-3 security
verdict turns on.

The same omission appears once more, in `CLAUDE.md` section 8, whose completion
checklist requires "a QA verdict and a failure-review verdict" and not a
security verdict — it mirrors the approved issue text. **The Scribe has not
changed that line**: it tracks issue #1 section 8, and amending the approved
acceptance criteria is precisely the Product Owner decision this question asks
for. Independently of the answer, the security verdict will still reach the PR:
[`docs/quality/evidence-policy.md`](../quality/evidence-policy.md) requires all
three verdict lines to be quoted, and
[`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md)
carries a section for each.

What the Scribe has done, inside BOOT-001's existing scope: added
[`docs/quality/SECURITY-REVIEW-TEMPLATE.md`](../quality/SECURITY-REVIEW-TEMPLATE.md)
so the next security review is comparable to this one, and a matching row in
[`docs/quality/evidence-policy.md`](../quality/evidence-policy.md).

What the Scribe has **not** done and cannot do: **issue #1 section 8 is the
Product Owner's approved text.** Only the Product Owner can fold the security
review into the acceptance criteria for future work orders. Until they do, the
Definition of Done (a repository governance document) and the approved work
order's section 8 pull in different directions, which is itself a `CLAUDE.md`
section 2 "sources conflict" condition.

### OQ-0010 — missing GitHub labels

Source evidence: **FR-19**. `.github/ISSUE_TEMPLATE/work-order.md` declares
`labels: work-order` and `.github/ISSUE_TEMPLATE/decision-request.md` declares
`labels: decision-request`; `gh label list` shows neither exists. Escalation
issues will therefore be created unlabelled and will not be filterable.

**The labels have deliberately not been created.** `gh label create` is a
GitHub mutation, and issue #1 section 7 prohibits "GitHub repository
visibility, collaborator, ruleset, branch, default-branch, or permission
changes" without clearly authorizing label creation. Either the Owner creates
the two labels, or a follow-up work order authorizes an agent to — that is a
scope call, not a Scribe call.

### OQ-0012 — ACET token scope is broader than BOOT-001 requires

**Opened 2026-08-28. Non-blocking; not a BOOT-001 defect.**

Source: the credential-boundary verification recorded in
[`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md). While
confirming that the ACET machine account is not administrative on this
repository, the Engineering Lead observed that the account's GitHub token
carries a **`workflow`** scope.

**Why it is worth recording.** BOOT-001 needs no CI: issue #1 section 7
authorizes none, and `CLAUDE.md` section 9 forbids adding a CI workflow without
an explicit work order. A `workflow` scope is therefore broader than anything
this work order requires, which is a least-privilege gap
(`CLAUDE.md` section 6) rather than a live exposure.

**Why it is not a blocker.** It grants no repository-administration capability;
the read-only permission check for this repository returns `admin: false` and
`maintain: false`. Nothing in BOOT-001 exercises it, and reducing a token's
scope is a **credential-administration action outside this repository** —
neither BOOT-001 nor any agent is authorized to perform it.

**The question:** does a future work order reduce the ACET token's scope to the
minimum the automation actually needs, and what is that minimum once CI is
eventually authorized? That is an Owner scope-and-cost call, not a Scribe call.

## Adding a question

Append a row with a new sequential `OQ-XXXX` ID, who it is addressed to, who
raised it, and which work order/context raised it. Do not delete a resolved
question — change its status to `Resolved` and link the resolving ADR or
requirement update. Mark a question **BLOCKING** only when proceeding would
require resolving it by assumption.
