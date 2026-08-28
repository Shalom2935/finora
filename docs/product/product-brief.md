# Finora Product Brief

**Status:** Draft — not approved for implementation
**Owner of this document:** Requirements Engineer (content), Product Owner (approval)

Finora does not exist as an application yet. This brief describes the
confirmed product seed only — it is not a spec.

## Confirmed owner facts

These are stated directly by the Owner in BOOT-001 (issue #1, section 2):

- The name combines *finance* and *ahora*.
- Finora is intended to help a person:
  - organize earnings and income;
  - organize savings and goals;
  - plan expenses with priorities;
  - track subscriptions;
  - track recurring expenses;
  - anticipate obligations and avoid reckless decisions or unpleasant
    surprises;
  - retain clear, trustworthy records and visibility.
- LLM-assisted functionality is explicitly **out of scope for the MVP** and
  out of scope for BOOT-001.
- The repository is a single monorepo with intended boundaries
  `apps/client`, `apps/api`, `packages/contracts`, `packages/domain` (see
  [ADR-0001](../decisions/ADR-0001-monorepo-boundary.md)) — this is a
  structural boundary, not a technology or scope decision.

## Hypotheses awaiting validation

Not yet confirmed by the Owner; useful working assumptions only:

- Finora targets an individual managing personal finances (not a household,
  business, or multi-tenant use case) — plausible given "a person" in the
  confirmed facts, but not explicitly stated either way.
- A single-currency, single-user experience is the initial target.

## Open questions

See `docs/requirements/open-questions.md` for the full, owned list. Notably
unresolved: target platform(s), multi-user/household support, currency
handling, and the boundary between "recurring expense" and "subscription"
tracking.

## Deferred decisions

- Any technology, framework, database, hosting, or deployment choice — see
  `docs/architecture/README.md` for the explicit list of what remains open.
- Detailed UX flows and visual design.
- Any LLM-assisted feature — explicitly out of scope until a future work
  order revisits it.

## See also

- `docs/requirements/product-requirements.md` — structured requirements
  derived from this brief.
- `docs/product/quality-attributes.md` — the five primary quality
  challenges this product must address.
