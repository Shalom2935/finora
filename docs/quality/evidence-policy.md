# Evidence Policy

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:** QA Engineer
(content), Project Scribe (recording changes)

## Principle

A claim without evidence is not done. "It should work" and "I ran the
tests" are not evidence — the actual command and its actual output are.

## Requirements for evidence

1. **Reproducible.** Anyone with repository access and the stated
   environment can re-run the same command and expect the same class of
   result. Include the exact command, not a paraphrase.
2. **No secrets.** Evidence must not contain tokens, credentials, private
   keys, `.env` contents, or private environment dumps — redact or
   summarize instead (`docs/security/secrets-policy.md`).
3. **No fabrication.** Never state a test passed, a command ran, or a
   review occurred if it didn't. If something couldn't be verified, say so
   explicitly rather than implying it was checked.
4. **Static vs. dynamic, labeled.** Distinguish evidence that was actually
   executed (dynamic: tests run, hooks exercised) from evidence that is
   purely structural (static: JSON/YAML validity, file existence, link
   checks). Both are useful; conflating them overstates confidence.
5. **Attributable.** Evidence in a report names who/what produced it (which
   role, which command) and when.
6. **Verdicts are quoted in the PR, not just committed.** See "Chain of custody
   for review reports" below.

## Chain of custody for review reports

Reviewers do not commit their own reports — QA, security, and failure review
roles are barred from committing, so someone else stages the file. On a
self-referential work order, that someone can be the party under review. Git
alone would not distinguish a faithfully committed report from one softened
before commit.

**Rule.** The PR body must quote, verbatim, for **each** review report it
carries:

- the report's **verdict line** (e.g. `Verdict: FAIL (must return to
  implementer)`), and
- the report's **finding count and severity breakdown** (e.g. "22 findings: 1
  Blocker, 4 High, 9 Medium, 7 Low, 1 Informational"), and
- the path of the committed report.

A human comparing the PR body against the committed file can then see any
divergence. This does not make the chain cryptographically sound; it makes a
divergence *visible*, which is the property that was missing. Responsibility is
assigned in `docs/governance/raci.md` ("Commit review reports").

Where a report has been through **more than one review cycle**, quote the
current cycle's verdict *and* say how many cycles have run. A verdict quoted
without its cycle lets a stale PASS stand in for a live FAIL.

[`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md)
carries one section per report — `## QA findings`, `## Security impact`,
`## Failure review` — so a missing verdict shows up as an empty section rather
than as an absent field. The failure-review section was added to remediate
**QA report finding QA-13**, which found that the template made it possible to
satisfy issue #1 section 5.G and still miss the failure-review verdict that
section 9 and this policy both require.

This rule was added to remediate **FR-14** in
[`BOOT-001-failure-review.md`](BOOT-001-failure-review.md).

## What evidence looks like per artifact type

| Artifact | Minimum evidence |
|---|---|
| Governance/docs change | Markdown link check result; confirmation the file exists at the path a README/index claims. |
| `.claude/settings.json` / hooks change | `jq empty` (or equivalent) validity check; hook fixture-test suite results (`.claude/hooks/tests/`). |
| Subagent definition | YAML frontmatter parses; `name` is unique and lowercase-hyphenated; `tools` list matches least-privilege intent. |
| Product code (future work orders) | Actual test-suite run and output; not applicable to BOOT-001. |
| Independent security review | A report using `docs/quality/SECURITY-REVIEW-TEMPLATE.md`: threat model assessed, safe methodology stated, each finding with mechanism + exact reproduction + impact, a secrets/privilege scan result, and an explicit confirmation of what the review did not do. Required by `docs/governance/definition-of-done.md` for any change touching hooks, settings, secrets handling, or GitHub-facing automation. |
| PR / completion report | Exact changed-file list (`git status` / `git diff --stat`), validation commands run, and the QA / security / failure-review verdict lines and finding counts quoted verbatim (see "Chain of custody for review reports"). |

## Fabrication is a stop-the-line issue

If a reviewer (QA, security, or failure) finds fabricated or unverifiable
evidence, that is itself a finding — filed against the report that made the
claim, not silently corrected.

## Counting a fixture or test suite as evidence

Do **not** inline a frozen numerator (`45/45 fixtures passed`) as the headline
evidence for a suite that is still changing or that depends on the environment
it runs in. Cite the command, the fact that **the suite exits 0**, a pasted
tail of its output, and a link to the suite — a hardcoded count goes stale the
moment a fixture is added, and a non-hermetic suite will not reproduce for the
Owner or for CI. This follows **FR-06** in
[`BOOT-001-failure-review.md`](BOOT-001-failure-review.md), which showed the
`45/45` claim exits `1` in an environment with one variable changed.

## Templates

- [`QA-REPORT-TEMPLATE.md`](QA-REPORT-TEMPLATE.md)
- [`SECURITY-REVIEW-TEMPLATE.md`](SECURITY-REVIEW-TEMPLATE.md)
- [`FAILURE-REVIEW-TEMPLATE.md`](FAILURE-REVIEW-TEMPLATE.md)

Finding IDs use the prefixes registered in
[`docs/requirements/traceability.md`](../requirements/traceability.md):
`QAF-XXXX` (QA findings), `SEC-XXXX` (security findings), `FR-XXXX` (failure
findings). `QA-XXXX` is reserved for quality attributes and must not be used
for a finding.
