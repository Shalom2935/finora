<!--
Every PR traces to a work order. Fill in every section — an empty section
reads as "not considered", not as "not applicable". If a section truly
doesn't apply, say so explicitly and why.
-->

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
"not yet run" if this PR is opened before review per the work-order protocol.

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
