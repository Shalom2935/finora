# <WORK-ORDER-ID>: <short title>

- **Status:** Draft | Approved for implementation | In progress | Complete
- **Class:** <e.g. Bootstrap/governance, Product feature, Infra>
- **Base branch:** `develop`
- **Work branch:** `wo/<ID>-<slug>`
- **Executor identity:** ACET Finora Agents (`acet534bot-stack`)
- **Production authority:** `Shalom2935`

## Objective

What this work order delivers, in one or two sentences.

## Scope

### Deliverables

- <explicit list>

### Non-goals / prohibitions

- <explicit list — be as specific as the parent work order requires>

## Requirements / decisions this depends on

- <requirement IDs, ADR IDs>

## Acceptance criteria

- [ ] <criterion>
- [ ] <criterion>

## Branch and execution protocol

Follow `CLAUDE.md` sections 3–4 and `docs/governance/operating-model.md`
section 2 unless this work order explicitly overrides a step (and records
why). In short:

1. **Commit frequently and push the work branch continuously.** Reviews gate the
   merge, not the commit, the push, or the draft PR.
2. **Open a draft PR to `develop` after the first meaningful push** (`Closes
   #N`) and keep its body updated as work proceeds.
3. **QA, Security and Failure review the PR.** Findings are assigned to the
   responsible implementation agents.
4. Those agents fix, commit and push to the same branch; **the reviews rerun**,
   and only the role that filed a finding closes it.
5. **The ACET Delivery Controller merges into `develop`** once all required
   checks and independent reviews PASS.
6. **`main` is merged only by the Human Owner**, via a production release PR.
   **No agent may ever merge `main`.**

## Completion report

Maintained by the Engineering Lead **in the PR body, updated across review
cycles** — not written once at the end:

- PR URL and number; current head commit SHA.
- Exact changed-file list.
- Validation commands and results.
- QA verdict; security verdict; failure-review verdict and residual risks —
  each quoted from the committed report, with the number of cycles run.
- Unresolved decisions requiring Owner/Product-Owner input.
- Confirmation that nothing was merged into `main`, nothing was deployed, and
  nothing outside the authorized scope was changed.

**On PASS** the ACET Delivery Controller finalises this report in the PR body,
marks the PR ready, merges into `develop`, verifies that `develop` advanced as
expected and that `main` is unchanged, and reports the completed integration.
