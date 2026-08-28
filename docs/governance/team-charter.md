# Finora Team Charter

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:**
Project Scribe

## Purpose

Finora combines *finance* and *ahora* — it helps a person organize earnings,
savings/goals, expense priorities, subscriptions, and recurring obligations,
anticipate what's coming, and keep trustworthy records. This charter defines
who does what while building it, so that authority, review, and evidence
stay clear as the team scales from one owner to several collaborating
agents.

## Roles

See `docs/governance/raci.md` for the responsibility matrix and
`CLAUDE.md` section 1 for the authority table. In summary:

- **Owner (`Shalom2935`)** — final product authority; the only party who
  merges into `main`, via a production release PR. **Reviews and merges release
  PRs only** — an internal PR to `develop` must never require Owner review or
  Owner merge.
- **Product Owner (ChatGPT Work)** — converts owner intent into work
  orders. Not a gate on internal integration.
- **Claude Engineering Lead** — plans and coordinates execution of a work
  order. Also acts as the **ACET Delivery Controller** (below).
- **ACET Delivery Controller** — the Engineering Lead acting in that capacity,
  **both Accountable and Responsible** for merging a reviewed work order's PR
  into `develop`, with the three independent reviewers **Consulted** and the
  Human Owner **Informed only**. It never touches `main`, and it decides nothing
  about scope, requirements, risk, or architecture. Decided by the **Human
  Owner** on 2026-08-28 and **corrected by the Owner the same day**
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md),
  superseding amendment); **active now**, gated only on all required checks and
  independent reviews passing.
- **Project Scribe** — owns status, decisions, and traceability in Git.
- **Implementers** (backend, frontend, sync/reliability, platform, and
  others as work orders require) — make authorized changes on a work
  branch.
- **Independent QA / Security / Failure Review** — review from a separate
  context; they report, they don't rewrite.
- **ACET machine account (`acet534bot-stack`)** — authenticates agent
  Git/GitHub actions with write, not admin, authority.

## Operating principles

1. **Work orders, not vibes.** Every change traces to an approved GitHub
   work order (`docs/work-orders/`).
2. **Git is the memory.** Chat context is not the record; the Scribe writes
   decisions and status to the repository.
3. **Review is independent, and it reviews the pull request.** QA, security and
   failure review happen from a context separate from the implementer, against
   the PR. Findings go to the responsible implementation agents; they fix, push
   to the same branch, and **the reviews rerun**. Integration is continuous:
   implementers commit frequently and push work branches continuously, and the
   draft PR is opened early and kept updated — **reviews gate the merge into
   `develop`, not the commit, the push, or the draft PR**
   ([ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md),
   2026-08-28 amendment).
4. **Escalate ambiguity, don't guess.** Conflicting sources of truth or
   unclear scope stop the work and produce a decision request
   (`docs/governance/escalation-policy.md`).
5. **Production is a human decision; internal integration is not.** Only the
   Human Owner merges a production release PR from `develop` into `main`, and
   **agents may never merge `main`** — absolute, and not waivable by any work
   order. Integration into `develop` is a different question with a different
   answer — see
   [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), as
   amended: the **ACET Delivery Controller** merges it once all required checks
   and independent reviews PASS, and **an internal PR must never require Human
   Owner review or Human Owner merge**.
6. **Least privilege.** Agents get only the tools their role needs.
7. **The server-side rules are the boundary; the hook is not.** GitHub branch
   protection on `main` and `develop` is enforced server-side and is what
   actually stops a protected branch from being updated. The local hook is
   client-side, in-repo, and bypassable — it catches mistakes and explains
   them, and it guarantees nothing. Never cite it as a security boundary
   ([ADR-0002](../decisions/ADR-0002-local-enforcement-policy.md) §0).
8. **No security property depends on hiding an implementation.** The guard
   and its regression suite are public on purpose
   ([ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md)
   §5).

## How this charter changes

Changes to this charter, `docs/governance/operating-model.md`, or
`CLAUDE.md` are themselves material decisions: they need an ADR
(`docs/decisions/`) and Owner awareness before they take effect.

## See also

- `docs/governance/operating-model.md` — process detail behind these
  principles.
- `docs/governance/raci.md` — who is Responsible/Accountable/Consulted/
  Informed per activity.
- `docs/governance/definition-of-ready.md` /
  `docs/governance/definition-of-done.md`
- `docs/governance/escalation-policy.md`
