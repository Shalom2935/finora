# Finora Product Requirements

**Status:** Draft — not approved for implementation
**Owner of this document:** Requirements Engineer (content), Product Owner (approval)

These requirements are derived from the confirmed owner facts in
`docs/product/product-brief.md` (BOOT-001, issue #1, section 2). They
describe *what the product should eventually do*, not how — no requirement
here authorizes implementation, a technology choice, or a specific UX flow.
Each requirement is tagged with its certainty (see
`docs/requirements/README.md`).

| ID | Requirement | Certainty |
|---|---|---|
| REQ-0001 | A person can record and organize their earnings/income. | Confirmed fact |
| REQ-0002 | A person can organize savings and track progress toward goals. | Confirmed fact |
| REQ-0003 | A person can plan expenses with explicit priorities (not just a flat list). | Confirmed fact |
| REQ-0004 | A person can track subscriptions distinctly from other recurring expenses. | Confirmed fact |
| REQ-0005 | A person can track recurring expenses in general. | Confirmed fact |
| REQ-0006 | The system anticipates upcoming obligations and surfaces them before they become a surprise. | Confirmed fact |
| REQ-0007 | The system helps a person avoid reckless financial decisions (e.g. by surfacing relevant context before/around a decision). | Confirmed fact, mechanism unspecified |
| REQ-0008 | Financial records are clear, trustworthy, and visible to the user at any time. | Confirmed fact |
| REQ-0009 | No LLM-assisted feature is part of the MVP. | Confirmed fact (explicit exclusion) |
| REQ-0010 | The product targets a single individual managing their own finances. | Hypothesis |
| REQ-0011 | The product supports a single currency initially. | Hypothesis |
| REQ-0012 | The product is usable across multiple sessions/devices with consistent data. | Open question — see OQ-0003 |

## Explicitly not authorized by this document

- Any specific UI, framework, or technology.
- Any specific financial calculation, tax rule, or regulatory behavior not
  stated by the Owner.
- Any LLM-assisted behavior.

## Traceability

See `docs/requirements/traceability.md` for how these requirement IDs map
to quality attributes (`QA-000X`), decisions (`ADR-000X`), and work orders.
