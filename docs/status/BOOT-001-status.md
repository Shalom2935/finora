# Status: BOOT-001 — Finora governance and Claude Code operating system

- **Work order:** [#1](https://github.com/Shalom2935/finora/issues/1)
  (authoritative; mirrored at
  [`docs/work-orders/BOOT-001-governance.md`](../work-orders/BOOT-001-governance.md),
  last synced 2026-08-28)
- **Branch:** `wo/BOOT-001-governance` — **committed and pushed**. Checkpoint
  commit `3193032a252e87b97d9dd531085521265bfb57af`.
- **PR:** **draft [#2](https://github.com/Shalom2935/finora/pull/2) → `develop`,
  open.** A living artifact, updated across review cycles.
- **Phase:** **in review / remediation — three cycles complete; cycle 4 in
  progress**, now running under the continuous-integration lifecycle
- **Merge-ready:** **No.** The merge into `develop` is gated on all required
  checks and independent reviews passing; three reviews returned FAIL in cycle 3
  and cycle-4 re-review has not run.
- **Push-permitted:** **Yes — and no longer a gate at all.** Superseded
  2026-08-28: commits, pushes and draft-PR creation on a `wo/*` branch are not
  gated by reviews; **only the merge into `develop` is**
  ([ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md)
  amendment; ADR-0005 §1/§3/§4/§5 remain fully in force).
- **Who merges:** the **ACET Delivery Controller**, on PASS. **Not the Human
  Owner** — an internal PR to `develop` never requires Owner review or Owner
  merge ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md),
  as amended). `main` remains the Human Owner's alone, and **no agent may ever
  merge it**.
- **Last updated:** 2026-08-28 by Project Scribe (third update that day: two
  **Human Owner corrections** recorded — the continuous-integration lifecycle,
  and merge authority for `develop` — together with the checkpoint commit and
  draft PR #2)

## Summary

BOOT-001's deliverables are implemented in the working tree of
`wo/BOOT-001-governance` — governance docs, `CLAUDE.md`, Claude Code
configuration and hooks, 13 subagent role definitions, the Draft
product/requirements baseline, the architecture boundary ADR, GitHub templates,
and the secrets/evidence policy.

**Three full remediation-and-review cycles have now run. In cycle 3 all three
independent reviews returned FAIL again, each on a different narrow High
finding.** BOOT-001 is **not complete and not merge-ready**, and nothing in this
entry should be read as a completion claim. (The phrase "not push-permitted",
which this paragraph previously carried, was superseded on 2026-08-28: pushing is
no longer gated — **merging into `develop` is**.)

**An external decision was received on 2026-08-28** — the first this work order
has had. It closes `OQ-0008` and `OQ-0011`, decides the credential boundary
behind `OQ-0007`, and authorizes **one final architecture-remediation cycle**.
It reached the repository through the Product Owner and was **confirmed the
same day by the Human Owner (`Shalom2935`) as the Owner's own decision**; the
Owner has since **acted** on the credential boundary. See
[Owner decision, 2026-08-28](#owner-decision-2026-08-28-relayed-by-the-product-owner)
below.

**Two further Human Owner corrections were received on 2026-08-28**, after the
update above, and are recorded in full below under
[Human Owner corrections, 2026-08-28](#human-owner-corrections-2026-08-28-continuous-integration-and-develop-merge-authority).
They change *how BOOT-001 reaches `develop`*, not whether it is done: the work
branch is now **committed and pushed** (checkpoint
`3193032a252e87b97d9dd531085521265bfb57af`) with **draft PR
[#2](https://github.com/Shalom2935/finora/pull/2)** open, reviews run **against
the PR**, and the **ACET Delivery Controller** — not the Human Owner — merges
`develop` once everything passes. **BOOT-001 is still not merge-ready**, and
nothing in those corrections is a completion claim.

**Cycle 4 is in progress.** A `platform-engineer` is concurrently replacing the
hook architecture — moving from literal dangerous-option matching to a
**fail-closed command allowlist with explicit argv grammars**, recorded as
[ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md). The Scribe's
half of cycle 4 — recording the decisions and reconciling the records against
cycle-3 reality — is what this update contains, together with a **second,
later-the-same-day record correction**: the decision attribution moved to the
**Human Owner** after direct confirmation, and the `OQ-0007` credential-boundary
verification was recorded **with its limits stated**.

The cycle-3 reviews are the strongest of the three, and the reports say so
themselves: the failure review records **29 of the 30** cycle-1/cycle-2 findings
resolved or correctly escalated, the security review records all four cycle-2
blockers closed and 22 of 24 prior findings resolved **with no regression**, and
the QA report records all thirteen prior QA findings resolved. All three
nevertheless returned **FAIL**, each on a *different* narrow High found by
testing a spelling the previous cycle had not tried — `SEC-25`, `FR-31`,
`QA-20`. That convergence is itself the argument for the architecture change:
enumerating dangerous spellings has not converged in three attempts.

**A further re-review by all three reviewer roles is required before any
completion claim.** Each report states that its findings close only when the
role that filed them re-verifies them against its own recorded reproductions —
not on an implementer's, the Scribe's, or another reviewer's word. The QA report
is explicit that its own contrary measurements do **not** close another role's
finding.

The issue defines no phases. An earlier version of this entry described
"Phase 1 of BOOT-001" — that decomposition was never authorized by issue #1 and
has been removed (FR-16). "Cycle 1 / 2 / 3 / 4" below refer to **review
cycles**, which the reports themselves define; they are not work-order
milestones.

## Owner decision, 2026-08-28 (relayed by the Product Owner)

Received as a binding decision, recorded here and in the ADRs named. **The
Scribe records these; it did not make them.** The decision reached the
repository through the **Product Owner** and was **confirmed the same day by the
Human Owner (`Shalom2935`)** as the Owner's own — see
[Authority note — RESOLVED](#authority-note--resolved-2026-08-28-by-the-owners-direct-confirmation).

| Question | Outcome | Recorded in |
|---|---|---|
| **`OQ-0011`** — publication in a public repository | **CLOSED.** Finora **remains public**; ~~**no push before final independent PASS**~~ (**superseded later the same day** — see the corrections section below; ADR-0005 §2 only); **remove host/account-specific operational details that provide no public value**; **keep generic security controls and regression tests public**; **security must never depend on hiding the hook implementation**. **The last three clauses are fully in force.** | [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) |
| **`OQ-0008`** — merge authority | **CLOSED — and RE-DECIDED later the same day; see the corrections section below.** As first recorded: `develop`: ~~A = Product Owner, R = ACET Engineering Lead as Delivery Controller~~; **C = independent QA / Security / Failure reviewers**; **I = Human Owner**. `main`: **R and A = Human Owner**. **Agents may never merge `main`.** **The Owner must not be required for routine `develop` integration.** **Current answer: the ACET Delivery Controller is both A and R, and is active now.** | [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) |
| **`OQ-0007`** — credential boundary | **Decided and ACTED ON.** **ACET must be the only GitHub CLI identity reachable from this WSL environment**; no token retrieved or printed while verifying. The Owner performed the action; the **boundary decision** is recorded as `Accepted`, with the **residual risk class reduced, not eliminated**. The question is **resolved pending confirmation by the three independent cycle-4 reviewers** — not closed. | [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) |
| Architecture remediation | **One final architecture-remediation cycle authorized.** Hook moves to a fail-closed command allowlist with explicit argv grammars. | [ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md) |

**`OQ-0009` and `OQ-0010` were not addressed and remain open.** Silence on a
question is not an answer to it, and nothing has been inferred from the fact
that other questions were answered in the same message. **`OQ-0012`** (ACET
token `workflow` scope) was opened the same day, non-blocking.

### Authority note — RESOLVED 2026-08-28 by the Owner's direct confirmation

Preserved as filed, because it is resolved history rather than an error:

> **Recorded authority note.** `OQ-0007` and `OQ-0011` were addressed to the
> **Human Owner**; they were answered by the **Product Owner**. The Scribe records
> that delta as a fact and does not adjudicate it. The Human Owner is Informed,
> and `OQ-0007`'s pending verification leaves a natural point at which the Owner
> can confirm.

**How it closed.** Raised by the **Project Scribe** (recorded, not adjudicated),
escalated by the **Engineering Lead**, and **closed by the Human Owner**, who
confirmed directly and verbatim: **"I confirm those are my decision."**
Decision owner for `OQ-0007`, `OQ-0008` and `OQ-0011` is the **Human Owner
(`Shalom2935`)**; the Product Owner is the relaying/originating party. Each ADR
carries a **dated Status-history row** for the correction; no prior row was
rewritten.

**Why it is load-bearing.** `CLAUDE.md` §2 ranks Owner decisions captured in an
approved artifact **first**, and §1 reserves risk, privacy, and material scope
authority to the Owner. **The confirmation is what makes ADR-0004's and
ADR-0005's `Accepted` status legitimate rather than self-certified** — which is
exactly the failure mode **FR-09** was filed against.

### `OQ-0007` — decided, acted on, and what the verification does and does not show

**The Owner acted.** The default GitHub CLI configuration directory was moved
aside, so that an ACET-specific configuration directory is the only one the
automation environment resolves by default. Evidence was gathered **read-only**
by the Engineering Lead; **no token was retrieved or printed**.

**Confirmed:**

1. The CLI reports **exactly one** logged-in account — the ACET machine account
   (`acet534bot-stack`) — resolved from an ACET-specific configuration
   directory, and reports it as the **active** account. Its token is masked by
   the CLI itself and was never retrieved.
2. A read-only query of this repository's `permissions` object for that
   identity returns **`admin: false`** and `maintain: false`, with `pull`,
   `push` and `triage` true.
3. **No token-bearing environment variable is set** — the three environment
   variables through which the GitHub CLI accepts a token directly were all
   confirmed unset.

**Not independently confirmed — recorded plainly, not glossed.** The Engineering
Lead **could not directly verify the absence of the default configuration
directory**: inspecting that path is blocked by the guard's own secret-path
rule, which is **correct behaviour, not a defect**, and rephrasing around a
denial is prohibited. Verification rests on the **Owner's attestation** plus the
three confirmed facts.

> **Attestation plus corroboration, not independent filesystem proof.** The
> three independent cycle-4 reviewers must assess whether that satisfies the
> Owner's own `OQ-0007` condition — "verification proves the owner identity is
> unreachable from the automation environment". **`OQ-0007` is therefore
> recorded as resolved *pending reviewer confirmation*, not closed**, and this
> status entry does not treat it as closed.

**Residual, accepted knowingly by the Owner.** Moving the directory aside
defeats the **default-fallback** escalation path. The credential **still exists
on disk** and would be reachable by explicitly pointing the identity-selecting
configuration at the moved directory — which the guard now denies as **its own
denial class**, a mitigation and not a proof. **Eliminating the risk class
entirely means the credential not living in this environment at all.**

**What ADR-0003's `Accepted` status covers.** The **credential-boundary decision
itself** — ACET as the only reachable GitHub CLI identity, with the Owner's
three constraints — **and nothing more**. The residual risk class is **reduced,
not eliminated**, and acceptance of the boundary policy is **not** a finding
that this environment is now free of an admin-capable credential.

### `OQ-0011` — redaction executed, and the dependency it leaves

**What was removed** from the records the Scribe owns: the reproducible
construction of the identity escalation (the identity-selecting variable named
together with the account handles and the permission payload), presented as a
copy-pasteable command block in
[ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md).

**What was deliberately kept public:** the risk **class**, the permission
asymmetry, the "single ordinary `Bash` call" property, why the credential
boundary matters, every denial class and fail direction in
[ADR-0002](../decisions/ADR-0002-local-enforcement-policy.md), the guard
implementation, and the regression/fixture suite. Per ADR-0005 §5, **no security
property of this repository may depend on hiding the hook implementation.**

> **Dependency — do not let this be forgotten between cycles.** The same
> host/account-specific detail also appears in
> [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md),
> [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) and
> [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md).
> **The Project Scribe may not edit those files** — a reviewer's filed record is
> not rewritten by anyone else (FR-14, `CLAUDE.md` section 7). **Each reviewer
> redacts its own report during the next review cycle.** Until all three have,
> the redaction is **partial** and the change set still carries the mechanism.
> The security review's own analysis (§10.6.2) is that a partial redaction is
> "security theatre". ~~So this is a precondition of ADR-0005 §2's push gate
> having its intended effect, not a tidy-up.~~ **Updated 2026-08-28: §2's push
> gate is superseded** (Correction A below), so there is no longer a gate
> standing behind this redaction — the branch is pushed and the detail is
> already public. **ADR-0005 §3 is unchanged and now binds at every push**, which
> makes the reviewer-owned redaction more urgent, not less.
>
> The `.claude/` artifacts that carry the same detail — the guard's source
> comment and its user-facing denial string — are the `platform-engineer`'s.
> Per ADR-0005 §5 the denial message's *explanatory* value is a security
> property and is not to be gutted.

## Human Owner corrections, 2026-08-28: continuous integration and `develop` merge authority

**Received directly from the Human Owner (`Shalom2935`) in session on
2026-08-28, after the decisions recorded above.** Recorded by the Project
Scribe, who did not make them. Both are dated corrections; **no earlier record
was rewritten** — each superseded passage is marked in place in the record that
carries it.

### Correction A — the continuous-integration lifecycle (recorded here for the first time)

**Reviews do not gate commits, pushes, or draft-PR creation on `wo/*` branches.
Only the merge is gated.**

1. Builders **commit frequently and push work branches continuously**.
2. After the first meaningful push, **open or update a draft PR targeting
   `develop`**.
3. **QA, Security and Failure review the PR.** A failed review generates
   findings **assigned to the responsible implementation agents**.
4. Those agents correct, commit and push again to the same branch. **The reviews
   then rerun.**
5. **`develop` merges after all required checks and independent reviews PASS.**
6. **`main` is merged only by the Human Owner**, through a production release PR.

**What this supersedes.** ADR-0005 **§2** ("no push before final independent
PASS") — and only §2. **ADR-0005's disclosure clauses §1, §3, §4 and §5 remain
fully in force**, and §3 (no host/account-specific operational detail) now binds
at **every** push rather than once before a final one. Recorded as a dated
amendment in
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md).

**The cost, stated rather than glossed.** Under continuous push the branch is
published **before** the three reviewers have redacted their own reports, so the
host/account-specific detail those reports carry is already public. The Owner
took the decision knowing that; the Scribe records it and does not soften it.
The reviewer-owned redaction is still owed, and is tracked below.

### Correction B — merge authority for `develop` (supersedes part of ADR-0004)

**PRs targeting `develop` are internal and must NEVER require Human Owner review
or Human Owner merge.**

| Target | Accountable | Responsible | Consulted | Informed |
|---|---|---|---|---|
| Merge to `develop` | **ACET Delivery Controller** | **ACET Delivery Controller** (the ACET Engineering Lead acting in that capacity) | independent QA, Security and Failure reviewers | **Human Owner — informed only, explicitly NOT a gate**; Product Owner |
| Merge to `main` | **Human Owner** | **Human Owner** | — | — |

Once all applicable independent reviews and checks **PASS**, the Delivery
Controller **must**: (1) update the PR body with final evidence; (2) mark the PR
ready; (3) merge it into `develop` using the repository-approved merge method;
(4) verify `develop` advanced to the expected result; (5) verify `main` remains
unchanged; (6) report the completed internal integration.

**What this supersedes in ADR-0004:** the `develop` RACI split (**A** = Product
Owner, **R** = Engineering Lead) **and** the deferral of the Delivery
Controller's installation to a "BOOT-002". **The Delivery Controller is active
now.** No such work order exists, is planned, or is awaited, and its placeholder
row was removed from
[`docs/work-orders/README.md`](../work-orders/README.md) with the removal
recorded there.

**What this does not touch, and what is reaffirmed:** **no agent may ever merge
`main`** — absolute, unwaivable by any work order or decision record. The Human
Owner reviews and merges **only** release PRs from `develop` to `main`.

### Evidence for both corrections

| Item | Value |
|---|---|
| Checkpoint commit | `3193032a252e87b97d9dd531085521265bfb57af` on `wo/BOOT-001-governance` |
| Draft PR | [#2](https://github.com/Shalom2935/finora/pull/2) → `develop`, open |
| `develop` at the time of this record | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` — **unchanged**; nothing has been merged into it |
| `main` at the time of this record | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` — **unchanged**; nothing has been merged into it |

Both branch states were read from local refs and `git ls-remote --heads origin`,
read-only. **No `gh` command was run by the Scribe**, and no GitHub artifact was
created.

### Records changed to carry these corrections

[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) (dated
superseding section + Status-history row),
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) (dated
amendment to §2 + Status-history row),
[ADR-0002](../decisions/ADR-0002-local-enforcement-policy.md) (cross-reference to
the removed BOOT-002 gate), `CLAUDE.md` §1/§3/§4/§8/§9,
[`raci.md`](../governance/raci.md),
[`operating-model.md`](../governance/operating-model.md),
[`team-charter.md`](../governance/team-charter.md),
[`escalation-policy.md`](../governance/escalation-policy.md),
[`definition-of-done.md`](../governance/definition-of-done.md),
[`docs/work-orders/README.md`](../work-orders/README.md),
[`WORK-ORDER-TEMPLATE.md`](../work-orders/WORK-ORDER-TEMPLATE.md),
[`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md),
[`open-questions.md`](../requirements/open-questions.md) (`OQ-0008` re-decided,
`OQ-0011` partly superseded), [`traceability.md`](../requirements/traceability.md),
[`docs/quality/README.md`](../quality/README.md),
[`docs/architecture/README.md`](../architecture/README.md),
[`docs/decisions/README.md`](../decisions/README.md),
[`docs/status/README.md`](README.md), and the root
[`README.md`](../../README.md).

### A record delta the Scribe records without adjudicating

**Issue #1's non-goals — mirrored at
[`docs/work-orders/BOOT-001-governance.md`](../work-orders/BOOT-001-governance.md)
— still read "No direct push to `main`/`develop`; no merge, force-push, history
rewrite…".** Under Correction B the Delivery Controller merges BOOT-001's own PR
into `develop`, which that clause, read literally, forbids. The Scribe does not
resolve this by editing the mirror: the **issue is authoritative** for the work
order's text, and only the Product Owner amends it
([`raci.md`](../governance/raci.md), row "Re-sync a `docs/work-orders/` mirror").
The hierarchy resolves the substance — `CLAUDE.md` §2 ranks a **rank-1 Owner
decision above a work order** — so this is recorded as a **text delta to
re-sync**, not as a conflict that stops work. Direct pushes to `main` and
`develop` remain prohibited either way; only the PR-merge route into `develop`
changed.

## Review verdicts

Cycle-3 verdicts are the current ones. Cycle-1 and cycle-2 rows are kept as
history, not overwritten (FR-28(c), FR-35(b)).

### Cycle 3 (current) — 2026-08-28

| Report | Role | Verdict (quoted) | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | **"FAIL (narrow)"** — self-revised from an initial PASS: *"I am changing my own verdict, and I want the reason on the record in plain terms: I was wrong, by a margin of about two minutes."* | 7 (QA-14 … QA-20): **1 High (QA-20)**, 2 Medium, 3 Low, 1 Informational |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | **"FAIL"** — *"One unresolved High finding: SEC-25. PASS requires no unresolved Critical/High finding, and that condition is not met."* | 5 (SEC-25 … SEC-29): **1 High (SEC-25)**, 3 Medium, 1 Low |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | **"FAIL."** — *"Twenty-nine of the thirty cycle-1/cycle-2 findings are resolved or correctly escalated — this is the strongest remediation of the three cycles — but one new High finding (FR-31) … leaves acceptance criterion 7 unmet."* | 5 (FR-31 … FR-35): **1 High (FR-31)**, 2 Medium, 2 Low, plus new residual risk R11 |

**What the three cycle-3 FAILs have in common, recorded because it is the
reason for the architecture change.** Each is a *different* narrow High, and
each was found by testing a spelling the previous cycle had not tried:
`SEC-25` (a file-borne GraphQL spelling the hook README documents as
"**CLOSED** (deny)" and which is in fact allowed), `FR-31` and `QA-20`
(bundled short options and unambiguous long-option prefixes, which `git`
accepts and the guard's literal matching does not see). The QA report states
the generalisation: *"a literal-matching guard reviewed by literal-reproduction
testing will keep producing exactly this result."* That is registered as
residual risk **R11** and is the rationale for
[ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md).

### Cycle 2 (history) — 2026-08-28

| Report | Role | Verdict (quoted) | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | **"FAIL (narrow)"** — "One acceptance criterion (9) is literally unmet by a two-line content defect in a file this role may not edit." | 8 (QA-6 … QA-13): 0 Blocker, 0 High, 2 Medium, 5 Low, 1 Informational |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | **"FAIL"** — "One Critical (SEC-10) and three High (SEC-11, SEC-12, SEC-13) findings are unresolved. PASS requires no unresolved Critical/High finding." | 15 (SEC-10 … SEC-24): 1 Critical, 3 High, 7 Medium, 3 Low, 1 Informational |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | **"FAIL — one High finding must be fixed and re-verified before BOOT-001 can be reported complete. This is a narrow, mechanical FAIL, not a repeat of cycle 1."** | 8 (FR-23 … FR-30): 1 High, 4 Medium, 3 Low, plus new residual risks R9 and R10 |

### Cycle 1 (history) — 2026-08-28

| Report | Role | Verdict | Findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | **FAIL** | 5 (QA-1 … QA-5) — the report's own cycle-2 net line: "5 of 5 cycle-1 findings resolved; 0 regressions of a cycle-1 finding" |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | **FAIL** | 9 (SEC-01 … SEC-09) — 7 resolved, 1 partially resolved with the residue disclosed, 1 unresolved by design and now documented rather than mis-claimed |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | **FAIL (must return to implementer)** | 22 (FR-01 … FR-22) + residual risks R1–R8 — 20 resolved or correctly escalated; FR-01(b) remains open and unaccepted |

Index and severity breakdown: [`docs/quality/README.md`](../quality/README.md).
The reports are their authors' record; the Scribe links and quotes them, and
does not edit them. Where a report has been through more than one cycle, quote
the current cycle's verdict **and** say how many cycles have run
([`evidence-policy.md`](../quality/evidence-policy.md)).

## Timeline

| Date | Event |
|---|---|
| 2026-08-28 | Work order approved (issue #1) |
| 2026-08-28 | Identity, issue text, and clean/synced `develop` verified |
| 2026-08-28 | `wo/BOOT-001-governance` created from `origin/develop` |
| 2026-08-28 | Governance, docs, Claude configuration, hooks, templates implemented |
| 2026-08-28 | Static validation run (see Evidence) |
| 2026-08-28 | **Cycle 1** — independent QA review filed: **FAIL** |
| 2026-08-28 | **Cycle 1** — independent security review filed: **FAIL** |
| 2026-08-28 | **Cycle 1** — independent failure review filed: **FAIL**, one Blocker requiring an Owner decision |
| 2026-08-28 | Cycle-1 remediation: hook/configuration findings to the `platform-engineer`; governance and record findings to the Project Scribe (ADR-0002, ADR-0003, OQ-0007 … OQ-0010, RACI, status, traceability, `docs/quality/`) |
| 2026-08-28 | **Cycle 2** — QA re-verification filed: **FAIL (narrow)**; all five cycle-1 QA findings re-verified resolved; 8 new findings |
| 2026-08-28 | **Cycle 2** — security re-review filed: **FAIL**; 15 new findings, incl. 1 Critical and 3 High; repository confirmed **public** (SEC-20) |
| 2026-08-28 | **Cycle 2** — failure re-review filed: **FAIL**; 8 new findings, 2 new residual risks; ADR-versus-reality verification performed (its §16) |
| 2026-08-28 | Cycle-2 record corrections by the Project Scribe: ADR-0002 amended (§1 items 1/3/8, §2, §3, new §5, Consequences), `CLAUDE.md` section 7 template list completed, PR template gained a failure-review verdict field, `OQ-0011` opened (blocking), status/traceability/index entries reconciled |
| 2026-08-28 | **Cycle 3** — hook re-architecture by the `platform-engineer`: the wrapper allowlist was **deleted** in favour of positional classification |
| 2026-08-28 | **Cycle 3** — QA re-verification filed: initial **PASS**, self-revised to **FAIL (narrow)** on `QA-20` after re-running two other roles' reproductions; all 13 prior QA findings re-verified resolved |
| 2026-08-28 | **Cycle 3** — security re-review filed: **FAIL** on `SEC-25` (High); all four cycle-2 blockers closed, 22 of 24 prior findings resolved, no regression; §10.6 adds a security analysis of the `OQ-0011` options and a fourth option, explicitly without a recommendation |
| 2026-08-28 | **Cycle 3** — failure re-review filed: **FAIL** on `FR-31` (High); 29 of 30 prior findings resolved or correctly escalated; new residual risk `R11`; `FR-35` filed against the Scribe's own records for going stale in the *safe* direction |
| 2026-08-28 | **Product Owner decision received** — `OQ-0008` and `OQ-0011` closed, `OQ-0007` decided in direction with acceptance pending verification, one final architecture-remediation cycle authorized. Recorded as ADR-0004, ADR-0005, and amendments to ADR-0003 and ADR-0002. |
| 2026-08-28 | **Human Owner confirms the decisions are the Owner's own** — verbatim, "I confirm those are my decision." Closes the authority delta the Scribe had recorded without adjudicating and the Engineering Lead had escalated. Decision owner for `OQ-0007`, `OQ-0008` and `OQ-0011` corrected to the **Human Owner**, by dated Status-history rows in ADR-0003, ADR-0004 and ADR-0005 — no prior row rewritten. |
| 2026-08-28 | **Owner performs the `OQ-0007` credential-boundary action**; Engineering Lead records read-only verification evidence — one logged-in GitHub CLI account (ACET, active), `admin: false` on this repository, no token-bearing environment variable set; **no token retrieved or printed**. **The absence of the default configuration directory was not independently verified** — that path is denied by the guard's own secret-path rule. ADR-0003 → **`Accepted`, scoped to the boundary decision only**; `OQ-0007` → **resolved pending confirmation by the three cycle-4 reviewers**. |
| 2026-08-28 | `OQ-0012` opened (non-blocking): the ACET token carries a `workflow` scope broader than BOOT-001 requires, since issue #1 section 7 authorizes no CI. Scope reduction routed to a **future work order**. |
| 2026-08-28 | **Cycle 4 (in progress)** — `platform-engineer` replacing the hook architecture with a fail-closed command allowlist and explicit argv grammars (ADR-0002 §6); Project Scribe recording the decisions, executing the ADR-0005 §3 redaction in Scribe-owned records, and reconciling status/traceability/indices against cycle-3 reality (FR-35(b), QA-19) |
| 2026-08-28 | **Human Owner correction A — the continuous-integration lifecycle**, recorded for the first time: commit frequently, push continuously, draft PR early and kept updated, reviews run **on the PR**, findings route to the responsible implementation agents, reviews rerun after each fix, and **only the merge into `develop` is gated**. Supersedes **ADR-0005 §2** only; ADR-0005 §1/§3/§4/§5 remain fully in force, with §3 now binding at every push. |
| 2026-08-28 | **Work branch committed and pushed** — checkpoint commit `3193032a252e87b97d9dd531085521265bfb57af`; **draft PR [#2](https://github.com/Shalom2935/finora/pull/2) opened to `develop`**. `develop` and `main` both remain at `84b6a4256f2ad106fc2b437b20e6b8cce015c981`; nothing merged into either. |
| 2026-08-28 | **Human Owner correction B — merge authority for `develop`**: the **ACET Delivery Controller** is **both Accountable and Responsible**, reviewers Consulted, **Human Owner Informed only and explicitly not a gate**, and the role is **active now**. Supersedes ADR-0004's `develop` RACI split and its BOOT-002 deferral. **`main` unchanged: Human Owner only, and no agent may ever merge it.** |
| — | **Next: a further re-review by all three reviewer roles** against draft PR #2, including each reviewer's own ADR-0005 §3 redaction of its report. Not yet run. Until it has, no completion claim is supportable and **the merge into `develop` is not permitted** — the push no longer is, and never was, the gate under the corrected lifecycle. |

## Blockers / open questions

- **RESOLVED PENDING REVIEWER CONFIRMATION — `OQ-0007` /
  [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md):**
  an admin-capable GitHub identity was reachable from the automation environment
  (FR-01, Blocker). **Decided by the Human Owner on 2026-08-28 — ACET must be
  the only reachable GitHub CLI identity — and acted on the same day.** ADR-0003
  is now **`Accepted` for the credential-boundary decision only**; the
  **residual risk class is reduced, not eliminated**, and the verification is
  **attestation plus read-only corroboration, not independent filesystem
  proof**. Details above under
  [`OQ-0007` — decided, acted on, and what the verification does and does not show](#oq-0007--decided-acted-on-and-what-the-verification-does-and-does-not-show).
  **This is not closed:** the three independent cycle-4 reviewers must confirm
  that the evidence meets the Owner's own verification condition, and they may
  return the question to blocking. No completion claim may lean on it until they
  have. **Cycle-3 position of the reviewers, recorded without
  adjudication:** the cycle-2 disagreement about the in-repo half has closed —
  the security review closes SEC-10 and SEC-11 (§10.2) and the failure review
  re-verifies FR-01(a) as resolved and materially widened (§20.2). Both still
  record **FR-01(b), the environment half, as open and unaccepted**, and both
  hold that it does not block *opening* a draft PR (failure review conditions
  C1–C4, §26; security review §9.8) while continuing to block merging and any
  completion claim.
- **RESOLVED 2026-08-28 by the Human Owner — `OQ-0008`:** merge authority is
  decided (relayed by the Product Owner, Owner-confirmed the same day).
  Accountable
  for `develop` = Product Owner; Responsible = ACET Engineering Lead as
  **Delivery Controller**; `main` = Human Owner, R and A, and **never an
  agent**. Recorded in
  [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md).
  `docs/governance/raci.md` no longer violates its own legend. **RE-DECIDED by
  the Human Owner later the same day** — the **ACET Delivery Controller** is now
  **both Accountable and Responsible**, the Human Owner is **Informed only and
  not a gate**, and the role is **active now**. ~~The capability is installed by
  BOOT-002; PR merge stays denied to every agent until then.~~ **Superseded** —
  see
  [Human Owner corrections, 2026-08-28](#human-owner-corrections-2026-08-28-continuous-integration-and-develop-merge-authority).
- **RESOLVED 2026-08-28 by the Human Owner — `OQ-0011`** (relayed by the Product
  Owner, Owner-confirmed the same day)**:** Finora remains public; ~~the push is
  gated
  on a final independent PASS~~ (**§2 superseded later the same day** by
  Correction A); host/account-specific operational detail is
  removed from Scribe-owned records; controls and regression tests stay public;
  security may never depend on hiding the hook implementation. **Those three
  clauses — ADR-0005 §3, §4 and §5 — are fully in force**, and §3 now binds at
  every push. Recorded in
  [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md).
  **The reviewer-report redaction dependency is open** — see the callout above.
- **`OQ-0012` — new, open, NON-BLOCKING (opened 2026-08-28).** The ACET token
  carries a `workflow` scope, broader than BOOT-001 requires: issue #1 section 7
  authorizes no CI. Observed read-only during the credential-boundary
  verification. **Not a BOOT-001 blocker and not an implementer defect** — the
  same identity is `admin: false` on this repository, nothing in this work order
  exercises the scope, and reducing it is a credential-administration action
  outside this repository. Routed to a **future work order** for scope
  reduction. See
  [`open-questions.md`](../requirements/open-questions.md#oq-0012--acet-token-scope-is-broader-than-boot-001-requires).
- `OQ-0009` — **still open; the 2026-08-28 decisions did not address it.** The
  security
  review is mandated by the Definition of Done but is absent from issue #1
  section 8's acceptance criteria (FR-15), and from `CLAUDE.md` section 8's
  completion checklist, which mirrors it. Only the Product Owner can amend that
  approved text. This is now three cycles of security findings mapping to no
  acceptance criterion.
- `OQ-0010` — **still open; the 2026-08-28 decisions did not address it.** The
  `work-order` and `decision-request` GitHub labels declared by the issue
  templates do not exist; creating them is a `gh` mutation issue #1 section 7
  does not clearly authorize (FR-19). **Not created.**
- Product open questions `OQ-0001` … `OQ-0006` remain open; none blocks
  BOOT-001's own scope. See
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).

### Open findings after cycle 3

The cycle-1 **and** cycle-2 hook and configuration findings were remediated and
**re-verified by the roles that filed them** in cycle 3 — that is the reviewers'
finding, not this entry's claim, and each report records the exact command it
re-ran. Specifically: the failure review reports 29 of 30 prior findings
resolved or correctly escalated; the security review closes all four cycle-2
blockers (SEC-10 Critical; SEC-11, SEC-12, SEC-13 High) and 22 of 24 prior
findings with no regression; the QA report closes all 13 prior QA findings.

What is open now is a smaller, different set:

| Routed to | Open findings |
|---|---|
| `platform-engineer` | **SEC-25** (High — blocking the security verdict); **FR-31** and **QA-20** (High — one shared root cause, residual risk `R11`); SEC-26, SEC-27, SEC-28, SEC-29; FR-32, FR-33, FR-34; QA-14 … QA-17. Plus the cycle-4 architecture change itself ([ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md)). |
| each reviewer, on **its own** report | **ADR-0005 §3 redaction of host/account-specific operational detail.** Reported here as a decision consequence, not as a review finding. The Scribe may not edit those files; each reviewer redacts its own in the next cycle. |
| `security-reviewer` and `failure-reviewer` | Re-verification of their own cycle-3 findings. **The QA report's own contrary measurements do not close them** — the QA role says so explicitly, and QA closing another reviewer's finding is what `CLAUDE.md` section 7 forbids. |
| `project-scribe` | **FR-35(a)** (ADR-0002 §3 limit 4 factually wrong), **FR-35(b)** / **QA-19** record half (ADR-0002 §5 stale in both directions; cycle-3 verdicts not reflected in status / `docs/quality/README.md` / traceability), **QA-18** (same as FR-35(a), filed independently) — all addressed in this cycle-4 record update; the fixes are subject to re-verification like everything else. |
| all three reviewers (**new, 2026-08-28**) | **Confirm or reject the `OQ-0007` credential-boundary verification.** ADR-0003 is now `Accepted` for the boundary decision only; the evidence is **attestation plus read-only corroboration**, and the absence of the default configuration directory was **not** independently verified (that path is denied by the guard's own secret-path rule). Each reviewer judges whether that meets the Owner's own condition. Until all three have, `OQ-0007` is **resolved *pending confirmation***, and a reviewer may return it to blocking. |
| Product Owner / Human Owner | `OQ-0009`, `OQ-0010` (both still unaddressed) and **`OQ-0012`** (non-blocking, new). `OQ-0007` has been **decided and acted on by the Owner**, and now awaits reviewer confirmation rather than an Owner answer. None of these is an implementer defect and none is counted against the reviewers' verdicts. |

This status entry is not the place to claim any of the above is fixed. **A
finding closes when the role that filed it re-verifies it** — not when an
implementer, the Scribe, or another reviewer measures it as fixed.

**One correction this entry owes to a claim it previously carried.** `QA-7` /
`SEC-21` (machine-specific absolute paths in the failure review) was listed as
open after cycle 2 and left unclaimed either way. In cycle 3 the QA role
re-verified it **resolved** on its own scan, and the security review records
SEC-21 as "properly redacted". That is those roles' finding, recorded here
rather than asserted.

## Evidence

**Updated 2026-08-28 — the "nothing committed, nothing pushed, no PR" statement
this section used to carry is no longer true, and is corrected rather than left
to go stale.** BOOT-001 is now **committed** (checkpoint
`3193032a252e87b97d9dd531085521265bfb57af`), **pushed**, and open as **draft PR
[#2](https://github.com/Shalom2935/finora/pull/2)** to `develop`, under the
continuous-integration lifecycle the Human Owner decided on 2026-08-28.
**Nothing has been merged or deployed**: `develop` and `main` both remain at
`84b6a4256f2ad106fc2b437b20e6b8cce015c981`.

- **Changed-file list:** reproduce with
  `git diff --stat 84b6a4256f2ad106fc2b437b20e6b8cce015c981..HEAD` on
  `wo/BOOT-001-governance`, plus `git status --porcelain=v1 -uall` for anything
  not yet committed in the current cycle. It is restated in the PR body per
  issue #1 section 9 and kept current there; it is not frozen here because the
  tree is actively being remediated — a `platform-engineer` is changing
  `.claude/` and the Project Scribe has changed `docs/`, `README.md` and
  `CLAUDE.md` in this cycle-4 update. As a dated reference point, all three
  cycle-2 reports
  independently recorded 60 changes (59 untracked plus a modified `README.md`)
  at `HEAD` `84b6a42`, with the work branch unpushed and no PR in existence;
  the cycle-3 reports recorded the same baseline commit and the same "unpushed,
  no PR" state. **That count is a dated reference point, not a current claim**,
  and the "unpushed, no PR" half of it describes a state that ended on
  2026-08-28 with commit `3193032a252e87b97d9dd531085521265bfb57af` and draft PR
  [#2](https://github.com/Shalom2935/finora/pull/2).
  Two of them also note that `.gitignore` and
  `.claude/agents/tests/validate_agents.py` are not enumerated by name in any
  issue #1 section 5 deliverable, and must therefore be named explicitly in the
  PR's Scope section for the "nothing outside authorized scope" claim to be
  honest.
- **Review evidence (this is the primary evidence for the work order):** the
  three in-repo reports linked above, each of which records its own commands
  and outputs. They supersede the earlier version of this entry, which pointed
  at "the completion report in this session's final message" — chat context is
  not a Git artifact (QA report finding QA-4).
- **Static validation:** `jq empty .claude/settings.json`;
  `python3 -m py_compile` on both hook scripts; an internal Markdown link
  check. Re-runnable from `.claude/hooks/README.md`.
- **Hook fixture suite:** `python3 .claude/hooks/tests/run_fixture_tests.py` —
  cite **whether the suite exits 0** plus a pasted tail of its output, together
  with the suite itself at `.claude/hooks/tests/run_fixture_tests.py`. **No
  fixture count is recorded here on purpose**, and the reason has now been
  demonstrated three times: the suite has grown in every remediation cycle, so
  any numerator written here goes stale within the cycle; the cycle-1 numerator
  was additionally not reproducible — the failure review demonstrated the same
  command exiting `1` in an environment with one variable changed (FR-06); and
  the cycle-4 architecture change ([ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md))
  is expected to change it again. A frozen numerator is not evidence. In cycles
  2 and 3 the QA and failure reviewers each independently re-ran the suite and
  report that it **exits 0**, including under a shadowed `gh` and from a foreign
  working directory (QA report §C2.2/§C3; failure review §12.3/§20.6) — the
  hermeticity defect FR-06 filed is theirs to close, and they record it as
  closed. Three cycle-3 reports also record that **none of the existing fixtures
  covers any cycle-3 finding**; new fixtures are part of the cycle-4
  remediation, not evidence that it happened.
- **Agent definition validator:** `python3 .claude/agents/tests/validate_agents.py`.
  The cycle-1 note here — that the validator passed and printed an affirmative
  "OK" after required role files were deleted (FR-07) — **no longer describes
  the current tree**: both the QA and failure reviewers re-ran that negative
  test in cycle 2 on a scratch copy and report a non-zero exit naming the
  missing role file. Corrected here per QA report finding QA-8; the underlying
  caution stands, in that an exit code is only evidence of what the validator
  actually asserts.
- **Server-side protection, and why it is recorded separately from the hook
  evidence:** the `security-reviewer` role verified read-only, in cycles 2 and 3,
  that `main` and `develop` are both `protected: true` on GitHub. **That is the
  real boundary and it is enforced server-side.** Every fixture result above
  concerns the **local** guard, which is client-side, in-repo and bypassable;
  no quantity of green fixtures makes it a security boundary
  ([ADR-0002 §0](../decisions/ADR-0002-local-enforcement-policy.md)). The one
  condition under which the two layers are not independent is `OQ-0007` /
  ADR-0003. **Updated 2026-08-28:** the Owner has acted on that condition, and
  ADR-0003 is `Accepted` for the boundary decision; the two layers are **more**
  independent than they were, and the residual is recorded as **reduced, not
  eliminated** — the reviewers assess the evidence.
- **Credential-boundary verification (2026-08-28), gathered by the Engineering
  Lead, read-only:** the GitHub CLI reports **one** logged-in account — the ACET
  machine account, active, from an ACET-specific configuration directory, token
  masked by the CLI and never retrieved; a read-only query of this repository's
  `permissions` object for that identity returns **`admin: false`** and
  `maintain: false` with `pull`/`push`/`triage` true; and the three
  token-bearing environment variables the CLI accepts are all **unset**.
  **Limitation, stated as part of the evidence:** the absence of the default
  configuration directory was **not** independently verified, because inspecting
  that path is denied by the guard's own secret-path rule — correct behaviour —
  and rephrasing around a denial is prohibited. **This is attestation plus
  corroboration, not independent filesystem proof.** The Project Scribe did not
  re-run any of it; the evidence is the Engineering Lead's and is quoted here.
- **Confirmed not done (as of this update):** **no merge into `develop` or
  `main`** — both remain at `84b6a4256f2ad106fc2b437b20e6b8cce015c981` — no
  deployment, no repository-administration action, no label creation. Nothing
  outside this work order's authorized scope was changed. **The three review
  reports under `docs/quality/` were not edited by the Scribe in this or any
  cycle.** In the 2026-08-28 corrections update the Scribe ran **no `git add`,
  `commit`, `push`, `reset`, `checkout`, `clean` or `stash`**, ran **no `gh`
  command of any kind**, created **no GitHub artifact**, touched **nothing under
  `.claude/`** and no `.gitignore`, and never set, unset, or overrode any
  identity variable. The commit and push recorded above were performed by the
  Human Owner, who holds all Git/GitHub operations for this work order.
