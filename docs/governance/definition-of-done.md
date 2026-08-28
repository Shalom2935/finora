# Definition of Done

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:**
Project Scribe

A work order is **done when its pull request has been merged into `develop`** by
the ACET Delivery Controller — not when a PR is opened, and not when a PR sits
waiting for a human. Every item below must be true **before** that merge, and
the merge itself is the last item.

- [ ] Every deliverable the work order lists actually exists in the work
      branch, and nothing outside the work order's scope was changed.
- [ ] Static/dynamic validation appropriate to the change has been run and
      the results are recorded (commands + output), not just claimed.
- [ ] Independent QA has reviewed the change against the work order's
      acceptance criteria and filed a report
      (`docs/quality/QA-REPORT-TEMPLATE.md`) with a pass verdict or all
      findings addressed and re-verified.
- [ ] Independent security review has run (for changes touching hooks,
      settings, secrets handling, or GitHub-facing automation at minimum)
      and filed a report (`docs/quality/SECURITY-REVIEW-TEMPLATE.md`) with a
      pass verdict or all findings addressed and re-verified.
- [ ] Independent failure review has run and filed a report
      (`docs/quality/FAILURE-REVIEW-TEMPLATE.md`) naming residual risks,
      each either resolved or accepted — and an acceptance names **who**
      accepts it and why, recorded by the Scribe. Silence is not acceptance.
- [ ] Where a review has run more than once, the **latest** cycle's verdict
      is the one reported, and every finding it left open is either fixed and
      re-verified by the role that filed it, or listed as an open item.
- [ ] Every material decision made along the way is recorded as an ADR by
      the Project Scribe, and status is updated under `docs/status/`.
- [ ] No secret, token, credential, or machine-specific absolute path is
      present in the diff.
- [ ] Internal Markdown links in changed docs resolve, and (where
      applicable) `git diff --check` passes.
- [ ] The PR to `develop` references the work-order issue (`Closes #N`), lists
      the exact changed-file list, and includes reproducible evidence per
      `CLAUDE.md` section 8. The body was **kept updated across review cycles**,
      not written once.
- [ ] Nothing was pushed directly to `main` or `develop`, nothing was merged
      into `main`, and nothing was deployed by an agent.
- [ ] **All required checks and all applicable independent reviews PASS.** This
      is the one gate on the merge.
- [ ] **The ACET Delivery Controller has merged the PR into `develop`** using
      the repository-approved merge method, having first updated the PR body
      with the final evidence and marked the PR ready — and has **verified that
      `develop` advanced to the expected result and that `main` remains
      unchanged**, then reported the completed internal integration.

**The Definition of Done ends at a merged `develop`.** A reviewed, passing
internal PR left open for a human to merge is **not** done; internal PRs never
require Human Owner review or Human Owner merge
([ADR-0004](../decisions/ADR-0004-merge-authority-delivery-controller.md), as
amended 2026-08-28). Reaching `main` is a separate, later act — a production
release PR merged by the Human Owner, and **by no agent, ever**.

A work order that cannot satisfy one of these items is not done — it either
goes back to an implementer, or the gap is recorded as an explicit,
Owner-visible open item.
