# Finora Quality Attributes

**Status:** Draft — not approved for implementation
**Owner of this document:** Requirements Engineer (content), Product Owner (approval)

Per BOOT-001 (issue #1, section 5.E), these are the five primary quality
challenges Finora must address. Each gets a stable ID for traceability
(see `docs/requirements/traceability.md`). None of these are implemented
yet — they frame what future requirements and architecture decisions must
satisfy.

## QA-0001 — Financial correctness and data integrity

Financial figures (balances, totals, projections) must be correct and
internally consistent, and the system must never silently lose or corrupt
a user's financial record.

- **Certainty:** confirmed as a priority by the Owner (issue #1, section 5.E,
  item 1); specific correctness rules are not yet defined (open question).

## QA-0002 — Reliable forecasting and alerts without false confidence

Forecasts and obligation alerts must be useful without overstating their
own certainty — a wrong "you're fine" or a wrong "you're in trouble" both
undermine trust.

- **Certainty:** confirmed as a priority (issue #1, section 5.E, item 2);
  the forecasting method itself is an open architecture/product question.

## QA-0003 — Trustworthy, low-friction UX with user control

The experience must be easy to use without feeling like it's making
decisions the user didn't authorize, or hiding what it's doing with their
data.

- **Certainty:** confirmed as a priority (issue #1, section 5.E, item 3);
  concrete UX flows are hypotheses pending `ux-designer` work and Owner
  review.

## QA-0004 — Synchronization/offline consistency and conflict handling

If Finora is used across sessions/devices, data must stay consistent, and
conflicts must be handled predictably rather than silently dropped or
duplicated.

- **Certainty:** confirmed as a priority (issue #1, section 5.E, item 4);
  whether multi-device use is in scope at all is an open question
  (`docs/requirements/open-questions.md`), and the sync mechanism itself is
  an explicitly deferred architecture decision.

## QA-0005 — Privacy, security, recovery, and auditability

Financial data is sensitive: it needs appropriate privacy handling, secure
storage/transmission once those are decided, a way to recover from loss,
and an audit trail a user can trust.

- **Certainty:** confirmed as a priority (issue #1, section 5.E, item 5);
  the specific privacy/security model is deferred to an architecture
  decision, informed by `docs/security/secrets-policy.md` for the
  repository side and a future product-facing privacy ADR for the
  application side.

## Using these IDs

Requirements, ADRs, and quality/failure-review reports should reference
`QA-000X` when they address (or knowingly leave a gap in) one of these
attributes, so `docs/requirements/traceability.md` stays meaningful.

**`QA-XXXX` is a quality-attribute ID, never a review-finding ID.** Review
findings use the separate `QAF-XXXX` / `SEC-XXXX` / `FR-XXXX` prefixes
registered in
[`docs/requirements/traceability.md`](../requirements/traceability.md). Reusing
`QA-` for a finding makes a citation like "QA-2" ambiguous between the second
quality attribute and a QA report's second finding — see FR-20 in
[`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md).
