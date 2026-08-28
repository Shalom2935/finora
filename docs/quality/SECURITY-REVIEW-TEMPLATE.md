# Security Review: <WORK-ORDER-ID>

- **Reviewer:** <role/context — must be independent of the implementer>
- **Date:** YYYY-MM-DD
- **Work order / issue:** <link>
- **PR reviewed:** <link, or branch + commit SHA if pre-PR>
- **Verdict:** Pass | Pass with notes | Fail
- **Finding IDs:** use the `SEC-XXXX` prefix registered in
  `docs/requirements/traceability.md`. Do not reuse `QA-XXXX` (quality
  attributes) or `REQ-XXXX`.

## Scope of this review

What was checked, and explicitly what was NOT checked (e.g. "acceptance-criteria
coverage is the QA report; residual-risk/failure-mode analysis is the failure
review"). Name the inputs read in full.

## Threat model and trust boundaries

State the trust model this review is assessing against, in the repository's own
terms — what is claimed to be the authoritative control, what is claimed to be
defense-in-depth only, and what is out of scope entirely. Then list the
boundaries actually assessed.

If the review finds that a stated boundary does not hold (e.g. two "independent"
layers turn out to be reachable from the same place), say so explicitly rather
than downgrading findings on the strength of a premise the review did not test.

## Methodology

How the review was conducted, and specifically **what was not executed**. A
security review must not perform the destructive action it is assessing:
describe the safe technique used instead (e.g. passing a command only as a
JSON payload to a hook's stdin, read-only API calls, code reading).

List the read-only commands that genuinely were run.

## Findings

| ID | Severity | Affected file(s) | Finding |
|---|---|---|---|
| SEC-0001 | Critical / High / Medium / Low / Informational | <path> | <one-line statement of the defect> |

Then one subsection per finding:

### SEC-0001 — <severity>: <short title>

- **Mechanism:** why it happens, at the level of the code or configuration.
- **Reproduction:** the exact command(s) and the actual output. Never a
  paraphrase.
- **Realistic impact:** who/what is exposed, and whether it needs adversarial
  intent or merely an ordinary mistake.

If there are no findings, state that explicitly rather than leaving the table
empty with no comment. If a finding is a **false positive** (over-blocking
rather than under-blocking), label it as such — it is still a defect, but a
different kind.

## Secrets and privilege scan

- Secret/credential/private-key patterns across the changed files: result.
- Machine-specific absolute paths (`/home/...`, `/Users/...`, `C:\Users...`):
  result.
- Tool grants / least privilege: which roles hold which tools, and whether the
  grant actually delivers the property it is claimed to deliver.
- Dependency surface introduced by the change, if any.

**No secret value may appear in this report** — name the location, pattern, or
command class, never the value (`docs/security/secrets-policy.md` rule 2).

## Coverage gaps and explicit non-findings

What this review could not test, and what it deliberately did not treat as a
finding (with the reason). Record positive verifications too, so they are not
re-litigated.

## Verdict

**Pass | Pass with notes | Fail**, with the reasoning stated from this review's
own evidence. A Pass is not permitted while an unresolved Critical or High
finding stands.

## Required remediation

Numbered, routed to an implementer role — a security review reports findings
and does not rewrite the implementation it is assessing. State explicitly that
each item returns to this same reviewer role for re-verification.

Flag any finding that implies a **decision** rather than a fix
(`docs/governance/escalation-policy.md` threshold 5): those route to the
Product Owner or Owner and are recorded by the Project Scribe as an ADR and an
open question, not resolved by the reviewer.

## Re-verification (fill in after a fix is returned)

| Finding ID | Fix commit/PR | Re-checked how | Result |
|---|---|---|---|
| SEC-0001 | <link> | <method> | Pass / Fail |

## Confirmation of what this review did NOT do

Explicitly confirm: no commit, push, PR, merge, issue comment, label creation,
deployment, credential mutation, repository-administration action, or history
rewrite; no implementation, governance, or other reviewer's file edited; no
destructive command actually executed; no secret read or printed.

## Evidence policy compliance

Confirm this report follows `docs/quality/evidence-policy.md`: reproducible
commands, static vs. dynamic checks labeled separately, no secrets, no
fabricated results, everything attributable to this role and date.
