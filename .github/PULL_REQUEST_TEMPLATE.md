<!--
Every PR traces to a work order. Fill in every section — an empty section
reads as "not considered", not as "not applicable". If a section truly
doesn't apply, say so explicitly and why.

THIS PR BODY IS A LIVING ARTIFACT, NOT AN END-OF-WORK REPORT.
Open it as a draft after the first meaningful push and keep it updated as the
work proceeds. QA, Security and Failure review THIS PR; their findings go to
the responsible implementation agents, who fix, commit and push to the same
branch, after which the reviews rerun. Sections below are expected to change
between cycles — say which cycle a verdict comes from.

A PR TARGETING `develop` IS INTERNAL. It must never require Human Owner review
or Human Owner merge. Once all required checks and independent reviews PASS,
the ACET Delivery Controller updates this body with the final evidence, marks
the PR ready, merges it into `develop`, verifies that `develop` advanced as
expected and that `main` is unchanged, and reports the completed integration.

A PR TARGETING `main` IS A PRODUCTION RELEASE PR. Only the Human Owner reviews
and merges it. No agent may ever merge `main`.
-->

## PR type and merge path

- [ ] Internal PR to `develop` — merged by the **ACET Delivery Controller**
      after all required checks and independent reviews PASS.
- [ ] Production release PR to `main` — reviewed and merged by the **Human
      Owner** only. **No agent may ever merge `main`.**

Current review cycle: `<n>` — verdicts below are from cycle `<n>`.

## Work order

- Work-order ID / issue: `Closes #<N>`
- Linked requirement/quality-attribute IDs: <REQ-XXXX, QA-XXXX, or "none — governance-only">

## Scope

What this PR actually changes, in one or two sentences. If anything here is
outside the linked work order's stated deliverables, explain why.

## Exact file delta

<!-- Paste `git diff --stat` output or an equivalent summary. -->

## Risks

What could go wrong if this is merged, and how likely/severe. Include any
residual risk explicitly accepted rather than fixed.

## Evidence

Reproducible validation actually run, with commands and results (not just
claims). No fabricated results.

<!--
Review verdicts: chain of custody.
For EACH of the three sections below, quote VERBATIM from the committed
report — (1) its verdict line, (2) its finding count and severity breakdown,
(3) the path of the committed file. Reviewers do not commit their own
reports, so quoting is what makes a divergence between the filed report and
the committed one visible to a human. See `docs/quality/evidence-policy.md`,
"Chain of custody for review reports". Paraphrasing a verdict, or reporting
only the latest review cycle when several have run, defeats the control.
-->

## QA findings

QA verdict line, finding count and severity breakdown, and the path of the
committed QA report (`docs/quality/<WORK-ORDER-ID>-qa-report.md`) — or
"not yet run" if this PR is opened before review, which is the normal case: the
draft PR is opened after the first meaningful push and the review runs against
it. State which cycle the verdict is from, and how many cycles have run.

## Security impact

Security-review verdict line, finding count and severity breakdown, and the
path of the committed security review
(`docs/quality/<WORK-ORDER-ID>-security-review.md`). If no security review
was required, say so and state explicitly what changed that's
security-relevant (secrets handling, hook/settings changes, GitHub-facing
automation) and what didn't.

## Failure review

Failure-review verdict line, finding count and severity breakdown, and the
path of the committed failure review
(`docs/quality/<WORK-ORDER-ID>-failure-review.md`), plus the residual risks it
records and whether each is fixed, explicitly accepted (naming the accepter),
or still open. "No residual risk" is a claim that needs the report behind it.

## Documentation delta

Which docs changed alongside the code, and which docs still need a
follow-up (if any).

## Rollback / recovery notes

How to revert this change if needed, and whether reverting has any data or
state implications. Write "straightforward git revert, no state impact" if
that's genuinely true.

## Unresolved decisions

Anything still open that the Owner or Product Owner needs to weigh in on,
with a link to the decision-request issue if one exists. List every question
marked **BLOCKING** in `docs/requirements/open-questions.md` here, in one
place, rather than scattering them through the sections above. Write "none"
if genuinely none.

**An unresolved decision is not a reason to route this PR to the Human Owner for
merge.** If it targets `develop`, it is internal: it is merged by the ACET
Delivery Controller once checks and reviews pass, and anything the Owner needs to
weigh in on is escalated separately
(`.github/ISSUE_TEMPLATE/decision-request.md`).

## Merge record — filled in by the ACET Delivery Controller (internal PRs only)

- [ ] All required checks PASS.
- [ ] All applicable independent reviews PASS (QA, Security, Failure), quoted
      above from the committed reports, with the cycle count.
- [ ] PR body updated with final evidence; PR marked ready.
- [ ] Merged into `develop` with the repository-approved merge method.
- [ ] `develop` verified at the expected result (state the resulting SHA).
- [ ] **`main` verified unchanged** (state the SHA, and that it is the
      pre-merge one).
- [ ] Completed internal integration reported.

Leave this section untouched on a release PR to `main` — the Human Owner merges
those, and no agent may ever merge `main`.
