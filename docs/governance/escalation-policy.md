# Escalation Policy

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:**
Project Scribe

## When to stop and escalate

Stop implementation and raise a decision request
(`.github/ISSUE_TEMPLATE/decision-request.md`) instead of proceeding when:

1. **Sources of truth conflict** — an owner decision, requirement, ADR, or
   work order disagrees with another (`CLAUDE.md` section 2).
2. **Scope would touch a protected surface** — `main`, production, CI,
   deployment, repository administration (visibility, collaborators,
   rulesets, default branch, security settings), or any action the current
   work order does not explicitly authorize.
3. **Material ambiguity** — the work order is unclear about scope, cost,
   privacy impact, or risk, and proceeding would require guessing.
4. **Identity cannot be verified** — a mutating GitHub operation is needed
   but `gh api user --jq .login` does not resolve to `acet534bot-stack`.
5. **A review finding implies a decision, not just a fix** — e.g. security
   or failure review surfaces a risk that needs an explicit accept/reject
   call rather than a mechanical correction.

## What "escalate" means concretely

- Open a decision-request issue describing the conflict/ambiguity, the
  options, and what is blocked by it.
- Record the open question in `docs/requirements/open-questions.md` (Scribe
  owns this).
- Do not proceed on the ambiguous part of the work; unrelated,
  unambiguous, already-authorized parts of the work order may continue.
- Route the decision request to the Product Owner for product/requirements
  ambiguity, or directly to the Owner for anything touching `main`,
  production, cost, or privacy.

## Escalation thresholds by impact

| Impact | Who decides | Where recorded |
|---|---|---|
| Requirement/priority ambiguity | Product Owner | ADR + requirement update |
| Architecture/technology choice not yet authorized | Owner (via new/updated work order) | ADR |
| Anything touching `main` or production | Human Owner only; agents may never merge `main` | ADR + release PR |
| Routine integration of a reviewed work order into `develop` | **Not an escalation.** Accountable **and** Responsible = the **ACET Delivery Controller**; the three independent reviewers are Consulted; the Human Owner is **Informed only and is explicitly not a gate**. **Never route this to the Owner** — an internal PR must never require Owner review or Owner merge ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), as amended 2026-08-28) | PR + status entry |
| A reviewed internal PR that has passed all checks and reviews and is sitting unmerged | **Not an escalation, and not an Owner question.** The Delivery Controller merges it. Leaving it open for a human is the failure mode `OQ-0008` / FR-08 recorded | PR merge record + status entry |
| Repository administration or deployment | Owner only, outside agent authority entirely | N/A — not an agent action |
| Local hook/config policy change | Engineering Lead proposes, Scribe records, Owner informed | ADR |

## Non-escalation

Genuinely open questions that don't block the current work order's core
scope are recorded in `docs/requirements/open-questions.md` and continue
without blocking — escalation is for conflicts and protected-surface risk,
not for every unresolved detail.
