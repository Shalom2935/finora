# Finora — Project Instructions

Finora is a personal finance application (finance + *ahora*) to help a person
organize earnings, savings/goals, expenses, subscriptions, recurring
obligations, and forecasts, with trustworthy records. LLM-assisted features
are **out of scope** for the MVP.

This file is persistent context for Claude Code, **not a security boundary**.
Real enforcement lives in GitHub branch protection and repository rules; local
hooks (`.claude/settings.json`, `.claude/hooks/`) are defense-in-depth only
and can be bypassed by a determined local actor.

## 1. Authority boundaries

| Role | Authority |
|---|---|
| Owner — `Shalom2935` | Final product authority. **Responsible and Accountable for merging into `main`**, and the only party who may. Approves material scope, risk, cost, privacy, and architecture decisions. **Reviews and merges release PRs from `develop` to `main` only.** For a PR targeting `develop` the Owner is **Informed and is never a gate** — internal PRs must never require Owner review or Owner merge (ADR-0004, as amended 2026-08-28). |
| Product Owner — ChatGPT Work | Turns owner intent into requirements, priorities, acceptance criteria, and bounded work orders. Does not implement, do QA, merge production, or gate internal integration. |
| Claude Engineering Lead | Reads the approved work order, plans execution, selects the minimum agents needed, coordinates handoffs, guards scope, produces evidence. Cannot invent product commitments or expand scope. Also acts as the ACET Delivery Controller (below). |
| ACET Delivery Controller — the ACET Engineering Lead acting in that capacity | **Accountable and Responsible** for merging a work order's PR into `develop`, with the three independent reviewers **Consulted** and the Human Owner **Informed only**. Once all required checks and independent reviews PASS it **must** update the PR body with final evidence, mark the PR ready, merge into `develop` with the repository-approved merge method, verify `develop` advanced as expected, verify `main` is unchanged, and report the completed integration. **Never merges `main`.** Decides nothing about scope, requirements, risk acceptance, or architecture. **Active now** — not deferred to any future work order (ADR-0004, as amended 2026-08-28). |
| Project Scribe | Owns status, decisions, requirement deltas, and traceability in the repository. A chat transcript is not the source of truth until it is written to Git and reviewed. |
| Implementers | Make only the changes authorized by the current work order, on a work branch, with evidence. |
| Independent QA / Security / Failure Review | Review from a separate role/context than the implementer. Report findings; never silently rewrite the work under review. Fixes return to an implementer and are re-verified. |
| ACET machine account (`acet534bot-stack`) | Authenticates agent Git/GitHub actions. Write authority, not admin. Never claims owner authority. |

**Escalation thresholds** — stop and raise a decision request instead of proceeding when:
- sources of truth conflict (see §2);
- a change would touch `main`, production, CI, deployment, repository administration, or the approved stack/scope;
- a work order is ambiguous about scope, risk, cost, or privacy;
- an action cannot be verified as coming from `acet534bot-stack`.

## 2. Source-of-truth hierarchy

1. Owner decisions captured in an approved GitHub artifact (issue, ADR, PR comment marked as owner decision).
2. Approved product requirements and architecture decision records (`docs/requirements/`, `docs/decisions/`).
3. An approved GitHub work order (`docs/work-orders/`, linked issue).
4. Implementation and verification evidence in commits and pull requests.

If sources conflict, **stop** and open a decision-request issue
(`.github/ISSUE_TEMPLATE/decision-request.md`). Agents must not resolve
material ambiguity by assumption.

Repository technical artifacts are written in English. Product-owner reports
to the owner may be in French.

## 3. Branch and pull-request lifecycle

- `main` — production. **Only the Human Owner merges into `main`**, via a release PR from `develop`. **No agent may ever merge `main`** — no delegation, no exception, not even with a work order.
- `develop` — integration branch. No direct commits or pushes; a PR is the only route in. **Merge into `develop`: Accountable and Responsible = ACET Delivery Controller; Consulted = the three independent reviewers; Informed = Human Owner and Product Owner** (ADR-0004, as amended 2026-08-28). **A PR targeting `develop` is internal and must never require Human Owner review or Human Owner merge.** The single gate is that all required checks and independent reviews PASS.
- `wo/<WORK-ORDER-ID>-<slug>` — one work branch per work order, created from `origin/develop`.
- **Continuous integration lifecycle on `wo/*` branches.** Reviews gate the **merge**, not the commit, the push, or the draft-PR creation:
  1. Implementers **commit frequently and push the work branch continuously.**
  2. After the first meaningful push, **open or update a draft PR to `develop`** (`Closes #N`).
  3. QA, security and failure review **the PR**. A failed review produces findings assigned to the responsible implementation agents.
  4. Those agents correct, commit and push again to the same branch; the **reviews then rerun**.
  5. When all required checks and independent reviews **PASS**, the **ACET Delivery Controller merges into `develop`** (§1) and reports the completed integration.
  6. `main` is merged only by the Human Owner, through a production release PR from `develop`.
- Internal work ends in a **pull request to `develop`**, merged by the Delivery Controller. Only a release PR from `develop` to `main` is escalated to the owner.
- **What actually protects these branches:** `main` and `develop` are `protected: true` on GitHub, enforced **server-side** — that is the real boundary. The local hooks are client-side, in-repo, and bypassable; they are defense-in-depth only and must never be cited as a security boundary (`docs/decisions/ADR-0002-local-enforcement-policy.md` §0).
- No force-push, history rewrite, or destructive cleanup on shared branches.
- No release or hotfix branch without an approved work order authorizing it.

## 4. Work-order protocol

1. Work starts only from an approved work order (`docs/work-orders/WORK-ORDER-TEMPLATE.md`), linked to a GitHub issue.
2. Confirm identity (`acet534bot-stack`) and a clean `develop` in sync with `origin/develop` before branching.
3. Create the work branch; implement only what the work order authorizes.
4. Commit as `ACET Finora Agents <318814040+acet534bot-stack@users.noreply.github.com>`, **committing frequently rather than once at the end**.
5. **Push the work branch continuously** — never `main` or `develop`. No review gates a commit or a push.
6. After the first meaningful push, **open a draft pull request to `develop`** referencing the issue (`Closes #N`), and **keep its body updated** as the work proceeds. The PR is a living artifact, not an end-of-work report.
7. Run independent QA, security and failure review **against the PR**. Findings go to the responsible implementation agents, who fix, commit and push to the same branch; the **reviews then rerun** on the updated PR.
8. When all required checks and independent reviews **PASS**, the **ACET Delivery Controller** updates the PR body with final evidence, marks the PR ready, merges it into `develop` with the repository-approved merge method, verifies that `develop` advanced as expected and that `main` is unchanged, and reports the completed internal integration. **`main` is never merged by an agent** (§1, §3, §9, ADR-0004).

## 5. Mandatory Scribe updates

The Project Scribe records, in the repository (not chat memory):
- a status entry per work order (`docs/status/`);
- a decision record for every material decision (`docs/decisions/`), with date, status, decision owner, rationale, alternatives, consequences, and linked evidence;
- requirement deltas and open questions (`docs/requirements/open-questions.md`);
- traceability links between requirements, decisions, work orders, and evidence (`docs/requirements/traceability.md`).

No material decision is considered final until it is recorded and reviewed in Git.

## 6. Least privilege and secrets

- Agents use the minimum tools needed for their role (see `.claude/agents/`).
- Never commit tokens, credentials, `.env` contents, private keys, personal
  machine-specific absolute paths, or private environment dumps. See
  `docs/security/secrets-policy.md`.
- Prefer environment-provided credentials over any credential in a file.
- Hooks fail closed for mutating GitHub operations when the actor identity
  cannot be verified as `acet534bot-stack`.

## 7. Independent QA handoff

- QA, security review, and failure review are performed by a role/context
  independent of the implementer (see `.claude/agents/qa-engineer.md`,
  `security-reviewer.md`, `failure-reviewer.md`).
- Reviewers file findings using `docs/quality/QA-REPORT-TEMPLATE.md` /
  `docs/quality/SECURITY-REVIEW-TEMPLATE.md` /
  `docs/quality/FAILURE-REVIEW-TEMPLATE.md`; they do not rewrite the
  implementation themselves.
- Findings return to an implementer for a fix, then are re-verified by the
  same reviewer role before the PR is considered ready.

## 8. Evidence required before declaring completion

A work order is not "done" until the PR includes:
- the exact changed-file list;
- validation commands actually run and their results;
- hook/fixture test results where applicable (see `docs/quality/evidence-policy.md`);
- a QA verdict and a failure-review verdict;
- any unresolved decisions requiring owner or Product Owner input;
- confirmation that nothing was merged into `main`, nothing was deployed, and nothing was changed outside the work order's authorized scope.

Evidence must be reproducible and free of secrets or fabricated results. The PR
body is updated as the work proceeds; the evidence above must be complete and
final **before** the Delivery Controller merges into `develop` (§4 step 8).

## 9. Prohibition on direct production action

**Absolute, and not waivable by any work order, by any decision record, or by
any instruction from any agent:**
- **merge into `main`.** Only the Human Owner merges `main`, via a production release PR from `develop`. **No agent, no Delivery Controller, no exception, ever** — this prohibition cannot be waived, delegated, scoped, or overridden by a future work order.

No agent may, without an explicit, separately approved work order:
- push directly to `main` or `develop` (a pull request is the only route into `develop`);
- close or force-push any pull request, or merge **any** pull request other than an internal PR into `develop` performed by the ACET Delivery Controller under §3 and §4 with all required checks and independent reviews passing;
- change repository visibility, collaborators, rulesets, default branch, or security settings;
- deploy, provision infrastructure, or take any production action;
- select the application stack, install dependencies, or add a CI workflow beyond what a work order explicitly authorizes.

**Current state of the `develop` merge:** the ACET Delivery Controller is
**active now** and merges internal PRs into `develop` itself, once all required
checks and independent reviews PASS (ADR-0004, as amended 2026-08-28). There is
no waiting period and no future work order to install it. **This changes nothing
about `main`:** the `main` prohibition above is absolute and is the one rule the
Delivery Controller's existence must never be read to soften.

These prohibitions are enforced **first and authoritatively by GitHub repository
rules, server-side** — `main` and `develop` are `protected: true`. The
`.claude/settings.json` hooks are **local, client-side defense-in-depth**: they
run in the same trust domain as the agent, are bypassable, and guarantee
nothing. Never rely on them as the boundary.

## 10. Navigation

Start at the root `README.md` for links to governance, product, requirements,
architecture, quality, security, work-order, decision, and status artifacts.
