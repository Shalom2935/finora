# Finora Team Charter

**Status:** Draft — pending BOOT-001 merge (proposed as part of BOOT-001; in
force once the Owner merges BOOT-001) · **Owner of this document:** Project
Scribe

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

- **Owner (`Shalom2935`)** — final product authority; the only human who
  merges into `main`.
- **Product Owner (ChatGPT Work)** — converts owner intent into work
  orders.
- **Claude Engineering Lead** — plans and coordinates execution of a work
  order. Also wears the **Delivery Controller** hat (below).
- **Delivery Controller** — a named hat worn by the Engineering Lead, and
  **Responsible** for merging a reviewed work order's PR into `develop`
  under the **Product Owner's** accountability. It never touches `main`, and
  it decides nothing about scope, requirements, risk, or architecture.
  Decided by the **Human Owner** on 2026-08-28 — relayed by the Product Owner,
  Owner-confirmed the same day
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md));
  **installed by BOOT-002 and denied until then**.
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
3. **Review is independent.** QA, security, and failure review happen from
   a context separate from the implementer, after implementation is done.
4. **Escalate ambiguity, don't guess.** Conflicting sources of truth or
   unclear scope stop the work and produce a decision request
   (`docs/governance/escalation-policy.md`).
5. **Production is a human decision.** Only the Human Owner merges a release
   PR from `develop` into `main`, and **agents may never merge `main`**.
   Routine integration into `develop` is a different question with a
   different answer — see
   [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md);
   the Human Owner is deliberately **not** required for it.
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
