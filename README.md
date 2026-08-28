# Finora

Finora (*finance* + *ahora*) is planned to help a person organize earnings,
savings/goals, prioritized expenses, subscriptions, and recurring
obligations, and keep trustworthy, low-surprise financial records.

**The application does not exist yet.** This repository currently contains
governance, documentation, and Claude Code operating-system artifacts
proposed by work order BOOT-001 — no client, no API, no chosen stack.

**Nothing here is Owner-approved yet.** BOOT-001 is in review/remediation: the
governance, secrets, and evidence documents are `Draft — pending BOOT-001
integration`. **Three review cycles have run and all three independent reviews
returned FAIL in cycle 3**, each on a different narrow High finding. BOOT-001 is
**not merge-ready**, and a **fourth cycle is in progress**. The work branch is
pushed at commit `3193032a252e87b97d9dd531085521265bfb57af` with **draft PR
[#2](https://github.com/Shalom2935/finora/pull/2)** open to `develop`;
`develop` and `main` are both unchanged. See
[`docs/status/BOOT-001-status.md`](docs/status/BOOT-001-status.md)
for the current state and [`docs/quality/`](docs/quality/README.md) for the three
independent review reports.

**How work reaches `develop` (Human Owner, 2026-08-28).** Implementers commit
frequently and push work branches continuously; a draft PR to `develop` is
opened after the first meaningful push and kept updated; QA, Security and
Failure review **the PR**; findings go to the responsible implementation agents,
who fix and push again, and the **reviews rerun**. **Reviews gate the merge —
not the commit, the push, or the draft PR.** When all required checks and
independent reviews PASS, the **ACET Delivery Controller** merges into
`develop`. **An internal PR never requires Human Owner review or Human Owner
merge.** `main` is merged **only** by the Human Owner, through a production
release PR — **no agent may ever merge `main`**.

**First Owner decisions, 2026-08-28.** Three blocking questions were answered.
The answers reached the repository through the **Product Owner** and were
**confirmed the same day by the Human Owner (`Shalom2935`)** as the Owner's own
decisions — which is what makes the records below `Accepted` under `CLAUDE.md`
§2 (Owner decisions rank first) rather than self-certified:

- **`OQ-0008` — merge authority: CLOSED, then RE-DECIDED the same day.**
  `develop`: **Accountable and Responsible = the ACET Delivery Controller** (the
  ACET Engineering Lead acting in that capacity), Consulted = the three
  independent reviewers, **Informed = the Human Owner — informed only, and
  explicitly not a gate**. `main`: Responsible **and** Accountable = Human
  Owner. **Agents may never merge `main`**, and **a PR targeting `develop` must
  never require Human Owner review or Human Owner merge**.
  ([ADR-0004](docs/decisions/ADR-0004-merge-authority-delivery-controller.md) —
  the Delivery Controller is **active now**; the earlier deferral to a
  "BOOT-002" is superseded and no such work order exists.)
- **`OQ-0011` — publication: CLOSED; part of the answer superseded the same
  day.** Finora **remains public**; ~~no push before a final independent PASS~~
  (**ADR-0005 §2 superseded** — see the continuous-integration lifecycle above);
  host/account-specific operational detail that provides no public value is
  removed; **generic security controls and regression tests stay public**; and
  **security must never depend on hiding the hook implementation**. **Those
  three clauses (§3, §4, §5) are fully in force**, and §3 now binds at **every**
  push.
  ([ADR-0005](docs/decisions/ADR-0005-public-repository-disclosure-policy.md))
- **`OQ-0007` — credential boundary: decided, acted on, and awaiting reviewer
  confirmation.** ACET must be the only GitHub CLI identity reachable from this
  environment. The Owner has **performed** that change, and the record is
  `Accepted` **for the boundary decision only** — the **residual risk class is
  reduced, not eliminated**, and the supporting evidence is the Owner's
  **attestation plus read-only corroboration, not independent filesystem
  proof**. The three independent reviewers must confirm it in cycle 4, so the
  question is **resolved pending their confirmation**, not closed.
  ([ADR-0003](docs/decisions/ADR-0003-github-identity-escalation-risk.md))

**Still open, and not answered by the above:** `OQ-0009` (the security review
maps to no acceptance criterion), `OQ-0010` (two declared GitHub labels do not
exist), `OQ-0012` (the ACET token carries a `workflow` scope broader than this
work order needs — non-blocking, routed to a future work order), and the product
questions `OQ-0001`…`OQ-0006`. All are stated in
[`docs/requirements/open-questions.md`](docs/requirements/open-questions.md).

**What actually protects `main` and `develop`.** Both branches are
`protected: true` on GitHub, enforced **server-side** — that is the real
boundary. The hooks under `.claude/` are **local, client-side
defense-in-depth**: they run in the same trust domain as the agent, are
bypassable, and guarantee nothing. Never cite them as a security boundary. See
[ADR-0002 §0](docs/decisions/ADR-0002-local-enforcement-policy.md).

## Start here

- [`CLAUDE.md`](CLAUDE.md) — authority, source-of-truth order, branch/PR
  lifecycle, and evidence rules for anyone (human or agent) working in this
  repository.

## Governance

- [`docs/governance/team-charter.md`](docs/governance/team-charter.md) —
  roles and operating principles.
- [`docs/governance/operating-model.md`](docs/governance/operating-model.md)
  — work-order lifecycle, branch/PR rules, review protocol.
- [`docs/governance/raci.md`](docs/governance/raci.md) — responsibility
  matrix.
- [`docs/governance/definition-of-ready.md`](docs/governance/definition-of-ready.md)
  and
  [`docs/governance/definition-of-done.md`](docs/governance/definition-of-done.md)
- [`docs/governance/escalation-policy.md`](docs/governance/escalation-policy.md)

## Decisions, work orders, and status

- [`docs/decisions/`](docs/decisions/README.md) — architecture/governance
  decision records (ADRs).
- [`docs/work-orders/`](docs/work-orders/README.md) — approved units of
  work.
- [`docs/status/`](docs/status/README.md) — per-work-order status.

## Product and requirements (Draft — not approved for implementation)

- [`docs/product/product-brief.md`](docs/product/product-brief.md)
- [`docs/product/quality-attributes.md`](docs/product/quality-attributes.md)
- [`docs/requirements/`](docs/requirements/README.md) — requirements, open
  questions, traceability.

## Architecture

- [`docs/architecture/README.md`](docs/architecture/README.md) — what's
  decided (currently: the monorepo boundary only) and what's explicitly
  still open.

## Quality and security

- [`docs/quality/`](docs/quality/README.md) — review policy, report templates,
  and the independent QA / security / failure-review reports filed per work
  order.
- [`docs/quality/evidence-policy.md`](docs/quality/evidence-policy.md)
- [`docs/security/secrets-policy.md`](docs/security/secrets-policy.md)

## Claude Code configuration

- [`.claude/settings.json`](.claude/settings.json) and
  [`.claude/hooks/`](.claude/hooks/README.md) — project-scoped hooks.
  **Local, client-side defense-in-depth only — not a security boundary.** The
  guard source and its regression suite are public on purpose: no security
  property of this repository may depend on hiding them
  ([ADR-0005](docs/decisions/ADR-0005-public-repository-disclosure-policy.md)
  §5). The policy they implement is
  [ADR-0002](docs/decisions/ADR-0002-local-enforcement-policy.md); §5 of that
  record — not the hook README — is where verified divergences between the
  policy and the shipped code live, and **no document may mark a guard behaviour
  closed on anything other than a reviewer's own re-verification.**
- [`.claude/agents/`](.claude/agents/README.md) — role definitions for
  project subagents (Engineering Lead, Scribe, Requirements Engineer,
  Financial Domain Analyst, Solution Architect, UX Designer, Backend/
  Frontend/Sync-Reliability/Platform Engineer, QA Engineer, Security
  Reviewer, Failure Reviewer).

## Contributing

- [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)
- Issue templates:
  [work order](.github/ISSUE_TEMPLATE/work-order.md),
  [decision request](.github/ISSUE_TEMPLATE/decision-request.md),
  [bug report](.github/ISSUE_TEMPLATE/bug-report.md)
