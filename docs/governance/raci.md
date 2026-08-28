# Finora RACI

**Status:** Draft — pending BOOT-001 merge (proposed as part of BOOT-001; in
force once the Owner merges BOOT-001) · **Owner of this document:** Project
Scribe

> **Resolved 2026-08-28.** The "Merge PR into `develop`" row previously carried
> no `A` and no `R`, violating this document's own legend
> ([OQ-0008](../requirements/open-questions.md), FR-08). It was answered on
> 2026-08-28 — relayed by the **Product Owner** and **confirmed the same day by
> the Human Owner (`Shalom2935`)** as the Owner's own decision. The decision is
> recorded in
> [ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md) and
> the row below is filled in from that record, not by assumption.
>
> **The capability does not yet exist.** The Delivery Controller is *installed
> by* **BOOT-002**. Until BOOT-002 lands, `CLAUDE.md` section 9 and the local
> guard continue to **deny PR merge to every agent**, including the Engineering
> Lead wearing this hat. This row states who is accountable and responsible; it
> does not state that the Responsible party can act today.

R = Responsible (does the work) · A = Accountable (final answer for it,
exactly one per row) · C = Consulted (asked before/while) · I = Informed
(told after).

| Activity | Owner | Product Owner | Engineering Lead | Scribe | Implementer | QA / Security / Failure Review | ACET account |
|---|---|---|---|---|---|---|---|
| Set product intent / priorities | A/R | C | I | I | I | I | — |
| Write a work order | I | A/R | C | I | I | I | — |
| Approve a work order for implementation | A | R | I | I | I | I | — |
| Plan/coordinate execution of a work order | I | I | A/R | C | C | I | — |
| Implement authorized changes | I | I | A | I | R | I | R (auth) |
| Record decisions, status, traceability | I | I | C | A/R | C | C | — |
| Independent QA / security / failure review | I | I | A | I | C | R | — |
| Open draft PR to `develop` | I | I | A/R | I | C | C | R (auth) |
| **Merge PR into `develop`** — Engineering Lead acting as **Delivery Controller**; capability installed by **BOOT-002**, denied until then | I | **A** | **R** | I | I | C | R (auth), from BOOT-002 |
| Commit review reports (QA / security / failure) into the work branch | I | I | A | R | C | C (verify the committed text matches what they filed) | R (auth) |
| Re-sync a `docs/work-orders/` mirror when its GitHub issue changes | I | C | C | A/R | I | I | — |
| **Merge release PR `develop` → `main`** — **Human Owner only; agents may never merge `main`** | **A/R** | I | I | I | I | I | — |
| Repository administration (visibility, collaborators, rulesets, default branch, security settings) | A/R | — | — | — | — | — | — |
| Deployment / production action | A/R | — | — | — | — | — | — |
| Decision request when sources conflict | C | C | R | A/R | C | C | — |

Notes:

- "Implementer" covers `backend-engineer`, `frontend-engineer`,
  `sync-reliability-engineer`, `platform-engineer`, and any future
  implementation role a work order names.
- The ACET machine account (`acet534bot-stack`) is never Accountable: it
  authenticates actions that a human or an Engineering-Lead-coordinated
  process is already accountable for, and it has write, not admin,
  authority.
- Repository administration and deployment/production rows have no
  non-Owner participation by design — see `CLAUDE.md` section 9.
- **"Merge PR into `develop`" — the Delivery Controller row (resolved
  2026-08-28).** Every row now has exactly one `A`. This one previously had
  none, which was the governance dead end `OQ-0008` / FR-08 recorded: an agent
  may not merge into `develop`, issue #1 section 5.G declines `CODEOWNERS` so
  the Owner is not pulled into every internal PR, and no delegate role existed —
  so every work order terminated in a PR nobody was both authorized and assigned
  to merge.

  The **Human Owner** resolved it on 2026-08-28 — relayed by the Product Owner,
  Owner-confirmed the same day
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)):
  **Accountable = Product Owner; Responsible = ACET Engineering Lead acting as
  Delivery Controller; Consulted = the three independent reviewers; Informed =
  Human Owner.** The stated intent is that **the Human Owner must not be
  required for routine `develop` integration**.

  **Delivery Controller** is a named hat worn by the Engineering Lead, not a new
  agent or account. It is a *delivery* authority only: it decides that an
  authorized, reviewed work order may be integrated into `develop`. It decides
  nothing about scope, requirements, risk acceptance, or architecture, and it
  **never touches `main`**.

  **It is installed by BOOT-002 and is denied until then.** `CLAUDE.md` section
  9 and the local guard still deny `gh pr merge` and merge-equivalent API calls
  to every agent. A documented accountability is not a granted capability, and
  BOOT-001 does not grant it.
- **`main` is different, and the difference is absolute.** The Human Owner is
  both Responsible and Accountable for merging into `main`, via a release PR
  from `develop`. **Agents may never merge `main`** — no delegation, no
  Delivery Controller involvement, no exception.
- **Committing review reports** (row added for FR-14): reviewers are barred
  from committing their own reports, so someone else commits them — and for
  a self-referential work order that someone may be the party under review.
  The Scribe is Responsible for the commit and the Engineering Lead is
  Accountable; the reviewers are Consulted in the specific sense that the PR
  body must quote each report's **current-cycle** verdict line and finding
  count — and say how many cycles have run — so any divergence between what
  was filed and what was committed, or between a superseded verdict and the
  live one, is visible to a human reader
  (`docs/quality/evidence-policy.md`).
- **Re-syncing work-order mirrors** (row added for FR-16): the GitHub issue
  is authoritative; the file under `docs/work-orders/` is a convenience
  mirror. When the issue changes, the Scribe re-syncs the mirror and updates
  its `last synced` date.
