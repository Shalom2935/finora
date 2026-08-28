# Definition of Done

**Status:** Draft — pending BOOT-001 merge (proposed as part of BOOT-001; in
force once the Owner merges BOOT-001) · **Owner of this document:** Project
Scribe

A work order is **done** — ready to be reported complete in its draft PR —
only when all of the following are true.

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
- [ ] The draft PR to `develop` references the work-order issue
      (`Closes #N`), lists the exact changed-file list, and includes
      reproducible evidence per `CLAUDE.md` section 8.
- [ ] Nothing was merged, pushed to `main`/`develop`, or deployed by an
      agent.

A work order that cannot satisfy one of these items is not done — it either
goes back to an implementer, or the gap is recorded as an explicit,
Owner-visible open item.
