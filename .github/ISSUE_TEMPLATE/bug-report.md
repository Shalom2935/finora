---
name: Bug report
about: Report something that doesn't behave as its requirement/spec says it should.
title: "[BUG] Short description"
labels: bug
assignees: ""
---

## Summary

What's wrong, in one or two sentences.

## Scope

Which requirement/quality-attribute ID this violates, if known
(`REQ-XXXX` / `QA-XXXX`), or "no linked requirement" if this is a
governance/tooling bug instead of a product bug.

## Steps to reproduce

1. <step>
2. <step>

## Expected vs. actual

- Expected:
- Actual:

## Evidence

<!-- Reproducible command output, logs, or screenshots. No secrets, credentials, or private environment dumps — see docs/security/secrets-policy.md. -->

## Risks

Impact if this isn't fixed (data integrity, security, correctness, UX
trust — see `docs/product/quality-attributes.md`).

## Security impact

Does this bug have a security or privacy dimension? If yes, treat it per
`docs/security/secrets-policy.md` and flag `security-reviewer` explicitly
rather than only `qa-engineer`.

## Documentation delta

Does fixing this require a doc/requirement update as well as a code fix?

## Unresolved decisions

Anything about the right fix that needs Owner/Product Owner input before
proceeding.
