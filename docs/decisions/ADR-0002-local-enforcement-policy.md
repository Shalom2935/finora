# ADR-0002: Local enforcement policy for Claude Code hooks

- **Date:** 2026-08-28 (amended the same day after the cycle-2 reviews, and
  again after the cycle-3 reviews — see [Amendment history](#amendment-history))
- **Status:** Proposed
- **Decision owner:** Claude Engineering Lead (proposer) — Owner (`Shalom2935`)
  confirms by merging BOOT-001. Not confirmed by anyone at the time of writing.
- **Linked work order / issue:** BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
  (sections 5.B, 7, 8)
- **Linked evidence:**
  - [`docs/quality/BOOT-001-qa-report.md`](../quality/BOOT-001-qa-report.md)
    — cycle 1: QA-1, QA-2, QA-3; cycle 2 (§C2): QA-6, QA-11, QA-12; cycle 3
    (§C3): QA-18, QA-19, QA-20
  - [`docs/quality/BOOT-001-security-review.md`](../quality/BOOT-001-security-review.md)
    — cycle 1: SEC-01 … SEC-09; cycle 2 (§9): SEC-10 … SEC-24; cycle 3 (§10):
    SEC-25 … SEC-29
  - [`docs/quality/BOOT-001-failure-review.md`](../quality/BOOT-001-failure-review.md)
    — cycle 1: FR-02 … FR-05, FR-10 … FR-13, and the residual-risk table R1–R8
    in its section 6; cycle 2: §12 (re-verification), §16
    (ADR-versus-reality verification), FR-23 … FR-30, residual risks R9–R10;
    cycle 3: §20 (re-verification), §24 (ADR-versus-reality), FR-31 … FR-35,
    residual risk R11
  - Branch `wo/BOOT-001-governance` (uncommitted; no PR exists yet)

## Context

`.claude/hooks/README.md` states that hook changes are governance changes and
must be recorded as a decision "before or alongside the edit", and
`docs/governance/definition-of-done.md` requires every material decision to be
recorded as an ADR. No baseline ADR for the local enforcement policy exists:
the initial policy (the protected-branch list, the identity gate, the
fail-open/fail-closed directions, the deployment denylist, the secret-path
patterns) was implemented in BOOT-001 without a recorded decision. That gap was
filed as **FR-10** in the failure review, and it blocks the remediation path
itself — an implementer fixing QA-1/QA-2 and SEC-01…SEC-09 would have no ADR to
amend, so either the repository's own rule is skipped or the work stops.

This ADR records the **policy intent** of the local guard so that subsequent
hook changes amend a recorded decision instead of inventing policy silently. It
deliberately does **not** describe line-level implementation: a
`platform-engineer` is implementing the remediation concurrently, and the code
is expected to change. Where this ADR and the code disagree about *intent*,
this ADR is the record of what was decided; where they disagree about
*behaviour*, the code is the fact and the divergence is a finding.

## Decision

Finora runs a project-scoped, version-controlled `PreToolUse` guard (plus an
informational `SessionStart` context hook) as **local defense-in-depth only**;
GitHub branch protection and repository rules remain the authoritative control.
The guard's policy intent is fixed as follows.

### 0. Server-enforced protection versus local defence-in-depth

**Stated first, plainly, because it is the central lesson of three review
cycles and it has been mis-read in every one of them.**

| | Server-enforced protection | This local guard |
|---|---|---|
| What it is | GitHub branch protection / repository rules on `main` and `develop` | A `PreToolUse` hook script in this repository |
| Where it runs | On GitHub's servers, outside this repository's content | On this workstation, in the same trust domain as the agent it guards |
| Status | **`main` and `develop` are `protected: true`** — verified read-only by the `security-reviewer` role in cycle 2 (§9.2) and re-verified in cycle 3 (§10.2) | Client-side, in-repo, and **self-modifiable**: an agent holding `Bash` can rewrite the guard, its settings, and its fixture suite |
| Can an agent turn it off? | No — that requires administrative permission on the repository | Yes, trivially |
| What it is for | **This is the real boundary.** It is what actually stops a protected branch from being updated | Catching mistakes at the point they are made, and giving an actionable reason instead of a silent failure |

**Say it without hedging: the server-side rules are the security boundary; the
hook is not.** The hook is a tripwire. It reduces the likelihood of an accident
and improves feedback. It provides no guarantee against a determined local
actor, and no document in this repository may cite it as though it did.

Two corollaries that follow directly, and that reviewers have had to restate
each cycle:

1. **A hook finding may not be downgraded on the grounds that "GitHub-side
   rules remain the primary control"** — *except* where those rules are
   genuinely independent of the shell the agent runs in. On this machine they
   are not, because an administrative identity is reachable from that shell and
   can remove the protection itself. That is
   [ADR-0003](ADR-0003-github-identity-escalation-risk.md), and it is why this
   corollary needs stating at all.
2. **No security property of this repository may depend on the hook
   implementation being secret**
   ([ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §5). The guard
   source and its regression suite are public on purpose. A denial that only
   works against someone who has not read the code does not work.

### 1. What the local guard denies

| # | Denied class | Intent |
|---|---|---|
| 1 | Push, commit, or deletion that would **update or delete a protected branch** (`main`, `develop`) — whatever spelling names it: a literal branch name, a `HEAD`/`@` refspec, the branch the checkout happens to be on, or a ref-set flag that pushes more than one branch (`--all`, `--tags`, `--follow-tags`, `--mirror`) | Protected branches change only through a reviewed PR; `main` only by the Owner. The rule is about the *ref that ends up updated*, not about how the command spells it. **This row states intent, not verified coverage** — see the divergence recorded in [§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard). |
| 2 | Any force-push or force-equivalent (including force-marked refspecs and whole-remote-rewriting push modes) | "No force-push, history rewrite, or destructive cleanup on shared branches" (`CLAUDE.md` section 3). |
| 3 | Destructive local git cleanup/reset that discards work, and local history/ref rewriting that makes discarded work unrecoverable or moves a protected ref without going through `push` | Evidence must survive; a discarded working tree cannot be reviewed. This restates `CLAUDE.md` section 3's existing prohibition on "force-push, history rewrite, or destructive cleanup", it does not add a new one. **Intent, not verified coverage** — see [§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard). |
| 4 | `gh pr merge` and merge-equivalent API calls **that would merge into `main`** | **`main` is merged only by the Human Owner. No agent may ever merge `main`** — absolute, unwaivable, and not narrowed by anything below (`CLAUDE.md` section 9). **Amended 2026-08-28** (superseded intent, preserved below): a merge of an internal PR **into `develop`**, performed by the **ACET Delivery Controller** once all required checks and independent reviews PASS, is **permitted** ([ADR-0004](ADR-0004-merge-authority-delivery-controller.md), superseding amendment). **This row states intent, not verified coverage** — the guard change is the `platform-engineer`'s and is subject to independent re-review; see [§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard). |
| 5 | Repository-administration API mutations (visibility, collaborators, rulesets, branch protection, default branch, transfer, security settings) | Reserved to the Owner; `docs/governance/raci.md` marks these rows "no non-Owner participation by design". |
| 6 | Owner-only mutations: releases, secrets, variables, workflow runs, deployments | Same reservation; `gh secret set` is additionally a credential mutation. |
| 7 | Credential-disclosure commands (printing an auth token, filling a git credential, and equivalents) | A printed token is a live secret in a transcript (`docs/security/secrets-policy.md`). Denied regardless of verified identity — these are disclosure, not ordinary reads. |
| 8 | Identity/config re-selection: any command whose effect is to change which GitHub or git identity a later command authenticates as, or to change that identity's scopes — whether by **environment variable** (setting, unsetting, or overriding it), by a **tool flag** that points the tool at another configuration, or by the tool's **own account-management subcommands** (adding, switching, removing, or re-scoping a stored credential) | Identity is a governance fact, not a per-command option. See ADR-0003 — this class is the in-repo half of an unaccepted risk, so an *intent* that stops at environment variables would be the wrong intent even where the code stops there. **This row states intent, not verified coverage** — see [§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard). |
| 9 | Reads of likely-secret files (`.env` and variants, private keys, credential stores, and the rest of the pattern set in `docs/security/secrets-policy.md`) | Tripwire against accidental credential disclosure. `*.example` / `*.sample` / `*.template` variants and `.pub` public keys are excluded — they are the conventional *safe* artifacts and blocking them pushes people around the hook. |
| 10 | Deployment and cloud-provisioning binaries | No deployment is authorized by any current work order (`CLAUDE.md` section 9; issue #1 section 7). |

Denials are returned as a structured decision carrying a reason. A denial
reason should name the rule, the sanctioned alternative where one exists, and
the escalation route (`docs/governance/escalation-policy.md`) — otherwise the
predictable agent behaviour is to retry variants until one is allowed (FR-12).

### 2. Deliberate fail direction of each check

The guard fails in **opposite directions on purpose**, and the direction is
part of the policy, not an implementation detail:

| Decision point | Direction | Why this direction is intended |
|---|---|---|
| GitHub identity cannot be verified as `acet534bot-stack`, on a mutating operation | **Fail closed (deny)** | An unverifiable actor is exactly the case the identity gate exists for (issue #1 section 5.B; `docs/governance/escalation-policy.md` threshold 4). |
| A command cannot be parsed/tokenized | **Fail closed (deny)** | "I could not understand this command, therefore it is safe" is wrong in precisely the cases that matter, and the unparseable set grows as the parser is hardened (FR-03). |
| Branch or repository context cannot be determined for a protected-branch check | **Fail closed (deny)** | The asset being protected is the highest-value one; an undeterminable context must not silently allow (FR-05). |
| The guard's analysis budget is exhausted before a command is classified (e.g. shell payloads or command substitutions nested deeper than the parser will follow) | **Fail closed (deny)** | This is the same condition as "cannot be parsed" — *the guard did not finish analysing this* — and the direction must not depend on which code path noticed. Added after cycle 2, where the shipped guard was found to take the **opposite** direction at its depth bound (FR-25, QA report finding QA-12, SEC-22). |
| A payload the guard skips as *data* turns out to be fed to a shell interpreter (a heredoc body piped or redirected into `sh`/`bash`) | **Fail closed (deny): inspect it as commands** | Heredoc bodies are skipped so that a document can quote a denied command without being blocked (FR-11d). That exemption is about data. When the body is executed by a shell, it is a command list and the ordinary rules apply. Added after cycle 2 (FR-24, SEC-13). |
| An internal hook exception occurs | **Fail open (allow)** | A bug in the guard must not become a total tool-call outage. This is the one place where availability outranks enforcement. |
| Malformed or empty hook stdin | **Fail open (allow)** | stdin is produced by Claude Code, not by the agent; crashing here would break every tool call. |
| The hook cannot be reached or run at all (`$CLAUDE_PROJECT_DIR` unset/wrong, script unreadable, no `python3`) | **Fail open (allow) — but say so** | No hook failure mode may deny every tool call, because the recovery action is itself a tool call (FR-02). The **intent added after cycle 2** is that this direction is paired with a visible signal: a session in which the guard is not running must be distinguishable from a guarded one (FR-27, SEC-19, residual risk R9). Silent degradation is the direction plus a missing half. |

The distinction a future reviewer is most likely to miss is stated here rather
than left implicit: **the guard may fail open when it could not run at all, and
may not fail open when it ran and did not finish understanding the command.**
"I could not finish analysing this" is a denial condition regardless of which
code path reached it — tokenizer, depth bound, or an exemption that turned out
to cover executable input.

### 3. Residual limits proposed for acceptance

These are the known cost of a client-side heuristic guard. Nothing below is a
defect to be "fixed later" — each is a property of the design, and the
repository must stop claiming more than the mechanism delivers.

**"Accepted" here means proposed for acceptance.** This ADR is `Proposed`; the
acceptance event is the Owner merging BOOT-001. Until then nobody has accepted
these, which is exactly the reading the cycle-2 failure review records
(residual-risk table, R4–R7: "recorded but not yet accepted"). A gap discovered
*after* this list was written does not join it silently — it goes in
[§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard) until
it is either fixed and re-verified, or accepted by a named accepter with a
rationale.

1. **The guard is not a sandbox.** It is a heuristic tripwire.
2. **It inspects a *description* of a command**, not the process that ends up
   running. Aliases, shell functions, `$PATH` shadowing, and a modified shell
   profile can all make the executed command differ from the inspected string.
3. **Arbitrary `Bash` is granted to 11 of the 13 roles.** Any denylist is
   enumerable-badness; only `solution-architect` and `ux-designer` are
   genuinely constrained by their tool grant.
4. **`Write`/`Edit`/`MultiEdit`/`NotebookEdit` are inspected for *secret paths
   only*; there is no *governance*-path control on file mutation.** All four
   file-mutation tools are checked against the secret-path pattern set (§1 item
   9) — writing `.env` is denied, writing `.env.example` is not. What is
   **not** inspected is governance paths: nothing stops a `Write` to
   `CLAUDE.md`, `.claude/settings.json`, or the guard's own source. And `Bash`
   alone remains a superset of `Edit`, so the file-mutation inspection is a
   tripwire rather than a control.

   **Corrected 2026-08-28 (cycle 3).** This limit previously read "**`Write`
   and `Edit` are uninspected.** There is no path-level control on file
   mutation" — which was **false as written**, in the alarming direction, and
   was the last artifact carrying the stale claim. Filed independently as
   **QA report finding QA-18 (Informational)** and **FR-35(a) (Low)**, each
   with a measured probe table; `.claude/hooks/README.md` and the guard's own
   comment already stated the accurate narrower form. The superseded sentence
   is preserved verbatim in the [Amendment history](#amendment-history), and
   the divergence has a row in [§5](#5-verified-divergences-between-this-policy-and-the-shipped-guard)
   because §5 is where a reader is entitled to look for exactly this.
5. **Every control here is client-side and self-modifiable.** An agent holding
   `Bash` can rewrite the guard, the settings, or the fixture suite and re-run
   the suite to produce a green result.
6. **Reviewer independence is a prompt-level and human-review control, not a
   technical one.** Withholding `Edit` from the reviewer roles does not deliver
   the property; `Write`/`Bash` substitute for it completely (FR-13). Any
   validator output or documentation asserting otherwise overstates the
   mechanism.
7. **A preceding `cd` is not tracked.** `cd /other/repo && git push` is
   evaluated without knowing the working directory changed, so a
   protected-branch decision can be computed against the wrong repository.
   `.claude/hooks/README.md` discloses this; it is listed here because that
   README makes this ADR the place accepted limits live, and the two documents
   were found to diverge (QA report finding QA-11; FR-05's residual half). The
   cycle-2 failure review accepted the *reasoning* — tracking `cd` across a
   chain is judged riskier than the gap it closes — but, per the note above,
   the Owner's merge is still the acceptance event.

### 4. Scoped, non-permanent exceptions

The denial of `actions/*` API endpoints (item 6 above) is expected to be
**amended** by the separately-approved CI work order that issue #1 section 7
refers to ("CI/status-check bootstrapping follows in a separately approved work
order"). It is recorded here as a policy that a future authorized work order
will narrow, not as a permanent hardcode. Any such allowance must be amended
into this ADR — explicitly, scoped to the authorizing work order — rather than
introduced silently in code.

### 5. Verified divergences between this policy and the shipped guard

**Dated snapshot. Cycle-2 state recorded 2026-08-28; cycle-3 state recorded
2026-08-28 after the three cycle-3 reviews.** Per the Context section: where
this ADR and the code disagree about *intent*, this ADR is the record of what
was decided; where they disagree about *behaviour*, the code is the fact and the
divergence is a finding. This section exists so a reader of §1–§3 cannot mistake
an intent for a verified property.

The Project Scribe **did not execute any probe** and does not adjudicate any of
these. Every entry is quoted from a report filed by an independent reviewer
role, and each closes only when that same role re-verifies it — not when an
implementer or the Scribe says so. **The cycle-3 column below records what those
roles reported in their own cycle-3 re-verification**, which is why rows can now
read `Closed`; the cycle-2 column is kept as history rather than overwritten
(FR-35(b)).

#### 5.1 Divergences filed in cycle 2, re-verified in cycle 3

| Policy statement | Divergence as filed | Filed by (report §) | Cycle-2 state (as filed) | **Cycle-3 state (2026-08-28)** |
|---|---|---|---|---|
| §1 item 1 — protected-branch coverage | `git push origin HEAD`, `git push -u origin HEAD`, `git push origin @`, `git push --all`, `--tags`, `--follow-tags` were allowed, including from a checkout on `main`/`develop` | **FR-23 (High)**, failure review §13; **SEC-16 (Medium)**, security review §9.5 | Open | **Closed for every recorded reproduction** (failure review §20.1/§20.3). **But the class is re-opened by a different spelling** — `git push --al origin` — see §5.2 **FR-31/QA-20**. |
| §1 item 3 — destructive/history-rewriting git | `git filter-branch`, `git reflog expire`, `git gc --prune=now`, `git update-ref refs/heads/main`, `git symbolic-ref HEAD refs/heads/main`, `git branch -M main`, `git remote set-url` were allowed | **QA report finding QA-11 (Low)**, §C2.7 | Open | **Closed for the filed reproductions.** Partially re-opened by non-canonical flag spellings (`git reset --har`, `git branch -Dt main`) — see §5.2 **QA-20**. |
| §1 items 4–6 — merge and Owner-only API classes | `gh api` writes to `git/refs`, `contents`, `merges`, and `graphql` mutations were allowed, and a doubled path separator defeated an admin path pattern | **SEC-12 (High)**, security review §9.5 | Open | **Closed for the REST classes and for the `//` normalisation evasion** (security review §10.2). **The GraphQL sub-case regressed and was refiled as SEC-25 (High)** — see §5.2. |
| §1 item 8 — identity/config re-selection | `gh auth switch\|login\|logout\|refresh\|setup-git` and `gh config set` were not covered — they change the stored identity rather than pointing at another one | **QA report finding QA-6 (Medium)**, §C2.7; **SEC-11 (High)**, security review §9.5 | Open | **Closed** (security review §10.2; failure review §20.2). |
| §1 item 8 — same class, reached another way | A leading `timeout`/`xargs`/`setsid`/`sudo` token escaped the wrapper allowlist, restoring FR-01's Blocker command shape; and a heredoc body fed to `sh`/`bash` is skipped as data, so the class can be re-opened with an ordinary multi-line-script idiom | **SEC-10 (Critical)**, security review §9.5; **FR-24 (Medium)**, failure review §13; **SEC-13 (High)** | Open | **Closed.** The wrapper allowlist was **deleted**, not extended; the failure review records 34 spellings denied including the entire SEC-10 class (§20.2), and the security review closes SEC-10 and SEC-13 (§10.2). Narrowed by **SEC-26** — see §5.2. |
| §2 — "cannot be parsed ⇒ deny" | The parser's depth bound took the opposite direction: past four levels of nesting the guard returned allow | **FR-25 (Medium)**; **QA report finding QA-12 (Low)**; **SEC-22 (Low)** | Open | **Closed** (failure review §20.1/§20.3). |
| §2 — availability of the guard | A single unbalanced quote in a few thousand lines cost minutes of CPU inside the hook; no `timeout` is declared, so behaviour on harness timeout (stall, or unchecked tool call) is **established by nobody** | **FR-26 (Medium)**; **SEC-15 (Medium)** | Open | **Reduced, NOT closed.** `"timeout": 20` is now declared and the filed reproduction went 195.61 s → 0.21 s, but the class survives on another axis (**FR-32**, **SEC-27**) and harness behaviour on hook timeout is *still* established by nobody. Residual risk **R10** stays open. |
| §2 — hook unreachable ⇒ allow | The degraded path produces exit 0 and **no output at all**, so a session with enforcement off is indistinguishable from a guarded one | **FR-27 (Medium)**; **SEC-19 (Medium)**; residual risk **R9** | Open | **Closed as filed** (5/5 disable conditions warn; SessionStart banner correct). Residual risk **R9 is reduced, not closed**: a gutted-but-readable guard still reports `ACTIVE`, and whether a `PreToolUse` hook's stderr on exit 0 reaches anyone is established by nobody. |
| §2 — branch context ⇒ fail closed | Direction verified correct, but the first commit in a repository with an unborn `HEAD` is denied with an instruction that cannot be followed | **FR-30 (Low)** | Open | **Closed.** |
| §1 item 9 — secret reads/writes | Secret *directories* not matched; argument-position writers (`tee`, `dd of=`, `cp`) not checked while redirection writers are; and a search **pattern** that merely mentions `.env` is denied as if it were a file read | **SEC-17**, **SEC-23** (Medium/Low); **FR-29 (Low)** | Open | **Closed.** Secret paths are now denied for `Write`/`Edit`/`MultiEdit`/`NotebookEdit` as well — which is what made §3 limit 4 stale (see §5.2, QA-18/FR-35(a)). |
| §1 items 7–8 — composition | `gh alias set` composes two individually-allowed calls into a denied operation; the identity denylist is incomplete on both the `gh` and `git` sides | **SEC-18**, **SEC-14 (Medium)** | Open | **Closed on the `gh` side; still open on the `git` side** — `git config alias.pf 'push --force'` then `git pf origin main` reproduces a denied operation from two allowed calls. Refiled as **SEC-28** — see §5.2. |

**Ten of these eleven rows are now closed on the filing roles' own
re-verification; one — "availability of the guard" — is reduced but not
closed.** Until this amendment all eleven still read `Open`, which is the
record-versus-reality failure **FR-35(b)** filed: a reader following the
cross-link from ADR-0003 would have concluded that no remediation had happened.
That was a genuine defect in this record, not in the code.

#### 5.2 Divergences filed in cycle 3 — **none of these is accepted, and none is closed**

| Policy statement | Divergence as filed | Filed by (report §) | State |
|---|---|---|---|
| §1 items 4–6 — merge and Owner-only API classes | **`gh api graphql -F query=@file` is ALLOWED** — `gh`'s own documented way to pass a query from a file — re-opening SEC-12's merge / ref-write / contents class. **And `.claude/hooks/README.md` line 216 documents that exact spelling as "CLOSED (deny)".** | **SEC-25 (High)**, security review §10.7 | **Open — with `platform-engineer`.** This is the cycle's blocking finding. |
| §1 items 1–3 — every flag-matching rule | **The guard's model of a git flag is not `git`'s.** Flags are matched as exact literals, while `git`'s `parse-options` accepts bundled short options and any unambiguous long-option prefix. `git push -fu origin wo/x` is an allowed force-push; `git push --al origin` re-opens the `--all` hole; `git reset --har`, `git branch -Dt main`, `git clean --for --dir` are allowed. | **FR-31 (High)**, failure review §22; **QA report finding QA-20 (High)**, §C3.13.c; root cause registered as residual risk **R11** | **Open — with `platform-engineer`.** Filed by two roles independently, against different rules, with the same root cause. |
| §1 item 8 — identity/config re-selection | The identity-token scan **skips any token containing a space**, so `VAR="value with space" cmd` escapes it. For `GIT_SSH_COMMAND` and multi-parameter `GIT_CONFIG_PARAMETERS` the space is not optional, so the denial is inoperative in normal usage — in the one class this ADR and ADR-0003 describe as denied *outright, at any position*. | **SEC-26 (Medium)**, security review §10.7 | **Open — with `platform-engineer`.** Directly narrows §1 item 8 and therefore [ADR-0003](ADR-0003-github-identity-escalation-risk.md)'s in-repo mitigation. |
| §2 — "analysis budget exhausted ⇒ fail closed" | Two unbounded quadratic analysis costs remain and both cross the newly-declared `"timeout": 20`: a **correct DENY arrives at 24–35 s and is killed by the harness rather than delivered**. Separately, a ~600 KB single-line command outruns the timeout, and what the harness then does is established by nobody. | **SEC-27 (Medium)**, security review §10.7; **FR-32 (Medium)**, failure review §22; residual risk **R10** | **Open, and explicitly unverified** — the direction the §2 row states is not the direction the system takes when the hook is killed. |
| §1 items 7–8 — composition | `git config alias.pf 'push --force'` (ALLOW) then `git pf origin main` (ALLOW) reproduces a denied operation from two allowed calls, with no shell trickery. Undisclosed. | **SEC-28 (Medium)**, security review §10.7 | **Open — with `platform-engineer`.** The `gh`-side half of SEC-18 is closed; this is the `git`-side half. |
| §1 items 1–3 — denial-reason actionability | **The documented remedy for the largest false-positive class does not work.** `.claude/hooks/README.md` tells the reader to quote the argument; that is false for two of the three examples the README itself gives, and there is no remedy at all for path operands. Interacts with FR-12 (agents retry variants when a denial is not actionable). | **FR-33 (Medium)**, failure review §22 | **Open — documentation and message text.** |
| §1 item 1 — protected-branch scope | `git branch -M/-m/-d/-D` is the **last repository-blind protected-branch rule**: it denies identically in a throwaway repository, its reason misdescribes the operation, and it blocks one spelling of "create a branch called `main`" while allowing three others. | **FR-34 (Low)**, failure review §22 | **Open — with `platform-engineer`.** |
| §1 item 10 — deployment binaries | The deploy-binary rule is the only positional rule that denies on a bare token with **no** operation structure, so an ordinary path operand whose basename collides (`git add infra/terraform`, `ls docs/aws`) is denied with a deployment warning. Over-blocks only. | **SEC-29 (Low)**, security review §10.7 | **Open — the inverse risk the design's own docstring did not scope.** |
| §3 limit 4 — `Write`/`Edit` inspection | §3 limit 4 claimed `Write`/`Edit` are uninspected. **False:** `Write`, `Edit`, `MultiEdit` and `NotebookEdit` are all inspected against the secret-path list; **governance** paths are what is uninspected. This ADR was the last artifact carrying the stale text, and §5 did not list it. | **QA report finding QA-18 (Informational)**, §C3.7; **FR-35(a) (Low)**, failure review §22 | **Corrected in this amendment** — §3 limit 4 rewritten, superseded sentence preserved in the Amendment history. Closes only when QA and the failure reviewer re-verify. |
| §5 itself — record versus reality | All eleven §5.1 rows read `Open` after ten had been verified closed, and the cycle-3 verdicts/counts had not reached `docs/status/`, `docs/quality/README.md` or `docs/requirements/traceability.md`. | **FR-35(b) (Low)**, failure review §22; **QA report finding QA-19 (Medium)**, §C3 | **Addressed in this amendment and in the cycle-3 record refresh.** Closes only when the filing roles re-verify. |

**A note on SEC-25 that applies beyond SEC-25.** Its severity comes from the
third element, not the first: a gap that the documentation asserts is **CLOSED**
is worse than a disclosed one, because every downstream reader — this ADR, the
QA report, the failure review — inherits the claim and has no reason to re-test
it. The security review found it "only because I tested the documentation rather
than trusting it." **No document in this repository, including this one, may
mark a guard behaviour closed on anything other than a reviewer's own
re-verification.** That is the rule §5 exists to enforce, and it is why the
cycle-3 column above cites a report section for every `Closed`.

**What this section does not say.** It does not say the guard is broadly wrong —
the opposite is now on record from three independent roles. The cycle-3 failure
review reports **twenty-nine of the thirty** cycle-1/cycle-2 findings resolved or
correctly escalated and calls this "the strongest remediation of the three
cycles"; the security review reports all four cycle-2 blockers closed and 22 of
24 prior findings resolved with **no regression**; the QA report records all
thirteen prior QA findings resolved. All three nevertheless returned **FAIL**,
each on a *different* narrow High found by testing a spelling the previous cycle
had not tried. Those assessments are the reviewers'; this section records them
rather than restating them as the Scribe's own conclusion.

### 6. Architecture change: from literal matching to a fail-closed command allowlist (2026-08-28)

**Recorded as a decision, in advance of and alongside the implementation**, per
`.claude/hooks/README.md`'s rule that hook changes are governance changes and
must be recorded "before or alongside the edit". A `platform-engineer` is
implementing this concurrently; this section is the *decision*, not a claim
about shipped behaviour, and §5 remains the place where the two are reconciled.

#### What changes

The guard moves **from enumerating dangerous spellings to a fail-closed command
allowlist with explicit argv grammars**, for these command families:

| Family | Scope |
|---|---|
| **Git** | the `git` binary and its subcommands |
| **GitHub CLI** | `gh`, including `gh api` and `gh auth`/`gh config` |
| **Credentials** | credential-disclosure and credential-mutation commands (§1 item 7) |
| **Deployment** | the deployment/cloud-provisioning binaries of §1 item 10 |
| **Publication** | commands whose effect is to publish — push, release, and equivalents. ~~(see [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) §2, which gates publication on a final independent PASS)~~ **Amended 2026-08-28: ADR-0005 §2 is superseded** — work-branch pushes are continuous and ungated; releases remain Owner-only. ADR-0005 §3 (no host/account-specific operational detail) is in force and now binds at **every** push |

For a command in one of these families, the guard matches the **whole argv
against an explicit grammar** for that subcommand — an allowlist of permitted
shapes with their permitted options and operands — and **denies anything the
grammar does not admit**. An unrecognised subcommand, an unrecognised option, or
an operand shape the grammar does not cover is a **deny**, not an allow.

Commands outside these families are unaffected: they remain subject to §1's
other rules and to the §2 fail directions, and ordinary read-only work is not
routed through a grammar.

#### Why — the rationale, stated plainly

**Three review cycles proved that enumerating dangerous spellings does not
converge.** That is not an interpretation; it is the shape of the evidence:

- **Cycle 1** found the wrapper-dispatch gap (SEC-01) and the fail-direction
  defects.
- **Cycle 2** found that the *wrapper allowlist* introduced to fix cycle 1 was
  itself enumerable — `timeout`/`xargs`/`setsid`/`sudo` walked straight through
  it (**SEC-10, Critical**).
- **Cycle 3** found that the *positional classification* introduced to fix cycle
  2 was correct in structure but still matched **flags** as literals, so
  `git push -fu` and `git push --al` walk through it (**FR-31**, **QA-20**),
  and that a file-borne GraphQL spelling walks through the API rule
  (**SEC-25**).

Each cycle's fix was right and each was defeated by a spelling nobody had
enumerated yet. The QA report states the generalisation as an observation about
method: *"a literal-matching guard reviewed by literal-reproduction testing will
keep producing exactly this result."* The failure review registers the same
thing as residual risk **R11** and notes it "will recur for every flag rule any
future work order adds, in both directions."

A grammar inverts the burden. Instead of asking "have we thought of every way to
write this dangerous thing?", it asks "is this exactly a shape we have decided is
safe?" — and the answer for a spelling nobody anticipated is **deny**, which is
the direction §2 already fixes as policy for every other "we did not finish
understanding this" condition. This section makes the guard's *matching* obey the
same rule its *parsing* already does.

#### What this does not change

- **The denial classes of §1 are unchanged.** This is a change of mechanism, not
  of policy: the same operations are denied, by a different method.
- **The fail directions of §2 are unchanged**, and the grammar's default-deny is
  an application of them rather than a new rule.
- **The residual limits of §3 are unchanged**, in particular limits 1–5: an
  allowlist grammar is still client-side, still self-modifiable, still inspects a
  *description* of a command, and is still not a sandbox. **It does not turn the
  hook into a security boundary** (§0).
- **§0 is unchanged and load-bearing.** Server-side branch protection remains the
  real boundary. A better local guard does not make it one.

#### Known costs, recorded now rather than discovered later

- **False positives will increase, and they now fall on legitimate work by
  construction.** Anything the grammar does not admit is denied, including
  spellings that are perfectly safe and simply unanticipated. §3's alternatives
  table already flagged this against a general `Bash` allowlist ("it would block
  ordinary read-only work"); scoping the allowlist to five command families is
  the mitigation, and it is a partial one. False positives must be routed through
  `docs/governance/escalation-policy.md`, not worked around — and **FR-33** is
  already on record that a denial whose documented remedy does not work produces
  the retry ladder FR-12 warned about.
- **The grammars become governance artifacts.** Adding a permitted shape is a
  policy change and amends this ADR; it is not a code tweak.
- **This does not close any §5.2 row by itself.** SEC-25, FR-31/QA-20, SEC-26,
  SEC-27/FR-32, SEC-28, FR-33, FR-34 and SEC-29 close when the roles that filed
  them re-verify them against their own recorded reproductions.

#### Why this amends ADR-0002 rather than superseding it as a new ADR

Superseding was considered and rejected. §1 (what is denied), §2 (fail
directions), §3 (residual limits) and §4 (scoped exceptions) are **unchanged in
substance** by this change — the same classes are denied, in the same directions,
with the same known costs. A superseding ADR would have to restate all of them
verbatim to remain readable, and it would orphan §5, which is the accumulated,
dated, three-cycle record of where this policy and the code diverged and who
verified what. That history is the most load-bearing part of the document and it
attaches to *this* policy. Recording the mechanism change as a dated amendment
keeps the policy, its divergence history, and its amendment trail in one place,
which is what `CLAUDE.md` section 5 asks for. **If a future change alters the
denied classes themselves — rather than the method of detecting them — that is a
new ADR, not another amendment.**

## Alternatives considered

| Option | Why not chosen |
|---|---|
| No local hooks at all; rely solely on GitHub branch protection | Server-side rules do not catch a destructive *local* action (`reset --hard`, a secret read, a deploy CLI) and give no feedback at the point of the mistake. Issue #1 section 5.B explicitly requires the guard. |
| Treat the hook as the security boundary and harden it until it is one | Not achievable: the guard runs in the same trust domain as the agent it guards, and the agent holds `Bash`. Claiming boundary status would be the more dangerous error, because it invites relying on it (see residual limits 1–5). |
| Allowlist rather than denylist for **all** of `Bash` | Materially safer in principle, but it would block ordinary read-only work and drive agents toward wrapper forms that defeat inspection anyway. Not evaluated in depth; if the Owner wants it, it is a separate decision. **Partially superseded on 2026-08-28:** §6 adopts a fail-closed allowlist scoped to five command families (Git, GitHub CLI, credentials, deployment, publication), which is the narrow form of this option. A blanket `Bash` allowlist remains rejected for the reason given here. |
| Another round of literal enumeration (extend the flag lists, add the missing spellings) | Rejected in §6 after three cycles of evidence that it does not converge: each cycle's enumeration was defeated by a spelling the next cycle thought of first (SEC-01 → SEC-10 → FR-31/QA-20/SEC-25). Registered by the failure review as residual risk **R11**. |
| Fail open on unparseable commands (the behaviour BOOT-001 shipped) | Rejected: it is the wrong direction for the assets being protected, and the unparseable input set grows as the parser gets stricter (FR-03). |
| Fail closed on internal hook exceptions | Rejected: a hook bug would then deny every tool call, including the calls needed to repair it. |
| Record no baseline ADR and let each fix carry its own rationale | This is the status quo FR-10 filed against: it makes `.claude/hooks/README.md`'s own rule unfollowable and lets policy drift accumulate without a decision trail. |

## Consequences

- **Positive:** hook changes now have a recorded policy to amend, so the rule
  in `.claude/hooks/README.md` and the Definition of Done are satisfiable. The
  fail directions are stated as intent, so a future reviewer can tell a
  deliberate direction from a bug. The residual limits are written down, so the
  repository stops implying protection it does not provide — and §5 keeps the
  gap between the intent and the code visible instead of letting the ADR quietly
  stand in for the behaviour.
- **Negative / risk — recording a policy does not implement it.** What was
  verified, by whom, and when, stated as a dated fact rather than as a standing
  claim:
  - **2026-08-28, cycle 2.** The independent `failure-reviewer` role re-tested
    each claim in this ADR against the shipped guard rather than reading the
    code alone (failure review §16) and reports **all five §2 fail directions
    and nine of the ten §1 denial classes true of the code**, with §1 item 1
    overstated (FR-23) and §1 item 8 needing qualification (FR-24). The
    `qa-engineer` and `security-reviewer` roles independently re-ran their
    cycle-1 reproductions and record those findings as resolved. The remaining
    differences are enumerated in §5; **none of them is closed**, and all three
    cycle-2 verdicts are FAIL.
  - **2026-08-28, cycle 3 — this supersedes the cycle-2 paragraph above as the
    current statement of verification, and the cycle-2 paragraph is retained as
    dated history, not deleted.** All three roles re-verified against the
    rewritten guard. The `failure-reviewer` reports **twenty-nine of the thirty**
    cycle-1/cycle-2 findings resolved or correctly escalated (§20.1) and, in its
    ADR-versus-reality pass (§24), verifies §3 limits 1, 2, 3, 5, 6 and 7 true of
    the code and limit 4 **false** (FR-35(a) — corrected in this amendment). The
    `security-reviewer` reports all four cycle-2 blockers closed and 22 of 24
    prior findings resolved with **no regression** (§10.2/§10.8). The
    `qa-engineer` reports all thirteen prior QA findings resolved. **Ten of §5.1's
    eleven rows are now closed on the filing roles' own re-verification; one is
    reduced but not closed.** Nevertheless **all three cycle-3 verdicts are
    FAIL**, each on a different narrow High: **SEC-25**, **FR-31**, **QA-20** —
    all recorded in §5.2, **none accepted, none closed**.
  - That verification was performed against an **uncommitted working tree** that
    the `platform-engineer` is still changing — and is changing again now, per
    §6. §5 is therefore a dated snapshot, not a guarantee about the tree at merge
    time, and §6 is a decision rather than a description of shipped behaviour.
  - The rule this bullet exists to enforce is unchanged: **cite §5 and the
    review reports for what the guard does; cite this ADR only for what was
    decided.** Anyone quoting §1 or §2 as evidence of current behaviour is
    misusing the document.
  - The cycle-1 wording of this bullet said the fixes were open; that was true
    when written and is now false. It is preserved verbatim under
    [Amendment history](#amendment-history) rather than deleted.
- **Negative / risk:** a stricter parser and stricter fail directions will
  produce false positives. FR-11 shows three prescribed remediations that, taken
  literally, would block the mandated `gh pr create` idiom, a
  Definition-of-Ready sync command, and the next authorized work order. False
  positives must be routed through `docs/governance/escalation-policy.md`, not
  worked around.
- **Follow-up:** remediation of the §5 divergences amends this ADR rather than
  inventing policy, and each one closes only when the reviewer role that filed
  it re-verifies it; the `actions/*` amendment belongs to the CI work order; and
  the residual risks R1–R11 in the failure review need an explicit accept or
  reject — R1 in particular is **not** accepted here and is carried in
  [ADR-0003](ADR-0003-github-identity-escalation-risk.md), while R9 (guard
  liveness is unobservable) and R10 (hook latency/timeout behaviour is
  undeclared and unverified) are cycle-2 risks, both **reduced and neither
  closed** in cycle 3, and **R11 (the guard's model of a git flag is not
  `git`'s)** is new in cycle 3 and is the root cause §6 exists to address. All
  are recorded in §5, not accepted.
- **Follow-up:** any of the §5 items that is to be *accepted* rather than fixed
  needs a named accepter and a rationale, recorded as a dated amendment below.
  The cycle-2 failure review states the bar plainly: "Silence is not
  acceptance."
- **Follow-up — §6 is a decision, not a delivery.** The allowlist/grammar
  re-architecture is being implemented concurrently by a `platform-engineer`.
  Nothing in §6 may be cited as evidence of current guard behaviour; §5 and the
  three review reports are the only sources for that. When the grammars land,
  each §5.2 row closes only on re-verification by the role that filed it, and
  any *permitted shape* added to a grammar is a policy change that amends this
  ADR.

## Amendment history

This ADR is amended by dated entry, never by silent rewrite (`CLAUDE.md`
section 5). The status is unchanged by these amendments: still `Proposed`, still
unconfirmed by the Owner.

| Date | Cycle | Changed by | What changed and why |
|---|---|---|---|
| 2026-08-28 | 1 | Project Scribe | Initial record, remediating **FR-10** (no baseline ADR for the local enforcement policy). |
| 2026-08-28 | 2 | Project Scribe | Amended after the three cycle-2 reviews, to remediate **FR-28(a)/(b)**, **QA report finding QA-6**, **SEC-11** and **FR-23**. (1) §1 item 1 rewritten to state the protected-branch intent in terms of *the ref that ends up updated* rather than implying verified coverage of every spelling. (2) §1 item 8 rewritten to state the identity intent as environment variables, tool flags **and** the tools' own account-management subcommands — the previous wording said "variables and flags" while the shipped guard covered neither `gh auth …` nor `gh config set`. (3) §1 item 3 sharpened to name local history/ref rewriting, restating `CLAUDE.md` section 3 rather than adding policy. (4) §2 gained three rows (analysis budget exhausted; heredoc body fed to a shell; hook unreachable) so both fail directions are recorded, not just the convenient ones. (5) §3 retitled and prefaced to make clear that "accepted" means *proposed for acceptance*, and gained limit 7 (`cd` is not tracked), which `.claude/hooks/README.md` disclosed and this ADR did not (QA-11). (6) New §5 records the verified divergences between this policy and the shipped guard, as filed by the three reviewer roles, **none of them accepted**. (7) The Consequences bullet quoted below was replaced with a dated verification statement. |
| 2026-08-28 | 3 | Project Scribe | Amended after the three cycle-3 reviews, and to record the architecture change authorized for cycle 4. Remediates **FR-35(a)/(b)**, **QA report finding QA-18**, and the record half of **QA-19**. (1) **New §0** states the distinction between server-enforced protection and local defence-in-depth plainly, with the two corollaries reviewers have had to restate every cycle — the central lesson of three cycles, previously implicit rather than stated. (2) **§3 limit 4 corrected**: it claimed `Write`/`Edit` are uninspected, which is false — `Write`/`Edit`/`MultiEdit`/`NotebookEdit` are inspected for **secret paths**; **governance** paths are what is uninspected. Superseded sentence preserved below. (3) **§5 split and re-dated**: §5.1 keeps the eleven cycle-2 rows *as filed* and adds a cycle-3 state column — **ten verified closed, one reduced-not-closed** — and §5.2 records the ten cycle-3 divergences (**SEC-25**, **FR-31**/**QA-20**, SEC-26, SEC-27/FR-32, SEC-28, FR-33, FR-34, SEC-29, QA-18/FR-35(a), FR-35(b)/QA-19), **none accepted, none closed**. Before this, all eleven §5 rows read `Open` against code that had moved — exactly the record-versus-reality failure §5 exists to prevent. (4) **New §6** records the move from literal dangerous-option matching to a **fail-closed command allowlist with explicit argv grammars** for the Git / GitHub CLI / credentials / deployment / publication families, with the rationale (three cycles proved enumerating dangerous spellings does not converge), what it does *not* change, its known costs, and why it amends this ADR rather than superseding it. (5) Alternatives table updated: the blanket-`Bash`-allowlist row notes its partial supersession by §6, and "another round of literal enumeration" is recorded as explicitly rejected. (6) Consequences gained a dated cycle-3 verification paragraph; the cycle-2 paragraph is retained as history. (7) Residual-risk follow-up extended to R11. **No §1 denial class and no §2 fail direction was changed by this amendment.** |

| 2026-08-28 | 4 | Project Scribe | Amended to carry **two Human Owner corrections received directly on 2026-08-28**, recorded in full in [ADR-0004](ADR-0004-merge-authority-delivery-controller.md) and [ADR-0005](ADR-0005-public-repository-disclosure-policy.md). (1) **§1 item 4 narrowed in intent**: the merge denial now names **`main`** — which stays **absolute and unwaivable** — while a merge of an internal PR **into `develop`** by the **ACET Delivery Controller**, once all required checks and independent reviews PASS, is **permitted**. The superseded intent is preserved verbatim below. (2) **§6's "Publication" family re-annotated**: ADR-0005 **§2**'s push gate is superseded, so work-branch pushes are continuous and ungated; **ADR-0005 §3 is in force and now binds at every push**, and releases remain Owner-only. (3) The Traceability cross-reference to a future "BOOT-002" amending item 4 is superseded — the Delivery Controller is active now. **No other §1 denial class and no §2 fail direction was changed.** **This amendment changes recorded *intent* only. The guard itself is the `platform-engineer`'s, concurrent with this record, and is subject to the same independent re-review as everything else — recording an intent is not implementing it (§5 exists for exactly this gap).** |

**Superseded text, preserved verbatim (cycle-1/2/3 §1 denial class 4 intent):**

> | 4 | `gh pr merge` and merge-equivalent API calls | Only a human merges; no
> agent merges anything (`CLAUDE.md` section 9). |

That intent was accurate under ADR-0004 as originally recorded, which deferred
the Delivery Controller's installation to a future work order. The **Human
Owner superseded that on 2026-08-28**: the Delivery Controller is active now and
merges internal `develop` PRs itself. **What did not change, and must never be
read as having changed, is `main`** — no agent may ever merge it, under any
work order, decision record, or instruction.

**Superseded text, preserved verbatim (cycle-1 Consequences bullet):**

> - **Negative / risk:** recording a policy does not implement it. At the time of
>   writing, the shipped guard does **not** match several intents above —
>   QA-1, QA-2, SEC-01…SEC-08 and FR-02…FR-05 are open, and the parse/branch
>   fail directions are currently open where this ADR says closed. This ADR is
>   the target state, not a claim about current behaviour. Anyone citing it as
>   evidence that the guard behaves this way today would be wrong.

That paragraph was accurate when written, mid-remediation. It became false when
the remediation landed in the same uncommitted tree, which is the source-of-truth
conflict **FR-28(a)** filed. It is kept here because a record of what a document
used to assert is part of the audit trail.

**Superseded text, preserved verbatim (cycle-1/cycle-2 §3 residual limit 4):**

> 4. **`Write` and `Edit` are uninspected.** There is no path-level control on
>    file mutation, and `Bash` alone is a superset of `Edit`.

That limit was **false of the shipped code** by cycle 3, and false in the
alarming direction: the guard does inspect `Write`, `Edit`, `MultiEdit` and
`NotebookEdit` against the secret-path list. It was the last artifact carrying
the stale claim — `.claude/hooks/README.md` and the guard's own comment already
stated the accurate narrower form — which is why two independent roles filed it
(**QA report finding QA-18**, **FR-35(a)**). It is kept here rather than deleted
for the same reason as the paragraph above.

## Traceability

- Requirement ID(s): none — this is a governance/process decision, not a
  product requirement.
- Quality attribute ID(s): `QA-0005` (privacy, security, recovery, and
  auditability) — indirectly, in that this policy protects the repository's
  integrity rather than the product's.
- Work order: BOOT-001 — [#1](https://github.com/Shalom2935/finora/issues/1)
- Findings addressed by this record: `FR-10` (cycle 1); `FR-23`, `FR-24`,
  `FR-25`, `FR-27`, `FR-28(a)`, `FR-28(b)`, `SEC-11`, `SEC-16`, `SEC-22`,
  `SEC-19`, and QA report findings `QA-6`, `QA-11`, `QA-12` (cycle 2);
  `FR-35(a)`, `FR-35(b)`, QA report findings `QA-18` and the record half of
  `QA-19`, plus the §5.2 recording of `SEC-25` … `SEC-29`, `FR-31` … `FR-34`
  and `QA-20` (cycle 3) — see §5 and the Amendment history for which are
  *recorded* versus *fixed*. **Recording a divergence is not fixing it**, and
  no finding above is closed by this ADR.
- Open questions: `OQ-0007` — **decided and acted on by the Human Owner on
  2026-08-28** (relayed by the Product Owner, Owner-confirmed the same day);
  **resolved pending confirmation by the three independent cycle-4
  reviewers**, and `Accepted` in
  [ADR-0003](ADR-0003-github-identity-escalation-risk.md) **for the
  credential-boundary decision only** — the residual risk class this policy
  reduces is **reduced, not eliminated**. `OQ-0011` —
  **Resolved** by
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md). See
  [`docs/requirements/open-questions.md`](../requirements/open-questions.md).
- Related decisions: [ADR-0003](ADR-0003-github-identity-escalation-risk.md)
  (the identity-escalation risk this policy reduces but cannot eliminate);
  [ADR-0004](ADR-0004-merge-authority-delivery-controller.md) (merge authority
  — ~~§1 item 4's `gh pr merge` denial is the rule BOOT-002 will have to amend
  for the Delivery Controller~~; **superseded 2026-08-28 by a Human Owner
  correction: the ACET Delivery Controller is active now, so §1 item 4's
  merge denial is amended under **this** work order rather than a future one.
  The change to the local guard is the `platform-engineer`'s, is concurrent with
  this record, and is subject to independent re-review. **The `main` denial is
  not in scope for it and stays absolute** — no agent may ever merge `main`);
  [ADR-0005](ADR-0005-public-repository-disclosure-policy.md) (§5 of which
  forecloses "hide the hook implementation" as a mitigation, and §2 of which
  gates the publication family named in §6).
- Superseded ADR (if any): none. **§6 is an amendment, not a supersession** —
  the reasoning is recorded in §6's final subsection.
