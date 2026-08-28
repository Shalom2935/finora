# Finora RACI

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:**
Project Scribe

> **Resolved 2026-08-28, and re-decided the same day.** The "Merge PR into
> `develop`" row previously carried no `A` and no `R`, violating this document's
> own legend ([OQ-0008](../requirements/open-questions.md), FR-08). It was
> answered on 2026-08-28 — relayed by the **Product Owner** and **confirmed the
> same day by the Human Owner (`Shalom2935`)**
> ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)).
> Later the same day the **Human Owner corrected the answer directly**, and the
> row below reflects the correction, not the original split.
>
> **The Delivery Controller is active now.** It is **both Accountable and
> Responsible** for merging an internal PR into `develop`; the three independent
> reviewers are **Consulted**; the **Human Owner is Informed only and is
> explicitly not a gate**. **A PR targeting `develop` must never require Human
> Owner review or Human Owner merge.** There is no installing work order to wait
> for.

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
| Open draft PR to `develop` after the first meaningful push, and keep it updated | I | I | A/R | I | C | C | R (auth) |
| Commit and push to a `wo/*` branch continuously (no review gate) | I | I | A | I | **R** | I | R (auth) |
| **Merge PR into `develop`** — the **ACET Delivery Controller** (Engineering Lead acting in that capacity), **active now**, gated only on all required checks and independent reviews passing. **Human Owner: Informed only — explicitly not a gate; an internal PR must never require Owner review or merge.** | **I** | I | **A/R** | I | I | **C** | R (auth) |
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
  2026-08-28, corrected the same day).** Every row has exactly one `A`. This one
  previously had none, which was the governance dead end `OQ-0008` / FR-08
  recorded: no agent could merge into `develop`, issue #1 section 5.G declines
  `CODEOWNERS` so the Owner is not pulled into every internal PR, and no
  delegate role existed — so every work order terminated in a PR nobody was both
  authorized and assigned to merge.

  The **Human Owner** resolved it on 2026-08-28
  ([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md)) and
  **corrected the resolution later the same day, directly**. The current answer
  is: **Accountable and Responsible = the ACET Delivery Controller; Consulted =
  the three independent reviewers; Informed = the Human Owner and the Product
  Owner.** The stated intent is stronger than "not required": **a PR targeting
  `develop` must never require Human Owner review or Human Owner merge.**

  **ACET Delivery Controller** is the ACET Engineering Lead acting in that
  capacity — not a new agent, not a new account. It is a *delivery* authority
  only: it decides that an authorized, reviewed work order may be integrated
  into `develop`. It decides nothing about scope, requirements, risk acceptance,
  or architecture, and it **never touches `main`**.

  **It is active now.** Once all required checks and independent reviews PASS it
  **must** update the PR body with final evidence, mark the PR ready, merge into
  `develop` with the repository-approved merge method, verify that `develop`
  advanced to the expected result, verify that `main` is unchanged, and report
  the completed internal integration. Leaving a passing internal PR for a human
  is the dead end this row was created to close.

- **Reviews gate the merge, not the commit or the push.** Implementers commit
  frequently and push `wo/*` branches continuously; the draft PR is opened after
  the first meaningful push and kept updated; the three independent reviews run
  **against the PR**; findings route to the responsible implementation agents,
  who fix and push to the same branch, after which the **reviews rerun**
  (`CLAUDE.md` §3, [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md)
  amendment of 2026-08-28).
- **`main` is different, and the difference is absolute.** The Human Owner is
  both Responsible and Accountable for merging into `main`, via a production
  release PR from `develop`. **Agents may never merge `main`** — no delegation,
  no Delivery Controller involvement, no exception, and **not waivable by any
  work order or decision record**. The Delivery Controller's `develop` authority
  must never be read as reaching `main`; the row above and this note are the two
  halves of one rule.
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
