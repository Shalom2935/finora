# Definition of Ready

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:** Project
Scribe

A work order is **ready to start** implementation only when all of the
following are true. If any item is false, stop and resolve it (via
`docs/governance/escalation-policy.md`) before branching.

- [ ] The work order exists as an approved GitHub issue, using
      `.github/ISSUE_TEMPLATE/work-order.md`, and a mirrored file under
      `docs/work-orders/`.
- [ ] The work order states its objective, explicit deliverables, and
      explicit non-goals/prohibitions.
- [ ] The work order names its base branch (`develop`) and work-branch
      naming (`wo/<ID>-<slug>`).
- [ ] Any requirement or architecture decision the work order depends on
      already exists and is approved (not merely implied).
- [ ] The GitHub actor is verified as `acet534bot-stack`
      (`gh api user --jq .login`).
- [ ] `develop` is clean and matches `origin/develop` exactly.
- [ ] No unresolved conflict exists between this work order and an existing
      ADR, requirement, or another in-flight work order touching the same
      area.
- [ ] The work order's scope is implementable without inventing a product,
      stack, CI, deployment, or repository-administration decision that
      isn't already explicitly authorized.

## Not required at Ready (deliberately)

- A fully detailed design — design work can be part of the work order
  itself.
- Every open question resolved — genuinely open questions are recorded in
  `docs/requirements/open-questions.md`, not blockers, unless the work
  order's core scope depends on them.
