# Traceability

Owned by the Project Scribe. Links requirements, quality attributes,
decisions, work orders, risks, and evidence so a change's provenance is
always answerable.

## ID schemes

| Prefix | Meaning | Defined in |
|---|---|---|
| `REQ-XXXX` | Product requirement | `docs/requirements/product-requirements.md` |
| `QA-XXXX` | **Quality attribute** (not a finding) | `docs/product/quality-attributes.md` |
| `ADR-XXXX` | Architecture/governance decision | `docs/decisions/` |
| `OQ-XXXX` | Open question | `docs/requirements/open-questions.md` |
| `<WORK-ORDER-ID>` (e.g. `BOOT-001`) | Work order | `docs/work-orders/` |

### Review-finding ID schemes

Review findings live in a **separate namespace** from quality attributes.
Registered here so reviewers stop inventing a prefix per report:

| Prefix | Meaning | Minted in |
|---|---|---|
| `QAF-XXXX` | QA report finding | `docs/quality/<WORK-ORDER-ID>-qa-report.md` (template: `QA-REPORT-TEMPLATE.md`) |
| `SEC-XXXX` | Security review finding | `docs/quality/<WORK-ORDER-ID>-security-review.md` (template: `SECURITY-REVIEW-TEMPLATE.md`) |
| `FR-XXXX` | Failure review finding | `docs/quality/<WORK-ORDER-ID>-failure-review.md` (template: `FAILURE-REVIEW-TEMPLATE.md`) |
| `RXX` | Residual risk enumerated inside a failure review | that report's residual-risk section |

`QA-XXXX` must **not** be used for a finding. This scheme was registered to
remediate **FR-20** in
[`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md),
which found that `QA-2` was genuinely ambiguous between the QA report's second
finding and the second quality attribute.

**Known exception, deliberately not corrected:**
[`docs/quality/BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) predates
this scheme and mints its findings as `QA-1 … QA-13` (cycle 1: `QA-1 … QA-5`;
cycle 2: `QA-6 … QA-13`). Those are *findings*, not quality attributes.
Renumbering them to `QAF-*` is that report's author's call, not the Scribe's —
a reviewer's filed verdict is not edited by anyone else (FR-14), and the report
continued the existing series in cycle 2 rather than renumbering, which keeps
its own cross-references stable. When citing them, always write "QA report
finding QA-6" rather than bare "QA-6"; the ambiguity FR-20 filed is unchanged
and is managed by citation style, not by renaming.
`docs/quality/BOOT-001-security-review.md` (`SEC-01 … SEC-24`) and
`docs/quality/BOOT-001-failure-review.md` (`FR-01 … FR-30`) already match the
registered prefixes, modulo zero-padding. Both reports state that cycle-1 IDs
are stable and were not renumbered when cycle-2 findings were appended.

Future work orders may introduce `RISK-XXXX` (risk register) and
`TEST-XXXX` (test case) prefixes if/when testable product code exists;
none exist yet because no product code exists yet.

## Current traceability matrix

| Requirement / subject | Quality attribute(s) | Decision(s) | Work order | Evidence |
|---|---|---|---|---|
| REQ-0001..REQ-0009 | QA-0001, QA-0003 | — (no implementation decision yet) | BOOT-001 | [`docs/product/product-brief.md`](../product/product-brief.md), issue #1 |
| REQ-0010, REQ-0011, REQ-0012 | QA-0004, QA-0005 | — | BOOT-001 | [`open-questions.md`](open-questions.md) (OQ-0001, OQ-0002, OQ-0003) |
| Monorepo boundary (structural, not a REQ) | — | ADR-0001 (Proposed) | BOOT-001 | [`ADR-0001-monorepo-boundary.md`](../decisions/ADR-0001-monorepo-boundary.md) |
| Local enforcement policy for Claude Code hooks (governance, not a REQ) | QA-0005 (repository side) | ADR-0002 (Proposed; **amended after cycles 2 and 3** — see its Amendment history) | BOOT-001 | [`ADR-0002-local-enforcement-policy.md`](../decisions/ADR-0002-local-enforcement-policy.md); cycle-1 findings QA report QA-1/QA-2/QA-3, SEC-01…SEC-09, FR-02…FR-05, FR-10…FR-13; cycle-2 findings FR-23…FR-28, SEC-10…SEC-19, SEC-22, SEC-23, QA report QA-6/QA-11/QA-12, residual risks R9–R10; cycle-3 findings SEC-25…SEC-29, FR-31…FR-35, QA report QA-18/QA-19/QA-20, residual risk R11 |
| **Server-enforced protection versus local defence-in-depth** (the distinction, stated as policy) | QA-0005 | [`ADR-0002` §0](../decisions/ADR-0002-local-enforcement-policy.md) | BOOT-001 | `main` and `develop` verified `protected: true` read-only by the `security-reviewer` (cycle 2 §9.2, cycle 3 §10.2); restated in `CLAUDE.md` §3/§9, [`operating-model.md`](../governance/operating-model.md) §3, [`team-charter.md`](../governance/team-charter.md) principle 7, and [`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md) — which is the one condition under which the two layers are **not** independent |
| **Hook architecture: fail-closed command allowlist with explicit argv grammars** (governance, not a REQ) | QA-0005 | [`ADR-0002` §6](../decisions/ADR-0002-local-enforcement-policy.md) — amendment, **not** a supersession; reasoning recorded in §6 | BOOT-001 (cycle 4, in progress) | Rationale: three cycles proved enumerating dangerous spellings does not converge — SEC-01 → SEC-10 (Critical) → FR-31/QA-20/SEC-25; residual risk **R11**; QA report §C3.13.f ("a literal-matching guard reviewed by literal-reproduction testing will keep producing exactly this result") |
| ADR-0002's recorded intent versus the shipped guard (record integrity) | QA-0005 | ADR-0002 §5 — divergences **recorded, none accepted** | BOOT-001 | [`ADR-0002` §5](../decisions/ADR-0002-local-enforcement-policy.md#5-verified-divergences-between-this-policy-and-the-shipped-guard); cycle 2: FR-28(a)/(b), FR-23 + SEC-16, QA report QA-6 + SEC-11, QA report QA-11/QA-12, failure review §16; cycle 3: **FR-35(a)** and **QA report QA-18** (§3 limit 4 factually wrong — corrected), **FR-35(b)** and **QA report QA-19** (all eleven §5 rows read `Open` after ten were verified closed — re-dated), failure review §24 (ADR-versus-reality: §3 limits 1/2/3/5/6/7 true, limit 4 false) |
| Admin-capable GitHub identity reachable from the automation environment (risk, not a REQ) | QA-0005 (repository side) | **ADR-0003 — Accepted (Human Owner, 2026-08-28), scoped to the credential-boundary decision only; residual risk class reduced, not eliminated** | BOOT-001 | [`ADR-0003-github-identity-escalation-risk.md`](../decisions/ADR-0003-github-identity-escalation-risk.md); **OQ-0007 — resolved pending confirmation by the three independent cycle-4 reviewers**; FR-01 (Blocker), residual risk R1; escalates SEC-01. Cycle 2: the two reports read the in-repo half differently. Cycle 3: that divergence closed — security review §10.2 closes SEC-10/SEC-11, failure review §20.2 re-verifies FR-01(a) resolved and widened; **both still recorded FR-01(b), the environment half, as open and unaccepted at cycle 3.** 2026-08-28: the **Human Owner** decided the boundary (relayed by the Product Owner, Owner-confirmed the same day) **and acted on it**. Verification evidence is **attestation plus three read-only corroborating facts** (one logged-in account, `admin: false` on this repository, no token-bearing environment variable set) and is **not** independent filesystem proof — the absence of the default configuration directory could not be inspected, because that path is denied by the guard's own secret-path rule. |
| Publishing BOOT-001 in a **public** repository (disclosure decision, not a REQ) | QA-0005 | **[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) — Accepted (Human Owner, 2026-08-28); §2 superseded the same day, §1/§3/§4/§5 fully in force** | BOOT-001 | **SEC-20** (security review §9.5) and the cycle-3 analysis in security review §10.6; repository facts recorded read-only in security review §9.1/§10.6.3 and QA report §C2.0; [`open-questions.md`](open-questions.md) **OQ-0011 (Resolved; §2 of the answer superseded)**. Redaction of ADR-0003 executed under §3; **reviewer reports redact their own in the next cycle** — dependency tracked in [`BOOT-001-status.md`](../status/BOOT-001-status.md), and **more urgent since the branch is now pushed continuously**, so the detail those reports carry is already public. |
| Merge authority for `develop` and `main`; the Delivery Controller role (governance, not a REQ) | — | **[ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) — Accepted (Human Owner, 2026-08-28), then AMENDED by a superseding Human Owner correction the same day** | BOOT-001; **role active now — the BOOT-002 deferral is superseded and no such work order exists** | FR-08 (cycle 1, re-verified "still correctly escalated" in cycles 2 and 3); [`open-questions.md`](open-questions.md) **OQ-0008 (Resolved, then re-decided)**; [`docs/governance/raci.md`](../governance/raci.md) (row: **ACET Delivery Controller = A and R**, reviewers **C**, Human Owner **I only, not a gate**); [`operating-model.md`](../governance/operating-model.md) §3; [`team-charter.md`](../governance/team-charter.md); [`escalation-policy.md`](../governance/escalation-policy.md); [`definition-of-done.md`](../governance/definition-of-done.md); [`docs/work-orders/README.md`](../work-orders/README.md) and [`WORK-ORDER-TEMPLATE.md`](../work-orders/WORK-ORDER-TEMPLATE.md); [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md); `CLAUDE.md` §1/§3/§4/§8/§9; evidence: draft PR [#2](https://github.com/Shalom2935/finora/pull/2), commit `3193032a252e87b97d9dd531085521265bfb57af` |
| **Continuous-integration lifecycle: reviews gate the merge, not the commit, the push, or the draft PR** (governance, not a REQ) | QA-0005 | **Human Owner correction, 2026-08-28**, recorded as a dated amendment to [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) — **§2 superseded; §1, §3, §4 and §5 fully in force**, with §3 now binding at every push | BOOT-001 | [`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md) "Human Owner corrections, 2026-08-28"; `CLAUDE.md` §3/§4; [`operating-model.md`](../governance/operating-model.md) §2/§3/§4; [`raci.md`](../governance/raci.md); [`docs/work-orders/README.md`](../work-orders/README.md); [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md); [`open-questions.md`](open-questions.md) `OQ-0011`; evidence: commit `3193032a252e87b97d9dd531085521265bfb57af` pushed, draft PR [#2](https://github.com/Shalom2935/finora/pull/2) open, `develop` and `main` both unchanged at `84b6a4256f2ad106fc2b437b20e6b8cce015c981` |
| Security review absent from the acceptance criteria | QA-0005 | none — pending OQ-0009 | BOOT-001 | FR-15; [`docs/quality/SECURITY-REVIEW-TEMPLATE.md`](../quality/SECURITY-REVIEW-TEMPLATE.md); [`evidence-policy.md`](../quality/evidence-policy.md); QA report finding QA-10 (`CLAUDE.md` section 7 omitted the template — corrected) and the parallel omission in `CLAUDE.md` section 8, which is the Product Owner's to amend |
| Chain of custody for review verdicts (process control) | QA-0005 | none — control recorded, not a decision | BOOT-001 | FR-14; [`evidence-policy.md`](../quality/evidence-policy.md) "Chain of custody for review reports"; QA report finding QA-13 → [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md) now carries a QA, a security **and** a failure-review verdict section; [`docs/governance/raci.md`](../governance/raci.md) row "Commit review reports" |
| Missing `work-order` / `decision-request` GitHub labels | — | none — pending OQ-0010 | BOOT-001 | FR-19 |
| ACET token carries a `workflow` scope broader than the work order needs (least privilege, not a REQ) | QA-0005 | none — pending **OQ-0012**; scope reduction belongs to a **future work order** | BOOT-001 (observed), future WO (acted on) | Observed read-only during the 2026-08-28 credential-boundary verification recorded in [`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md); `CLAUDE.md` §6 (least privilege) and §9 (no CI without authorization); issue #1 §7 authorizes no CI. **Non-blocking for BOOT-001**; the same identity is `admin: false` on this repository. |

## BOOT-001 review evidence

The three independent reviews of BOOT-001 are the primary verification evidence
for this work order. Each has run **three cycles**; all three returned **FAIL**
in all three.

**Cycle 3 (current), 2026-08-28 — BOOT-001 is not merge-ready and a further
re-review is required** (the phrase "not push-permitted" that stood here was
superseded on 2026-08-28: pushing is not gated, **merging into `develop` is**)**:**

| Report | Role | Verdict | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | FAIL (narrow) — **self-revised from PASS** | 7 (QA-20 **High**; QA-14, QA-19 Medium; QA-15…QA-17 Low; QA-18 Informational) |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | FAIL | 5 (SEC-25 **High**; SEC-26…SEC-28 Medium; SEC-29 Low) |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | FAIL | 5 (FR-31 **High**; FR-32, FR-33 Medium; FR-34, FR-35 Low) plus new residual risk R11 |

Each cycle-3 FAIL turns on a **different** narrow High, and each was found by
testing a spelling the previous cycle had not tried. The reports simultaneously
record the strongest remediation of the three cycles: 29 of 30 prior findings
resolved or correctly escalated (failure review), all four cycle-2 blockers
closed and 22 of 24 prior findings resolved with no regression (security
review), all 13 prior QA findings resolved (QA report). Both halves are the
reviewers' own statements.

**Cycle 2 (history), 2026-08-28:**

| Report | Role | Verdict | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | FAIL (narrow) | 8 (QA-6, QA-7 Medium; QA-8…QA-12 Low; QA-13 Informational) — no Blocker, no High |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | FAIL | 15 (SEC-10 Critical; SEC-11…SEC-13 High; SEC-14…SEC-20 Medium; SEC-21…SEC-23 Low; SEC-24 Informational) |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | FAIL | 8 (FR-23 High; FR-24…FR-27 Medium; FR-28…FR-30 Low) plus new residual risks R9, R10 |

**Cycle 1 (history), 2026-08-28:**

| Report | Role | Verdict | Findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md) | `qa-engineer` | FAIL | 5 (QA-1 Blocker, QA-2 High, QA-3 Informational, QA-4 Minor, QA-5 process) |
| [`BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md) | `security-reviewer` | FAIL | 9 (SEC-01…SEC-02 Critical, SEC-03…SEC-05 High, SEC-06…SEC-07 Medium, SEC-08 Low, SEC-09 Informational) |
| [`BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md) | `failure-reviewer` | FAIL (must return to implementer) | 22 (FR-01 Blocker; FR-02, FR-03, FR-04, FR-06 High; FR-05, FR-07…FR-14 Medium; FR-15…FR-21 Low; FR-22 Informational) plus residual risks R1–R8 |

Counts and verdicts are quoted from the reports themselves; the reports are the
authoritative text and are not edited by the Scribe, in either cycle. See
[`docs/quality/README.md`](../quality/README.md) for the report index and
[`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md) for routing.

**Cycle-2 findings that trace to a Scribe-owned record rather than to code:**
FR-28(a)/(b)/(c) and QA report finding QA-8 (records describing a superseded
state), QA-6 and SEC-11 with FR-23 and SEC-16 (ADR-0002 claiming coverage that
was not verified), QA-10 (`CLAUDE.md` section 7's template list), QA-13
(PR-template verdict fields), and SEC-20 (publication of ADR-0003 → OQ-0011).

**Cycle-3 findings that trace to a Scribe-owned record rather than to code:**
**FR-35(a)** and **QA report finding QA-18** (ADR-0002 §3 limit 4 asserted
`Write`/`Edit` are uninspected — false; corrected, superseded text preserved);
**FR-35(b)** and the record half of **QA report finding QA-19** (ADR-0002 §5
listed all eleven divergences as `Open` after ten had been verified closed, and
the cycle-3 verdicts had not reached `docs/status/`, `docs/quality/README.md` or
this file — re-dated and reconciled).

Each is addressed in the record it names. **Addressing a record finding does not
close it** — the filing role re-verifies it in the next cycle, on its own
reproductions.

## Owner decisions, 2026-08-28

The first genuine external decisions this work order has received. Recorded by
the Project Scribe; **made by the Human Owner (`Shalom2935`)**.

**Attribution corrected later the same day, and the correction is itself
traceable.** These decisions reached the repository through the **Product
Owner** and were first recorded under a "PO DECISION" heading, so ADR-0003,
ADR-0004 and ADR-0005 initially named the Product Owner as decision owner. The
**Project Scribe** raised the authority delta as a fact without adjudicating it;
the **Engineering Lead** escalated it; the **Human Owner closed it** by
confirming directly and verbatim, **"I confirm those are my decision."** The
Product Owner is the relaying/originating party. Each ADR carries a **dated
Status-history row** for the correction — no prior row was rewritten. This
matters because `CLAUDE.md` §2 ranks Owner decisions **first**: the confirmation
is what makes ADR-0004's and ADR-0005's `Accepted` status legitimate rather than
the **FR-09** self-certification failure mode.

| Question | Outcome | Decision record | Consequential edits |
|---|---|---|---|
| `OQ-0008` — merge authority | **Resolved** (Owner-confirmed), then **RE-DECIDED the same day** — see the corrections row below | [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) | [`raci.md`](../governance/raci.md), [`operating-model.md`](../governance/operating-model.md), [`team-charter.md`](../governance/team-charter.md), [`escalation-policy.md`](../governance/escalation-policy.md), `CLAUDE.md` §1/§3/§4/§9 |
| `OQ-0011` — publication | **Resolved** (Owner-confirmed); **§2 of the answer superseded the same day**, §1/§3/§4/§5 in force | [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) | [`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md) redaction; [`BOOT-001-status.md`](../status/BOOT-001-status.md) (reviewer-report redaction dependency); root [`README.md`](../../README.md) |
| `OQ-0007` — credential boundary | **Decided, acted on, and `Accepted` for the boundary decision only; residual risk class reduced, not eliminated. Question resolved PENDING confirmation by the three independent cycle-4 reviewers** | [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md) Status history + verification section | [`open-questions.md`](open-questions.md), [`BOOT-001-status.md`](../status/BOOT-001-status.md), root [`README.md`](../../README.md), [`decisions/README.md`](../decisions/README.md) |
| Architecture remediation | **One final cycle authorized** | [ADR-0002 §6](../decisions/ADR-0002-local-enforcement-policy.md) | ADR-0002 Alternatives, Consequences, Amendment history |
| Attribution of the three decisions above | **Owner-confirmed 2026-08-28**; authority note **resolved** | Dated Status-history rows in [ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md), [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) | [`open-questions.md`](open-questions.md) authority note, [`decisions/README.md`](../decisions/README.md), [`BOOT-001-status.md`](../status/BOOT-001-status.md), [`raci.md`](../governance/raci.md), [`operating-model.md`](../governance/operating-model.md), [`team-charter.md`](../governance/team-charter.md), root [`README.md`](../../README.md) |
| **Correction A — continuous-integration lifecycle** (new, first recorded 2026-08-28) | **Decided by the Human Owner, directly.** Reviews gate the **merge only**; commit and push continuously; draft PR early and kept updated; reviews run **on the PR**; findings route to the responsible implementation agents; reviews rerun; `develop` merges on PASS; `main` only by the Owner. **Supersedes ADR-0005 §2 only.** | Dated amendment + Status-history row in [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md) | `CLAUDE.md` §3/§4/§8, [`operating-model.md`](../governance/operating-model.md) §2/§3/§4, [`raci.md`](../governance/raci.md), [`definition-of-done.md`](../governance/definition-of-done.md), [`docs/work-orders/README.md`](../work-orders/README.md), [`WORK-ORDER-TEMPLATE.md`](../work-orders/WORK-ORDER-TEMPLATE.md), [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md), [`open-questions.md`](open-questions.md) `OQ-0011`, [`docs/quality/README.md`](../quality/README.md), [`BOOT-001-status.md`](../status/BOOT-001-status.md), [`status/README.md`](../status/README.md), root [`README.md`](../../README.md) |
| **Correction B — merge authority for `develop`** (supersedes part of ADR-0004) | **Decided by the Human Owner, directly.** **ACET Delivery Controller = Accountable and Responsible**; reviewers **Consulted**; **Human Owner Informed only, explicitly not a gate**; role **active now**; the six-step obligation on PASS. **`main` untouched — Human Owner only, no agent ever.** | Dated superseding section + Status-history row in [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) | `CLAUDE.md` §1/§3/§4/§9, [`raci.md`](../governance/raci.md), [`operating-model.md`](../governance/operating-model.md), [`team-charter.md`](../governance/team-charter.md), [`escalation-policy.md`](../governance/escalation-policy.md), [`definition-of-done.md`](../governance/definition-of-done.md), [`docs/work-orders/README.md`](../work-orders/README.md) (BOOT-002 placeholder row removed, removal recorded), [`WORK-ORDER-TEMPLATE.md`](../work-orders/WORK-ORDER-TEMPLATE.md), [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md), [`open-questions.md`](open-questions.md) `OQ-0008`, [`ADR-0002`](../decisions/ADR-0002-local-enforcement-policy.md) cross-reference, [`docs/architecture/README.md`](../architecture/README.md), [`decisions/README.md`](../decisions/README.md), [`BOOT-001-status.md`](../status/BOOT-001-status.md), [`status/README.md`](../status/README.md), root [`README.md`](../../README.md) |
| Evidence for both corrections | Checkpoint commit `3193032a252e87b97d9dd531085521265bfb57af` on `wo/BOOT-001-governance`, pushed; **draft PR [#2](https://github.com/Shalom2935/finora/pull/2) → `develop`, open**; `develop` and `main` **both unchanged** at `84b6a4256f2ad106fc2b437b20e6b8cce015c981` | — | [`BOOT-001-status.md`](../status/BOOT-001-status.md) "Human Owner corrections, 2026-08-28" |

**`OQ-0009` and `OQ-0010` were not addressed and remain open.** Nothing has been
inferred from their absence. **`OQ-0012`** (ACET token `workflow` scope) was
opened on 2026-08-28 as a non-blocking follow-up for a future work order.

This matrix is intentionally sparse on the product side: BOOT-001 is
governance-only, so no requirement yet traces to an implementation or a test.
Update this table whenever a requirement gains a decision, an implementation, or
evidence — and whenever a review finding produces a decision or an open
question.
