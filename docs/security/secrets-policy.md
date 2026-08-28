# Secrets Policy

**Status:** Draft — pending BOOT-001 integration (proposed as part of BOOT-001;
in force once BOOT-001 is merged into `develop`) · **Owner of this document:** Security
Reviewer (content), Project Scribe (recording changes)

## What counts as a secret

Tokens, API keys, credentials, passwords, private keys/certificates
(`.pem`, `.p12`, `.pfx`, `id_rsa`/`id_ed25519`), `.env` files and their
values, `.npmrc`/`.netrc` auth entries, cloud credential files
(`~/.aws/credentials`, service-account JSON), and any private environment
dump (e.g. `env` output, a `.git/config` with an embedded credential
helper token).

## Rules

1. **Never commit a secret.** Not even temporarily, not even in a file
   meant to be deleted before the final commit — `git diff --check` and
   review catch content, not intent.
2. **Never paste a secret value into an issue, PR, commit message, ADR,
   status entry, or QA/security/failure report.** If a report needs to
   reference that a secret exists somewhere, name its location, not its
   value.
3. **Prefer environment-provided credentials** over any credential
   committed to a file, for any future work order that needs one.
4. **No machine-specific absolute path** (e.g. `/home/<user>/...`) in
   committed configuration — use `$CLAUDE_PROJECT_DIR` or relative paths
   instead (see `.claude/settings.json`).
5. **Local hooks fail closed for GitHub mutations** when the actor identity
   cannot be verified as `acet534bot-stack` (see
   `.claude/hooks/pre_tool_use_guard.py`), but this is defense-in-depth,
   not the control — GitHub-side secret scanning and repository rules are
   authoritative.
6. **Least privilege for agents.** Each subagent in `.claude/agents/` gets
   only the tools its role needs; broad auto-approval rules are avoided in
   `.claude/settings.json`.

## If a secret is accidentally committed

1. Treat the credential as compromised — rotate/revoke it. Do not rely on
   history rewrite alone to "undo" exposure.
2. Do not attempt a history rewrite (`git filter-repo`, force-push) as an
   agent action — that is a destructive, protected-branch-adjacent
   operation reserved for the Owner (`CLAUDE.md` section 9).
3. Open a decision request
   (`.github/ISSUE_TEMPLATE/decision-request.md`) describing what leaked
   and where (not the value itself), and route rotation/cleanup to the
   Owner.
4. Record the incident and its resolution as an ADR once handled, for
   traceability.

## Protected file patterns (enforced locally, best-effort)

The `PreToolUse` hook blocks agent reads of paths matching:
`.env` and `.env.*`, `id_rsa`/`id_ed25519` (and `.pub` variants are
excluded from the block — public keys aren't secret), `*.pem`, `*.p12`,
`*.pfx`, `credentials`/`credentials.json`, `secrets.yml`/`secrets.json`,
`.npmrc`, `.netrc`, `.aws/credentials`, `service*account*.json`,
`.git/config`, and anything under `.ssh/` other than a `.pub` file. See
`.claude/hooks/README.md` for validation and known limitations — this is a
heuristic tripwire, not a sandbox; GitHub secret scanning and human review
remain the real control.

### Excluded: `*.example`, `*.sample`, `*.template`

Placeholder variants — `.env.example`, `.env.local.sample`,
`secrets.yml.template`, and the same pattern for any other protected name —
are **excluded from the read block**, mirroring the existing `.pub`
exclusion. These files contain variable *names*, never values; they are the
conventional way to document required configuration, and blocking them makes
the safe artifact harder to use than the unsafe one, which pushes people
around the hook rather than through it.

This exclusion is policy intent recorded here and in
[`ADR-0002`](../decisions/ADR-0002-local-enforcement-policy.md) (denied class
9). The corresponding hook-pattern change and the `.gitignore` negation that
keeps `.env.example` trackable are implementation, owned by the
`platform-engineer` — until they land, the behaviour and this policy may
disagree, and the code is the fact. Source: **FR-18** in
[`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md).

A placeholder file must still never contain a real value. `*.example` means
`API_KEY=`, not `API_KEY=<the actual key>`; rule 1 above still applies.
