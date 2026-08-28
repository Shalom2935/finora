# Quality

Independent review artifacts for Finora. Reviews are performed by a role and
context independent of the implementer (`CLAUDE.md` section 7); reviewers file
findings and never silently rewrite the work under review.

## Policy and templates

- [`evidence-policy.md`](evidence-policy.md) — what counts as evidence, the
  chain-of-custody rule for review verdicts, and how to cite a test suite.
- [`QA-REPORT-TEMPLATE.md`](QA-REPORT-TEMPLATE.md) — acceptance-criteria
  verification. Findings use `QAF-XXXX`.
- [`SECURITY-REVIEW-TEMPLATE.md`](SECURITY-REVIEW-TEMPLATE.md) — threat model,
  secrets/privilege scan. Findings use `SEC-XXXX`.
- [`FAILURE-REVIEW-TEMPLATE.md`](FAILURE-REVIEW-TEMPLATE.md) — failure modes and
  residual risks the acceptance criteria did not anticipate. Findings use
  `FR-XXXX`.

Finding-ID prefixes are registered in
[`docs/requirements/traceability.md`](../requirements/traceability.md).
`QA-XXXX` is reserved for **quality attributes**
([`docs/product/quality-attributes.md`](../product/quality-attributes.md)) and
must not be used for a finding.

## Reports by work order

### BOOT-001 — governance and Claude Code operating system ([#1](https://github.com/Shalom2935/finora/issues/1))

Each report has run for **three cycles**. Cycle-3 verdicts are current; cycle-1
and cycle-2 verdicts are kept as history.

**Cycle 3 (current), 2026-08-28:**

| Report | Role | Verdict | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](BOOT-001-qa-report.md) | `qa-engineer` | **FAIL (narrow)** — self-revised from an initial PASS | 7 (QA-14 … QA-20): **1 High (QA-20)**, 2 Medium, 3 Low, 1 Informational |
| [`BOOT-001-security-review.md`](BOOT-001-security-review.md) | `security-reviewer` | **FAIL** | 5 (SEC-25 … SEC-29): **1 High (SEC-25)**, 3 Medium, 1 Low |
| [`BOOT-001-failure-review.md`](BOOT-001-failure-review.md) | `failure-reviewer` | **FAIL** | 5 (FR-31 … FR-35): **1 High (FR-31)**, 2 Medium, 2 Low, plus residual risk R11 |

Each cycle-3 FAIL turns on a **different** narrow High, each found by testing a
spelling the previous cycle had not tried. The same reports record the strongest
remediation of the three cycles — 29 of 30 prior findings resolved or correctly
escalated, all four cycle-2 blockers closed with no regression, all 13 prior QA
findings resolved. Both halves are the reviewers' own statements, and both
belong in any summary of this cycle.

**Cycle 2 (history), 2026-08-28:**

| Report | Role | Verdict | New findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](BOOT-001-qa-report.md) | `qa-engineer` | **FAIL (narrow)** | 8 (QA-6 … QA-13): 2 Medium, 5 Low, 1 Informational — **no Blocker, no High** |
| [`BOOT-001-security-review.md`](BOOT-001-security-review.md) | `security-reviewer` | **FAIL** | 15 (SEC-10 … SEC-24): 1 Critical, 3 High, 7 Medium, 3 Low, 1 Informational |
| [`BOOT-001-failure-review.md`](BOOT-001-failure-review.md) | `failure-reviewer` | **FAIL** — "a narrow, mechanical FAIL, not a repeat of cycle 1" | 8 (FR-23 … FR-30): 1 High, 4 Medium, 3 Low, plus residual risks R9–R10 |

**Cycle 1 (history), 2026-08-28:**

| Report | Role | Verdict | Findings |
|---|---|---|---|
| [`BOOT-001-qa-report.md`](BOOT-001-qa-report.md) | `qa-engineer` | **FAIL** | 5 findings (1 Blocker, 1 High, 1 Informational, 1 Minor, 1 process) — all re-verified resolved in cycle 2 |
| [`BOOT-001-security-review.md`](BOOT-001-security-review.md) | `security-reviewer` | **FAIL** | 9 findings (2 Critical, 3 High, 2 Medium, 1 Low, 1 Informational) — 7 resolved, 1 partial, 1 unresolved by design |
| [`BOOT-001-failure-review.md`](BOOT-001-failure-review.md) | `failure-reviewer` | **FAIL (must return to implementer)** | 22 findings (1 Blocker, 4 High, 9 Medium, 7 Low, 1 Informational) plus residual risks R1–R8 — 20 resolved or escalated; FR-01(b) open and unaccepted |

**BOOT-001 is not merge-ready, and a further re-review is required** before any
completion claim; each report states that its findings close only when the role
that filed them re-verifies them. See
[`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md).

**Reviews run against the pull request, and they gate the merge.** Per the
**Human Owner's correction of 2026-08-28** (a dated amendment to
[ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md), which
supersedes its §2): implementers commit frequently and push continuously, the
draft PR to `develop` is opened after the first meaningful push and kept
updated, the three independent reviews are performed **on the PR**, findings are
assigned to the **responsible implementation agents**, and the **reviews rerun**
after each fix. **`develop` is merged — by the ACET Delivery Controller — only
once all required checks and independent reviews PASS.** Nothing before that
merge is gated by a review. BOOT-001 is currently pushed at commit
`3193032a252e87b97d9dd531085521265bfb57af` with draft PR
[#2](https://github.com/Shalom2935/finora/pull/2) open.

**A redaction each reviewer owns.** ADR-0005 §3 removes host/account-specific
operational detail that provides no public value, and **§3 is fully in force** —
it now binds at **every** push. The Scribe executed it in the records it owns;
**the same detail is in all three reports, and only their authors may edit
them**, so each reviewer redacts its own during the next review cycle. The
security review's own analysis (§10.6.2) is that a partial redaction is security
theatre — and since the branch is now pushed continuously, **that detail is
already public**, which makes the reviewer-owned redaction more urgent, not less.
What stays public is unambiguous: the controls, the guard, and the regression
suite — **security may never depend on hiding the hook implementation**
(ADR-0005 §5).

All reports were produced in contexts independent of the implementer and of each
other. Verdicts and counts above are quoted from the reports; **the reports
themselves are their authors' record and are not edited by the Project Scribe or
by any implementer.** Where a later review corrects an earlier one (FR-08
corrects the QA report's "exactly one A per row" claim, which that report
accepts and withdraws in cycle 2; FR-06 finds QA-4's remediation insufficient;
FR-13 finds SEC-09's conclusion overstated, which the security review accepts in
its §9.6), the correction is recorded in the later report and in
[`docs/requirements/traceability.md`](../requirements/traceability.md) — the
earlier report is left as filed.

Two cycle-2 findings were about a report's **own content** and were therefore
routed to that report's author, not to the Scribe: QA-7 and SEC-21 both reported
machine-specific absolute paths in
[`BOOT-001-failure-review.md`](BOOT-001-failure-review.md). Neither reporting
role edited that file, and neither did the Scribe. In cycle 3 the QA role
re-verified QA-7 resolved on its own scan and the security review records SEC-21
as properly redacted — those are their findings, recorded here.

Governance and record findings routed to the Project Scribe are addressed in
[`ADR-0002`](../decisions/ADR-0002-local-enforcement-policy.md) (amended after
cycles 2 and 3; see its Amendment history, §5 and §6),
[`ADR-0003`](../decisions/ADR-0003-github-identity-escalation-risk.md),
[`ADR-0004`](../decisions/ADR-0004-merge-authority-delivery-controller.md),
[`ADR-0005`](../decisions/ADR-0005-public-repository-disclosure-policy.md),
[`docs/requirements/open-questions.md`](../requirements/open-questions.md)
(OQ-0007 … OQ-0012), [`docs/governance/raci.md`](../governance/raci.md), and
[`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md). Hook and
configuration findings are routed to an implementer and return to the filing
reviewer role for re-verification.

**A rule the cycle-3 security review put on the record, which applies to this
page too.** `SEC-25`'s severity comes from the documentation asserting a gap was
**"CLOSED (deny)"** when it was not — every downstream reader inherited the claim
and had no reason to re-test it. **No index, ADR, or status entry may mark a
guard behaviour closed on anything other than a reviewer's own
re-verification.**

## Adding a report

1. Copy the matching template to `docs/quality/<WORK-ORDER-ID>-<kind>.md`
   (`-qa-report`, `-security-review`, `-failure-review`).
2. Mint findings with the registered prefix for that report kind.
3. Add a row to this page under the work order's heading.
4. The report is committed by the role named in
   [`docs/governance/raci.md`](../governance/raci.md) ("Commit review reports"),
   not by its author, and the PR body quotes its verdict line and finding count
   (see [`evidence-policy.md`](evidence-policy.md)).

## Related

- [`docs/security/secrets-policy.md`](../security/secrets-policy.md)
- [`docs/governance/definition-of-done.md`](../governance/definition-of-done.md)
  — which reviews a work order must pass before it is done.
