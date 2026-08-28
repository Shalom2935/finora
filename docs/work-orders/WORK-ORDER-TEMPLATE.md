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

Follow `CLAUDE.md` section 3–4 and `docs/governance/operating-model.md`
section 2 unless this work order explicitly overrides a step (and records
why).

## Completion report

The Engineering Lead reports, in the draft PR:

- PR URL and number; head commit SHA.
- Exact changed-file list.
- Validation commands and results.
- QA verdict and findings; failure-review verdict and residual risks.
- Unresolved decisions requiring Owner/Product-Owner input.
- Confirmation that nothing was merged or deployed.
