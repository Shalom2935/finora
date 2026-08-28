# Requirements

Finora's requirements baseline. Everything here is **Draft — not approved
for implementation** until the Owner/Product Owner says otherwise (see
`docs/requirements/product-requirements.md`).

## Contents

- [`product-requirements.md`](product-requirements.md) — structured
  requirements with stable IDs (`REQ-XXXX`), each labeled as a confirmed
  fact, hypothesis, open question, or deferred decision.
- [`open-questions.md`](open-questions.md) — the running log of unresolved
  questions, owned by the Project Scribe.
- [`traceability.md`](traceability.md) — links between requirements,
  quality attributes, decisions, work orders, and evidence.

See also `docs/product/product-brief.md` and
`docs/product/quality-attributes.md`, which this requirements set is
derived from.

## Certainty labels

Every requirement and every domain/UX claim feeding into these documents
must be tagged with one of:

- **Confirmed fact** — the Owner stated this directly.
- **Hypothesis** — a plausible working assumption, not yet confirmed.
- **Open question** — genuinely unresolved; tracked in
  `open-questions.md`.
- **Deferred decision** — known to need a decision, explicitly not decided
  yet (e.g. most architecture/technology choices).

Do not present a hypothesis as a confirmed fact, and do not silently
resolve an open question by picking an answer.
