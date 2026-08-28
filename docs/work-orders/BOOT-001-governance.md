# BOOT-001: Finora governance and Claude Code operating system

> **Mirrored from [issue #1](https://github.com/Shalom2935/finora/issues/1) —
> last synced: 2026-08-28.**
> The issue is authoritative. **On any discrepancy between this file and issue
> #1, the issue wins** — do not act on this file's wording, and do not open a
> decision request about a conflict between the two: re-read the issue, then
> ask the Project Scribe to re-sync (`docs/governance/raci.md`, row
> "Re-sync a `docs/work-orders/` mirror when its GitHub issue changes"). This
> line and that RACI row remediate **FR-16** in
> [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md).

- **Status (per issue #1):** Approved for implementation
- **Local execution state:** In review / remediation — **two review cycles have
  run; all three independent reviews returned FAIL in cycle 2, and a cycle-3
  re-review is required. Not merge-ready.** See
  [`docs/status/BOOT-001-status.md`](../status/BOOT-001-status.md) and
  [`docs/quality/README.md`](../quality/README.md). This line describes where
  the work stands locally; it is not part of the mirrored issue text.
- **Class:** Bootstrap / governance
- **Base branch:** `develop`
- **Work branch:** `wo/BOOT-001-governance`
- **Executor identity:** ACET Finora Agents (`acet534bot-stack`)
- **Production authority:** `Shalom2935`

This file mirrors [issue #1](https://github.com/Shalom2935/finora/issues/1), the authoritative source
for BOOT-001. Read the issue itself for the full, exact text; this file
exists so the work order is discoverable from `docs/work-orders/README.md`
without leaving the repository.

The issue defines **no phases** and no partial-completion milestones. Any
decomposition of BOOT-001 into "phases" is unauthorized and must not be used to
argue partial completion.

## Objective

Create Finora's durable operating system for product decisions, Claude Code
execution, independent QA, documentation, and evidence — governance and
orchestration only. No product code, stack selection, dependency
installation, infrastructure, or deployment.

## Scope

### Deliverables (see issue #1 section 5 for full detail)

- Root `CLAUDE.md`.
- Project-scoped Claude Code configuration (`.claude/settings.json`,
  `.claude/hooks/`).
- 13 project subagent role definitions (`.claude/agents/`).
- Governance and records (`docs/governance/`, `docs/decisions/`,
  `docs/status/`, `docs/work-orders/`).
- Product and requirements baseline, marked Draft
  (`docs/product/`, `docs/requirements/`).
- Architecture boundary record (`docs/architecture/`).
- GitHub collaboration templates (`.github/`).
- Secrets and evidence policy (`docs/security/`, `docs/quality/`).
- Repository `README.md` as navigation.

### Non-goals / prohibitions (see issue #1 section 7 for full detail)

- No client/API product code, framework/database/package-manager selection,
  dependency installation, or lockfile.
- No Docker, cloud, deployment, environment provisioning, or production
  action.
- No CI workflow in this work order.
- No GitHub repository visibility, collaborator, ruleset, branch, or
  permission changes.
- No credentials or personal machine paths in Git.
- No direct push to `main`/`develop`; no merge, force-push, history
  rewrite, or destructive cleanup; no release/hotfix branch.
- No unrecorded product or architecture decision.

## Requirements / decisions this depends on

- None pre-existing — BOOT-001 establishes the baseline itself.

## Acceptance criteria

See issue #1 section 8 for the authoritative checklist.

## Completion report

Reported in the draft PR per issue #1 section 9 and
`CLAUDE.md` section 8.
