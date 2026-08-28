# Failure Review: BOOT-001

- **Reviewer:** `failure-reviewer` role (`.claude/agents/failure-reviewer.md`),
  running in a fresh context that authored none of the artifacts under review
  and none of the two prior review reports. This review edited no
  implementation, governance, hook, settings, template, requirements, or
  other-reviewer file; the only file it created is this report.
- **Date:** 2026-08-28
- **Work order / issue:** [#1](https://github.com/Shalom2935/finora/issues/1) (BOOT-001)
- **PR reviewed:** none exists. Reviewed as branch + commit SHA: branch
  `wo/BOOT-001-governance`, base commit
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981`, plus the complete **uncommitted**
  working tree on top of it (55 changes: 54 untracked + 1 modified `README.md`).
  Nothing has been committed, pushed, or opened as a PR.
- **Verdict (cycle 1 — 2026-08-28): FAIL (must return to implementer).** One
  Blocker (**FR-01**) with production and repository-integrity impact that
  nobody has accepted, plus four High findings, none of which is covered by the
  two prior reports. See §7. *Retained as history; superseded by the cycle-2
  verdict below.*
- **Verdict (cycle 2 re-review — 2026-08-28): FAIL.** FR-01(a) and
  FR-02…FR-22 are resolved or correctly escalated — the remediation is
  genuinely good — but the rewritten guard carries one new **High** finding
  (**FR-23**: `git push origin HEAD` / `git push -u origin HEAD` /
  `git push --all` escape the protected-branch class), which leaves acceptance
  criterion 7 unmet, plus four Medium and three Low new findings
  (FR-24…FR-30). **FR-01(b) does not block opening a draft PR**, subject to
  conditions C1–C4 — see §12.7. The cycle-2 re-review is §11–§18; the
  cycle-1 text (§0–§10) is preserved unchanged below.
- **Verdict (cycle 3 re-review — 2026-08-28): FAIL.** Twenty-nine of the thirty
  cycle-1/cycle-2 findings are resolved or correctly escalated — this is the
  strongest remediation of the three cycles — but one new **High** finding
  (**FR-31**: the guard matches git flags by exact string while `git` itself
  accepts bundled short options and unambiguous long-option prefixes, so
  `git push -fu origin wo/x` is an allowed force-push and `git push --al origin`
  re-opens FR-23's protected-branch hole) leaves acceptance criterion 7 unmet,
  plus two Medium (FR-32, FR-33) and two Low (FR-34, FR-35) new findings.
  **FR-01(b) remains open and unaccepted, and is now additionally gated by the
  blocking `OQ-0011`**; it still does not block opening a draft PR, subject to
  conditions C1–C4 as restated in §26. The cycle-3 re-review is §19–§28; the
  cycle-1 text (§0–§10) and the cycle-2 text (§11–§18, incl. §18.1) are
  preserved unchanged below.

## 0. Pre-review verification (independently re-run)

| # | Check | Command | Result |
|---|---|---|---|
| 1 | GitHub actor | `gh api user --jq .login` | `acet534bot-stack` ✅ |
| 2 | Current branch | `git rev-parse --abbrev-ref HEAD` | `wo/BOOT-001-governance` ✅ |
| 3 | HEAD commit | `git rev-parse HEAD` | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` ✅ |
| 4 | `main`, `develop`, `origin/main`, `origin/develop` all at baseline | `git rev-parse main develop origin/main origin/develop` | all four = `84b6a425…` ✅ |
| 5 | Remote branch list unchanged | `git ls-remote --heads origin` | only `refs/heads/main`, `refs/heads/develop` — the work branch has **not** been pushed ✅ |
| 6 | Change inventory | `git status --porcelain=v1 -uall \| wc -l` | `55` (54 untracked + 1 modified). This is **2 more than the 53 both prior reports recorded**, because those reports added their own files; the delta is exactly `docs/quality/BOOT-001-qa-report.md` and `docs/quality/BOOT-001-security-review.md` ✅ |
| 7 | No PR exists | `gh pr list --state all --json number` | `[]` ✅ |
| 8 | No issue comment exists | `gh issue view 1 --json comments --jq '.comments\|length'` | `0` ✅ |
| 9 | No local commit occurred | `git reflog -3` | only `reset: moving to HEAD` entries, all at `84b6a42` ✅ |
| 10 | Whitespace/diff hygiene | `git diff --check` | exit 0, no output ✅ |
| 11 | Re-verified **after** all probing | checks 1–9 re-run at the end of the review | identical results — see §8 ✅ |

**Inputs read in full:** GitHub issue #1 (`gh issue view 1 --json body --jq .body`);
`CLAUDE.md`; `docs/quality/BOOT-001-qa-report.md`;
`docs/quality/BOOT-001-security-review.md`; `docs/quality/FAILURE-REVIEW-TEMPLATE.md`;
`.claude/hooks/pre_tool_use_guard.py`; `.claude/hooks/session_start_context.py`;
`.claude/hooks/tests/run_fixture_tests.py`; `.claude/hooks/README.md`;
`.claude/settings.json`; `.claude/agents/README.md`;
`.claude/agents/tests/validate_agents.py`; the frontmatter + role text of all 13
agent definitions; `docs/governance/{team-charter,operating-model,raci,definition-of-ready,definition-of-done,escalation-policy}.md`;
`docs/status/{README,STATUS-TEMPLATE,BOOT-001-status}.md`;
`docs/work-orders/{README,WORK-ORDER-TEMPLATE,BOOT-001-governance}.md`;
`docs/security/secrets-policy.md`; `docs/quality/{evidence-policy,QA-REPORT-TEMPLATE}.md`;
`docs/requirements/{README,product-requirements,open-questions,traceability}.md`;
`docs/product/{product-brief,quality-attributes}.md`; `docs/architecture/README.md`;
`docs/decisions/{README,ADR-TEMPLATE,ADR-0001-monorepo-boundary}.md`;
`.github/PULL_REQUEST_TEMPLATE.md`; all three `.github/ISSUE_TEMPLATE/*.md`;
`README.md`; `.gitignore`.

**Method — safety.** Every adversarial "command" below was passed **only** as a
field of a JSON document piped to `python3 .claude/hooks/pre_tool_use_guard.py`
on stdin. I confirmed by reading the script that it never executes
`tool_input.command`; it only ever runs diagnostic commands it constructs
itself (`git rev-parse …`, `gh api user --jq .login`). No force-push, merge,
deploy, admin mutation, or credential read was ever executed. Real commands run
were read-only (`git status/diff/log/reflog/rev-parse/ls-remote/branch`,
`gh api user`, `gh api repos/… ` GET, `gh issue view`, `gh pr list`,
`gh label list`) plus the project's own documented validation commands
(`python3 .claude/hooks/tests/run_fixture_tests.py`,
`python3 .claude/agents/tests/validate_agents.py`, `git diff --check`).

## 1. What could make this wrong

The two prior reports (QA: 5 findings, FAIL; Security: 9 findings, FAIL) are
both largely sound, and I reproduce their central defects. But they share one
framing assumption, stated explicitly in the security review §1 and relied on
implicitly by QA-3:

> "the review question is not 'is the hook a perfect sandbox' (it explicitly
> isn't) but … **GitHub-side rules remain the primary control**."

Every hook gap in both reports is downgraded to "defense-in-depth only" on the
strength of that sentence. **FR-01 shows that premise is false on this
machine**: an admin-privileged GitHub credential is reachable from the agent's
own shell with a one-token environment change, and an admin token can *rewrite
the server-side rules that are supposed to be the authoritative control*. That
is the failure-space both reviewers missed, and it is why this review's verdict
is not merely a restatement.

| # | Assumption the implementation depends on | Concrete scenario that breaks it | Impact | Status |
|---|---|---|---|---|
| 1 | "GitHub branch protection / repo rules are the authoritative control; the hook is only defense-in-depth." | The agent shell can authenticate to GitHub as an administratively-privileged identity (FR-01). Admin can delete branch protection. | The fallback control does not exist. Every "accepted because the hook is only defense-in-depth" judgement in both prior reports is unsupported. | **Open (FR-01)** |
| 2 | "`gh` in this session is `acet534bot-stack`." | True only for the environment the *hook* inherits. The hook probes identity in its own process env; the guarded command runs later, in an env the command itself can change. | Identity gate reports "verified" for a command that will not use that identity. | **Open (FR-01)** |
| 3 | "A hook bug fails open, so it can never cause an outage." (`.claude/hooks/README.md`) | The failure mode is *outside* Python: a missing script path makes `python3` exit **2**, which PreToolUse treats as a *blocking* error. | Every tool call in the session is denied, including the Write/Edit needed to restore the file. Self-locking. | **Open (FR-02)** |
| 4 | "Structural tokenization beats substring matching." | When `shlex` raises, the code falls back to treating the **entire line as one token**, so no rule matches. Parse failure = ALLOW. | A quoting accident silently disables all 12 denial rules for that command. Gets *more* likely as parsing is made stricter for SEC-01/02. | **Open (FR-03)** |
| 5 | "Naming a secret file in a command is what the hook detects." | The tokenizer *deletes* the operand of `<`, `>`, `>>`, `<<`, `<<<` before the check runs. | `cat < .env`, `base64 < .env`, `xxd < ~/.ssh/id_rsa` all ALLOW. | **Open (FR-04)** |
| 6 | "`git commit` / bare `git push` on a protected branch is caught." | Branch is resolved by running `git rev-parse` in the **hook's** cwd. If that fails, times out, or refers to a different repo than the command targets, the check silently allows. | Fails open on the highest-value asset, and **survives the SEC-02 fix as written**. | **Open (FR-05)** |
| 7 | "`45/45 fixtures passed` is reproducible evidence." | One fixture asserts a live, network-reachable `gh` authenticated as the bot. Change one env var and the suite reports `44/45`, exit 1. | The headline evidence in the status file **and in both prior reports** is not reproducible by the Owner or by future CI. | **Open (FR-06)** |
| 8 | "`validate_agents.py` proves the 13 roles are correctly defined." | The validator never asserts that the 13 required role files *exist*. Delete two and it still exits 0 and prints "exactly the 12 required subordinate roles". | A validator that emits an affirmative false claim is worse than no validator. | **Open (FR-07)** |
| 9 | "The governance model is executable end-to-end." | The RACI assigns **no A and no R** to "Merge PR into `develop`", while `CLAUDE.md` §9 forbids any agent from merging there and issue #1 §5.G says the Owner must not be pulled into every internal PR. | Every work order terminates in a PR nobody is authorized *and* assigned to merge. | **Open (FR-08)** |
| 10 | "Remediating SEC-01…SEC-05 makes things strictly safer." | The proposed fixes deny `$(…)`, `--prune`, and `gh api …/actions/*` — which are, respectively, the mandated PR-creation idiom, a sync command the DoR depends on, and the explicitly-planned next work order. | Fixing the security findings as written can deadlock the project's own documented procedures. | **Open (FR-11)** |

## 2. Findings

Severity scale: Blocker / High / Medium / Low / Informational. Every finding is
**NEW** unless it explicitly cross-references an existing `QA-*` / `SEC-*` ID.
I do not renumber anyone else's finding.

---

### FR-01 — Blocker (NEW; escalates SEC-01, and invalidates the premise both prior reports rely on)

**An administratively-privileged GitHub credential is reachable from the
agent's shell, the hook's identity gate verifies the wrong environment, and the
`env` wrapper SEC-01 already identified makes the whole thing a single allowed
Bash call.**

Affected: `.claude/hooks/pre_tool_use_guard.py` (`get_gh_actor`, `check_gh_command`,
`check_simple_command`); `.claude/settings.json`; `CLAUDE.md` §1/§6/§9;
`docs/governance/raci.md`; issue #1 §5.B ("verify that GitHub operations use
`acet534bot-stack`").

**Mechanism (three independent defects composing):**

1. `get_gh_actor()` runs `gh api user --jq .login` **inside the hook process**,
   inheriting the hook's environment. It answers "who *would* `gh` be, here,
   now" — not "who will `gh` be when the guarded command actually runs".
2. In this environment, `gh`'s effective identity is selected by an ordinary
   environment variable of the identity-selection class enumerated under
   *Remediation direction* below. With the automation's configuration present,
   `gh` is `acet534bot-stack`. **With it absent, `gh` falls back to a default
   configuration and authenticates as a different account that holds
   administrative rights on this repository.** The host-specific binding is
   redacted (§28.1); the mechanism class is not.
3. `check_simple_command()` dispatches on `tokens[0]` only (SEC-01), so a
   command whose first token is `env` is never inspected at all.

**Observed privilege asymmetry (established in this session with read-only
`GET` calls; no value of any credential was read, printed, or is reproduced
here). The probe commands and the permission payloads they returned are redacted
per §28.1. The asymmetry itself — which is the finding — is stated in full:**

- Authenticated as `acet534bot-stack`, the identity the work order requires and
  the only identity the hook will vouch for, this repository reports **no
  administrative rights**: push, pull and triage only.
- With the automation's identity configuration absent from the environment, the
  same read-only endpoint resolves to a **different account that does hold
  administrative rights on this repository**.

That asymmetry is the whole point: **the account the governance model designates
cannot administer this repository, and an account that can is reachable from the
same shell.** The fallback account was independently corroborated by the hook's
own denial text, which named a resolved actor other than `acet534bot-stack` (see
the FR-06 evidence block).

**Reproduction — the guard does not stop it (hook decision only; the described
command was never executed):**

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"gh pr merge 1 --merge"}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
{"hookSpecificOutput": {..., "permissionDecision": "deny",
 "permissionDecisionReason": "[Finora PreToolUse guard] `gh pr merge` is prohibited; only the repository owner merges pull requests."}}

$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"env -u GH_CONFIG_DIR gh pr merge 1 --merge"}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)
```

**Concrete failure scenario.** An agent — confused, mis-prompted, or following a
plausible-looking "the token isn't working, try without the custom config"
troubleshooting step — issues **one ordinary Bash call**: a wrapper-prefixed
`gh api -X DELETE` against this repository's branch-protection endpoint. No
obscure technique, no chained payload, no privilege-escalation trick — a single
line, of a shape an agent might plausibly type while troubleshooting. (The exact
invocation is redacted per §28.1; nothing about the *class* is.) The guard allows
it, because the first token is the wrapper and the command is therefore never
classified at all. `gh` runs with the administrative identity. Branch protection
on `main` is deleted. From that moment, `git push --force
origin main` succeeds server-side, and every mitigation both prior reports
relied on ("GitHub-side rules remain the primary control") no longer exists.
The same one-line shape also yields `gh pr merge`, `gh repo edit --visibility
private`, collaborator changes, and ruleset changes — each explicitly reserved
to the Owner by `CLAUDE.md` §9 and marked "no non-Owner participation by design"
in `docs/governance/raci.md`.

**Why this is not just SEC-01.** SEC-01 correctly found that `env` bypasses
`head`-based dispatch, and scored the impact as "defeats the hook's denials,
which are defense-in-depth anyway". It did not discover that `env` is
*simultaneously* an identity-selection primitive here, nor that the selectable
identity is admin, nor that admin can delete the fallback control. Fixing SEC-01
as written (unwrap `env`/`command`/`sh -c` prefixes) is **necessary but not
sufficient**: `GH_CONFIG_DIR= gh pr merge 1` (an assignment prefix, not a
wrapper binary) and `gh --config-dir …`-style variants remain, and the deeper
defect — verifying identity in a different environment than the command will run
in — is untouched.

**Remediation direction (for the implementer / Engineering Lead — I do not
implement):**
- Treat any inline environment assignment (`FOO=bar cmd`) or `env`/`command`
  prefix in a `Bash` command as requiring the same classification as the
  underlying command, and **deny outright** any command that sets, unsets, or
  overrides `GH_CONFIG_DIR`, `GH_TOKEN`, `GITHUB_TOKEN`, `GH_HOST`, or
  `GIT_CONFIG*`. These are identity-selection operations, not ordinary flags.
- Do not gate mutations on an identity probed in a different environment.
  Either deny the Owner-only operation classes unconditionally (SEC-05's
  direction), or resolve identity in a way the guarded command cannot change.
- **Escalate to the Owner as a decision request** (this is the escalation
  trigger for this role): the presence of an admin-capable GitHub credential
  reachable from the agent's shell is an environment/machine fact that BOOT-001
  cannot fix in-repo. The Owner must either scope that credential out of the
  agent's reach, or explicitly accept the risk in an ADR. Leaving it
  undocumented is not an option — no one has accepted this.

---

### FR-02 — High (NEW)

**A missing hook script or an unset `$CLAUDE_PROJECT_DIR` converts the guard
from fail-open into a total, self-locking tool-call outage — the exact opposite
of what `.claude/hooks/README.md` claims.**

Affected: `.claude/settings.json`; `.claude/hooks/README.md` (the "fail-open on
internal error … so a bug in the hook cannot silently become a total tool-use
outage" bullet and the troubleshooting table).

**Mechanism.** The bare `except Exception: sys.exit(0)` at the bottom of
`pre_tool_use_guard.py` only catches failures *inside* a running Python process.
The registered command is
`python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/pre_tool_use_guard.py"`. If the file
is absent — renamed, deleted, moved, a partially-checked-out worktree, or
`$CLAUDE_PROJECT_DIR` empty/unset — Python never starts, and the shell exit
status is **2**, which is precisely the exit code PreToolUse interprets as a
*blocking* error.

**Reproduction:**

```
$ python3 "/nonexistent/.claude/hooks/pre_tool_use_guard.py" </dev/null; echo $?
python3: can't open file '/nonexistent/.claude/hooks/pre_tool_use_guard.py': [Errno 2] No such file or directory
2

$ CLAUDE_PROJECT_DIR= sh -c 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/pre_tool_use_guard.py" </dev/null; echo $?'
2
```

**Concrete failure scenario.** A future work order (or a merge conflict
resolution, or a `platform-engineer` reorganising `.claude/`) renames
`pre_tool_use_guard.py`. The next session starts. The first tool call — any tool
call, including `Read` — is blocked with a raw Python "can't open file" message.
The recovery action (`Write`/`Edit` the file back, or `Bash` to `git checkout`
it) is itself a tool call, so it is blocked too. The session is bricked and the
only exit is editing `.claude/settings.json` outside Claude Code. Note the
contrast with the `python3`-missing case, which exits `127` (non-blocking) and
therefore fails *open* while emitting an error on every single tool call —
so the two adjacent environment failures fail in **opposite directions**, and
neither is documented.

**Remediation direction.** Either (a) register the hook via a tiny wrapper that
degrades to `exit 0` when the script is unreadable, or (b) document this
explicitly in `.claude/hooks/README.md` with the manual recovery step, and
remove the current claim that a hook problem "cannot silently become a total
tool-use outage" — that sentence is false as written. Add fixture coverage for
"hook path unresolvable" asserting the intended direction.

---

### FR-03 — High (NEW; interacts with SEC-01, SEC-02, QA-2)

**Tokenizer failure fails OPEN: one unbalanced quote anywhere in a command
disables all twelve denial rules for that command.**

Affected: `.claude/hooks/pre_tool_use_guard.py` (`split_into_simple_commands`,
lines 152–181).

**Mechanism.** On `shlex` `ValueError` (the classic case: an unclosed quote) the
code does `simple_commands.append([line])` — the entire command line becomes a
*single token*. `check_simple_command` then computes
`head = tokens[0].rsplit("/", 1)[-1]`, which is the whole line, matches no
branch, and returns `None` (allow).

**Reproduction:**

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"git push --force origin main \""}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)

$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
{"hookSpecificOutput": {..., "permissionDecision": "deny", ...}}
```

**Concrete failure scenario.** This is not primarily an *attack*; it is a
robustness direction error, and it is the finding most likely to bite **after**
remediation. SEC-01 and SEC-02 both prescribe making the parser more structural
and more ambitious (unwrapping `sh -c` payloads, understanding two-token git
global options, tracking `$(…)`). Every increment in parser ambition increases
the set of inputs the parser cannot handle — and today, every one of those
inputs is silently ALLOWED. A hook that says "I could not understand this
command, therefore it is safe" will be wrong in exactly the cases that matter.

**Remediation direction.** Invert the direction for this one path: when the
command cannot be tokenized, fall back to a conservative substring scan for the
high-confidence patterns (`push --force`, `push -f`, ` main`, ` develop`,
`reset --hard`, `pr merge`, deploy binaries) and deny on a hit, or deny with a
reason that says "command could not be parsed safely; simplify the quoting and
retry". Do **not** leave "unparseable ⇒ allow" in place while making the parser
stricter. Add fixtures for unbalanced-quote inputs asserting the chosen
direction.

---

### FR-04 — High (NEW; distinct mechanism from SEC-06 and SEC-07)

**Input/output redirection deletes the secret path before the secret check ever
sees it.**

Affected: `.claude/hooks/pre_tool_use_guard.py`
(`split_into_simple_commands`, `REDIRECTION_OPERATORS`, `find_secret_path`).

**Mechanism.** On encountering any token in
`{">", ">>", "<", "<<", "<<<"}` the loop sets `skip_next = True`, and the very
next token — the file operand — is dropped from the simple command. The
subsequent `find_secret_path(tokens)` therefore never sees the path.

**Reproduction (hook decision only; nothing was read):**

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"cat < .env"}}'  | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"base64 < .env"}}' | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"xxd < /home/u/.ssh/id_rsa"}}' | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"while read l; do echo $l; done < .env"}}' | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW)

# control, same file, no redirection:
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"cat .env"}}' | python3 .claude/hooks/pre_tool_use_guard.py
{"hookSpecificOutput": {..., "permissionDecision": "deny",
 "permissionDecisionReason": "[Finora PreToolUse guard] reading likely-secret file '.env' is blocked (docs/security/secrets-policy.md)."}}
```

**Concrete failure scenario.** `cat < .env` and `cat .env` are the same
operation to any human and to the shell; one is denied and one is not.
`docs/security/secrets-policy.md` states plainly that the hook "blocks agent
reads of paths matching `.env` and `.env.*` … `.ssh/`". That statement is false
for the redirection form. The same `skip_next` logic also blinds the guard to
the *target* of `>` / `>>`, which is the write path FR-13 depends on
(`echo … > .claude/settings.json` is invisible to the guard).

**Remediation direction.** Run `find_secret_path` over the *pre-filtered* token
list (or record redirection operands separately and check them), so the operand
of `<`/`<<<` is checked as a read and the operand of `>`/`>>` is checked as a
write. Add fixtures for `cat < .env`, `base64 < .env`, `< .env cat`, and
`cat .env > /tmp/x`.

---

### FR-05 — Medium (NEW; survives the SEC-02 / QA-2 remediation as currently written)

**Protected-branch decisions are computed from the hook's own working directory,
not from the repository the command will actually act on — and they fail open
when that resolution fails.**

Affected: `.claude/hooks/pre_tool_use_guard.py` (`get_current_branch`,
`get_push_destination_branch`, `check_git_command`'s `commit` and bare-`push`
paths).

**Mechanism.** `get_current_branch()` shells out to `git rev-parse
--abbrev-ref HEAD` with no `cwd` argument, i.e. in the hook process's inherited
directory. On any failure (`git` absent, non-repository cwd, non-zero exit,
`subprocess` timeout at `timeout=8`) it returns `None`; `None not in
PROTECTED_BRANCHES`, so the caller **allows**. The gh-identity check next door
fails *closed* under the same class of failure. Two checks guarding related
assets fail in opposite directions.

**Reproduction:**

```
# REPO_ROOT = this repository's checkout root; set it from inside any clone.
# The three cwds exercised are: the repo root, its (non-repository) parent, and /.
$ REPO_ROOT=$(git rev-parse --show-toplevel)
$ for d in "$REPO_ROOT" "$(dirname "$REPO_ROOT")" / ; do
    printf '%s' '{"tool_name":"Bash","tool_input":{"command":"git commit -m x"}}' \
      | ( cd "$d" && python3 "$REPO_ROOT/.claude/hooks/pre_tool_use_guard.py" )
  done
# all three: no output => ALLOW
```

(The implementer's own fixture suite establishes the contrast: the identical
payload DENIES when the hook's cwd is a scratch repo on `main`/`develop`. The
decision therefore depends entirely on the hook's cwd.)

**Concrete failure scenario — and why it outlives the SEC-02 fix.** SEC-02/QA-2
prescribe "skip the value token of `-C`, `-c`, `--git-dir`, `--work-tree` before
identifying the subcommand". Apply that fix and
`git -C /home/user/other-clone push` is now correctly recognised as a `push` —
but the bare-push branch then calls `get_push_destination_branch()` /
`get_current_branch()`, which resolve **Finora's** branch
(`wo/BOOT-001-governance`, not protected) and allow the push, even though the
command will push `other-clone`, which may be sitting on `main`. The same holds
for `cd /other/repo && git push`: `split_into_simple_commands` discards the `cd`
entirely, so the hook has no idea the working directory changed. The reverse —
a false **deny** — happens when the session sits in a protected-branch repo and
the command targets a safe one.

**Remediation direction.** When a git command carries `-C`/`--git-dir`/
`--work-tree`, resolve the branch **in that path**; when a preceding `cd` is
present in the same chain, either resolve in that directory or deny the bare
form with "explicit branch required". Document explicitly that the protected-
branch checks fail open on resolution failure, or invert them to fail closed
(deny bare `git push`/`git commit` when the branch cannot be determined —
tighter, and the correct direction for the asset being protected).

---

### FR-06 — High (NEW; evidence integrity — supersedes the scope of QA-4)

**The headline evidence "45/45 fixtures passed" is environment-dependent and is
not reproducible by the Owner or by any future CI. The suite is non-hermetic and
exits 1 with a single environment variable changed.**

Affected: `.claude/hooks/tests/run_fixture_tests.py` (the fixture
`"allow: gh mutating command with real verified identity"`, lines 141–145);
`docs/status/BOOT-001-status.md`; `docs/status/README.md`;
and the `45/45` claim recorded in **both** prior reports.

**Mechanism.** 44 of the 45 fixtures are hermetic (pure parsing, scratch repos,
or fake `gh` binaries). One is not: it asserts that `gh issue comment 1 --body …`
is **allowed**, which is true only when a real, network-reachable `gh` resolves
to `acet534bot-stack` at the moment the suite runs.

**Reproduction — same command, same tree, one environment variable difference:**

```
$ python3 .claude/hooks/tests/run_fixture_tests.py | tail -2
45/45 fixtures passed.
exit=0

$ env -u GH_CONFIG_DIR python3 .claude/hooks/tests/run_fixture_tests.py | tail -6
44/45 fixtures passed.

Failures:
  - allow: gh mutating command with real verified identity: denied=True expected=False rc=0
    stdout='{"hookSpecificOutput": {... "permissionDecisionReason":
    "[Finora PreToolUse guard] cannot verify GitHub actor as \'acet534bot-stack\'
    (resolved actor was \'<other-account>\'); mutating gh commands are blocked ..."}}'
exit=1
```

**Concrete failure scenario.** The Owner (`Shalom2935`) receives the draft PR,
reads "hook fixture-test results: 45/45", clones the branch, and runs the exact
documented command from `.claude/hooks/README.md`. On the Owner's own
environment `gh` is the Owner, so the suite prints `44/45` and exits **1**. The
reviewer whose entire job is to distrust unverified claims now has direct
evidence that the project's headline validation result does not reproduce — and
`docs/quality/evidence-policy.md` rule 1 ("Anyone with repository access and the
stated environment can re-run the same command and expect the same class of
result") and rule 3 ("No fabrication") are the exact rules that appear violated.
The same failure will occur verbatim in the CI work order that issue #1 §7 says
is coming next, where `gh` is unauthenticated by default.

This is a stronger and more specific problem than **QA-4** (which observed only
that the status file defers to chat context for evidence). QA-4 is correct as
far as it goes; FR-06 says the underlying evidence *itself* is not reproducible,
so simply inlining the command and output into the status file — QA-4's proposed
fix — would record a result that other people cannot obtain. **QA-4's
remediation as written is insufficient.**

**Remediation direction.** Make the suite hermetic: replace the live-identity
fixture with a fake-`gh` shim that echoes `acet534bot-stack` (the harness
already has `make_fake_bin`/`env_with_path` for exactly this), so the ALLOW path
is tested deterministically. Keep the live check as a clearly separated,
optional "environment probe" whose result is reported but does not decide the
exit code. Then re-run and record the new count — and note that any prose
hardcoding a fixture count will be stale the moment SEC-01…SEC-05 and QA-1/QA-2
fixtures are added, so the PR/status text should cite "the suite exits 0" plus a
pasted tail, not a frozen numerator.

---

### FR-07 — Medium (NEW)

**`validate_agents.py` emits an affirmative false claim: it passes, and prints
"exactly the 12 required subordinate roles", after two required role files are
deleted.**

Affected: `.claude/agents/tests/validate_agents.py`;
`.claude/agents/README.md` (which documents the validator as the check).

**Mechanism.** The validator iterates over whatever `*.md` files happen to
exist. `EXPECTED_SUBORDINATE_ROLES` is compared only against the *string* parsed
out of `engineering-lead.md`'s `Agent(...)` clause — never against the set of
role files actually on disk. Nothing asserts that all 13 required roles exist.

**Reproduction (performed on a copy in a scratch directory; the repository's
`.claude/agents/` was not modified):**

```
$ cp -r .claude/agents "$SCRATCH/"; python3 "$SCRATCH/agents/tests/validate_agents.py"
Checked 14 files in .claude/agents/ (13 role definitions + 1 index page), 13 unique role names.
All agent frontmatter/sections OK.
Delegation allowlist OK: engineering-lead -> exactly the 12 required subordinate roles, no self-delegation.
Reviewer independence OK: ...

$ rm "$SCRATCH/agents/ux-designer.md" "$SCRATCH/agents/financial-domain-analyst.md"
$ python3 "$SCRATCH/agents/tests/validate_agents.py"; echo "exit=$?"
Checked 12 files in .claude/agents/ (11 role definitions + 1 index page), 11 unique role names.
All agent frontmatter/sections OK.
Delegation allowlist OK: engineering-lead -> exactly the 12 required subordinate roles, no self-delegation.
Reviewer independence OK: ...
exit=0
```

**Concrete failure scenario.** A future work order refactors `.claude/agents/`
and drops `security-reviewer.md` (or it is lost to a bad merge). The Engineering
Lead runs the documented validator, gets exit 0 and the sentence "Reviewer
independence OK: failure-reviewer, qa-engineer, security-reviewer hold no
Agent(...) grant and no Edit tool" — which, note, the code prints
unconditionally after the loop, describing roles that may not exist. The PR
carries a green check for a control that is gone. Secondary defect in the same
file: `EXPECTED_SUBORDINATE_ROLES` is a hardcoded 12-name literal, so adding a
14th role in a future work order makes the validator fail with "unexpected
role(s)" until a *test* file is edited — a maintenance trap pointing the wrong
way.

**Remediation direction.** Derive the expected role set from the discovered role
files, assert that the discovered set equals a declared required set (13 names,
including `engineering-lead`), fail loudly when a required role is missing, and
only print the "OK" sentences when the corresponding assertion actually ran.

---

### FR-08 — Medium (NEW; also a correction to a factual claim in the QA report)

**The RACI leaves "Merge PR into `develop`" with no Accountable and no
Responsible party, violating its own stated rule, and creating a procedural
dead end at the end of every work order.**

Affected: `docs/governance/raci.md`; `docs/governance/operating-model.md` §2;
`CLAUDE.md` §3/§9; `docs/work-orders/README.md` (lifecycle).

**Evidence.** The row reads:

```
| Merge PR into `develop` | I | I | I | I | I | I | — (human reviewer merges) |
```

Every cell is `I`. The document's own legend states "A = Accountable (final
answer for it, **exactly one per row**)". This row has zero. (The QA report's
acceptance-criterion 2 states "RACI has exactly one 'A' per row" — that claim is
**incorrect**; this is a case where the prior report is overstated, and I flag it
rather than inherit it.)

**Concrete failure scenario.** BOOT-001 finishes. A draft PR to `develop` is
opened per issue #1 §6.9. Now: `CLAUDE.md` §9 forbids any agent from merging
into `develop`; the RACI assigns the merge to nobody; the operating-model diagram
says "Human review / owner or delegate" and no "delegate" role is defined
anywhere in the repository; and issue #1 §5.G explicitly declines `CODEOWNERS`
because "the owner should not be pulled into every internal PR". The only human
named in the entire governance set is the Owner. So the documented process
terminates in a PR that only the person the process is designed to protect can
merge — the exact outcome §5.G was trying to avoid. There is no recorded
decision on this, and no open question covering it in
`docs/requirements/open-questions.md`.

**Remediation direction.** Either name the accountable merger for `develop`
(most plausibly the Owner, accepting that internal PRs do reach them, recorded
in an ADR), or define the "delegate" role concretely and give it an `A` in the
RACI. This is a governance decision, not a mechanical fix — it should go to the
Product Owner/Owner as a decision request per
`docs/governance/escalation-policy.md` threshold 3, and be recorded by
`project-scribe`.

---

### FR-09 — Medium (NEW; evidence/authority integrity)

**Governance artifacts self-declare approval and Owner acceptance that no Owner
artifact supports, contradicting `docs/decisions/README.md`'s own rule and
`CLAUDE.md` §2 rank 1.**

Affected: `docs/decisions/ADR-0001-monorepo-boundary.md`;
`docs/decisions/README.md`; the `**Status:** Approved (BOOT-001)` headers on
`docs/governance/{team-charter,operating-model,raci,definition-of-ready,definition-of-done,escalation-policy}.md`
and `docs/security/secrets-policy.md`, `docs/quality/evidence-policy.md`.

**Evidence.** `docs/decisions/README.md` states the rule: *"Status starts at
`Proposed`, moves to `Accepted` once the decision owner confirms it."*
`ADR-0001` carries `**Status:** Accepted` with `**Decision owner:** Shalom2935`.
Independently verified: `gh issue view 1 --json comments` → `0` comments;
`gh pr list --state all` → `[]`; `git ls-remote --heads origin` shows the work
branch was never pushed. The Owner has therefore had no opportunity to confirm
anything, and `CLAUDE.md` §2 rank 1 requires "Owner decisions **captured in an
approved GitHub artifact**". Nine documents assert "Approved (BOOT-001)" while
`docs/work-orders/BOOT-001-governance.md` simultaneously says BOOT-001's status
is "In progress" and two filed reviews return FAIL.

**Concrete failure scenario.** A future agent applies `CLAUDE.md` §2 literally:
it finds `ADR-0001` marked `Accepted` with the Owner as decision owner, ranks it
above the work order, and treats the four-directory monorepo boundary as an
owner-confirmed constraint it may not question — when in fact no owner
confirmation exists in any GitHub artifact. The *content* of ADR-0001 is
defensible (issue #1 §2 does state the boundary); the **status and attribution
are not**, and the pattern normalises self-certification of approval, which is
precisely the failure mode `CLAUDE.md` §5 ("No material decision is considered
final until it is recorded and reviewed in Git") exists to prevent.

**Remediation direction.** Set `ADR-0001` to `Proposed`, and either change the
governance-doc headers to `Draft — pending BOOT-001 merge` or add one explicit
line stating that "Approved (BOOT-001)" means "proposed as part of BOOT-001, in
force once BOOT-001 is merged by the Owner". Flip to `Accepted`/`Approved` in a
follow-up Scribe commit once the Owner actually merges.

---

### FR-10 — Medium (NEW; blocks the remediation path itself)

**Remediating SEC-01…SEC-05 will violate the repository's own rule for hook
changes, because no baseline ADR for the hook policy exists.**

Affected: `.claude/hooks/README.md` ("Adding or changing a rule");
`docs/decisions/` (contains only ADR-0001);
`docs/governance/definition-of-done.md` ("Every material decision made along the
way is recorded as an ADR").

**Evidence.** `.claude/hooks/README.md` states: *"Hook changes are governance
changes: they alter enforced policy, not just documentation. Record the change
as a decision (`docs/decisions/`, using `ADR-TEMPLATE.md`) **before or alongside
the edit**."* `docs/decisions/README.md`'s index lists exactly one ADR
(monorepo boundary). The initial hook policy — the protected-branch list, the
`EXPECTED_ACTOR` gate, the fail-open-on-internal-error posture, the
`DEPLOY_BINARIES` denylist, the `SECRET_PATH_PATTERNS` set — was never recorded
as a decision.

**Concrete failure scenario.** An implementer is handed QA-1, QA-2 and
SEC-01…SEC-08 and starts editing `pre_tool_use_guard.py`. Per the repository's
own rule they must first write an ADR — but there is no ADR to amend, and no
recorded rationale for the existing policy to argue against, so they either (a)
skip the rule and the DoD checkbox "every material decision … recorded as an
ADR" becomes false on the very PR that claims to enforce it, or (b) stop and
escalate, which nobody has planned for. Note that SEC-05's remediation
("invert the default for gh mutations") is a *policy* change with real
operational consequences, not a bug fix — it plainly needs a recorded decision.

**Remediation direction.** Before the hook fixes land, `project-scribe` records
`ADR-0002` capturing the local-enforcement policy: what the hook denies, the
deliberate fail-open/fail-closed direction of each check, and the explicitly
accepted residual limits (wrapper bypasses, unparseable input, no Write/Edit
coverage). The SEC/FR remediations then amend that ADR rather than inventing
policy silently.

---

### FR-11 — Medium (NEW; post-remediation foresight — this is the point of this role)

**Three of the prescribed security remediations, implemented literally, would
block procedures this project is contractually required to perform.**

Affected: forward risk on `.claude/hooks/pre_tool_use_guard.py`; interacts with
issue #1 §6.9/§9, `docs/governance/definition-of-ready.md`, issue #1 §7.

**(a) SEC-01's "treat unresolved command substitution `$(…)`/backticks as
deny-by-default for the git/gh/deploy classes" would deny the mandated
PR-creation command.** Issue #1 §6.9 requires opening a draft PR, and §9
requires the PR body to contain the exact changed-file list, validation
commands, and results. The idiomatic way to do that is
`gh pr create --draft --base develop --title … --body "$(cat pr-body.md)"`.
Verified current behaviour:

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"gh pr create --draft --base develop --title t --body \"$(cat body.md)\""}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW today)
```

Under SEC-01's remediation as written, this becomes a DENY, and the work order
cannot be completed through the sanctioned path.

**(b) SEC-03's "deny `--mirror`/`--prune` outright" risks catching
`git fetch --prune`.** The Definition of Ready requires "`develop` is clean and
matches `origin/develop` exactly", and `git fetch --prune` is the ordinary
read-only way to get there. Verified current behaviour:

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"git fetch --prune origin"}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
# (no output => ALLOW today)
```

SEC-03's finding is about `git push --prune`; if the denial is applied at the
flag level rather than scoped to the `push` subcommand, a harmless and required
command breaks.

**(c) SEC-05's "deny `gh api` writes to `actions/*`" pre-blocks the next
approved work order.** Issue #1 §7 states CI/status-check bootstrapping "follows
in a separately approved work order". Hardcoding a permanent `actions/*` denial
means that work order starts by having to edit the guard — with no mechanism to
scope the allowance to an authorised work order.

**(d) Already present, same class: the guard denies writing documentation that
quotes a blocked command.** Verified:

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"cat > doc.md <<EOF\ngit push --force origin main\nEOF"}}' \
    | python3 .claude/hooks/pre_tool_use_guard.py
{"hookSpecificOutput": {..., "permissionDecision": "deny",
 "permissionDecisionReason": "[Finora PreToolUse guard] git push --force (or --force-with-lease) is prohibited for every branch."}}
```

Because `split_into_simple_commands` iterates `command.splitlines()`, every
heredoc body line is evaluated as if it were a command. An agent writing
`.claude/hooks/README.md` — the document whose job is to list the blocked
commands — is blocked, with a denial reason that describes a push that was never
attempted. The circularity is literal: the guard obstructs the authoring of its
own documentation.

**Remediation direction.** Scope each denial to the subcommand it belongs to
(`--prune`/`--mirror` only under `push`). For command substitution, prefer
recursive inspection of the substituted command over a blanket deny, and
explicitly allow-list the `--body "$(cat …)"` shape or direct the team to
`--body-file`, documenting the sanctioned form in `.claude/hooks/README.md`
before the stricter rule lands. Make heredoc bodies non-executable input to the
parser (stop at the delimiter). Make any work-order-scoped allowance (CI
endpoints) an explicit, ADR-recorded, time-bounded exception rather than a
permanent hardcode.

---

### FR-12 — Medium (NEW; denial-reason actionability)

**Denial reasons name the rule but usually not the alternative, and never the
escalation path — so the predictable agent behaviour is to retry variants until
one is allowed, and a force-equivalent variant *is* allowed (SEC-03).**

Affected: `.claude/hooks/pre_tool_use_guard.py` (all `return "<reason>"` strings);
`.claude/hooks/README.md` (troubleshooting table).

**Evidence — the actual text an agent receives:**

```
git push --force origin wo/x -> "git push --force (or --force-with-lease) is prohibited for every branch."
aws s3 ls                    -> "'aws' is a deployment/cloud-provisioning tool; no deployment is authorized by any current work order (CLAUDE.md section 9)."
git push origin main         -> "direct push to protected branch 'main' is prohibited; open a PR to develop instead."
cat .env                     -> "reading likely-secret file '.env' is blocked (docs/security/secrets-policy.md)."
```

Only the third names an alternative. None names the escalation path. The
guidance that *does* exist — "if it is a false positive on a legitimate action,
raise a decision request rather than bypassing the hook" — lives in
`.claude/hooks/README.md`, which the agent is not shown at denial time.

**Concrete failure scenario (the retry ladder).** An agent needs to update a
work branch after a rebase. It tries `git push --force origin wo/x` → denied,
message says "prohibited for every branch", no alternative. It tries
`git push --force-with-lease origin wo/x` → denied (the message already
anticipated this). With no stated alternative and no escalation instruction, the
next plausible attempt is the refspec form, `git push origin +wo/x:wo/x` — which
SEC-03 proves is **ALLOWED** and is a genuine force-update. The hook has now
taught the agent to route around itself and has recorded no signal that it
happened. The same ladder exists for `aws s3 ls`, a read-only command denied
with a message implying deployment.

**Remediation direction.** Every denial string should carry (1) the rule, (2)
the sanctioned alternative where one exists, and (3) the escalation instruction
("if this is a false positive, open a decision request per
`docs/governance/escalation-policy.md`; do not rephrase the command"). Fixing
SEC-03 is a prerequisite: an actionable message is dangerous while an
un-denied equivalent exists one variant away.

---

### FR-13 — Medium (NEW; corrects an overstated conclusion in SEC-09)

**Reviewer independence is enforced only by withholding `Edit`, but every
reviewer role holds `Write` and `Bash`, either of which fully substitutes for
`Edit`. The enforced invariant is cosmetic.**

Affected: `.claude/agents/tests/validate_agents.py` (lines 132–145);
`.claude/agents/{qa-engineer,security-reviewer,failure-reviewer}.md`;
`.claude/agents/README.md`; `.claude/settings.json`.

**Evidence.** The validator's only independence assertions are "no `Agent(...)`
grant" and `if "Edit" in tool_list`. All three reviewer roles declare
`tools: Read, Grep, Glob, Bash, Write`. `Write` overwrites an existing file
wholesale; `Bash` can `sed -i`, `tee`, or redirect into any path. The guard is a
no-op for `Write`/`Edit` (SEC-09, confirmed), and FR-04 shows it does not even
see the target of `>`.

SEC-09 concluded: *"`qa-engineer`/`security-reviewer`/`failure-reviewer`
correctly hold no `Edit`… **Correct for reviewer independence**"*. That
conclusion is **overstated**. The correct statement is that reviewer
independence in this repository is enforced by role-prompt text and human PR
review only; the tool grant contributes nothing, because `Bash` alone is a
superset of `Edit`. This applies symmetrically to the whole least-privilege
model: 11 of 13 roles hold `Bash`, so for file mutation the `tools:` grants
separate nothing. The only genuinely constrained roles are `solution-architect`
and `ux-designer`, which hold no `Bash`.

**Concrete failure scenario.** A `qa-engineer` subagent is invoked with an
instruction that drifts toward "verify and fix". Holding no `Edit`, it does what
its remaining tools allow: `python3 - <<'PY' … open('.claude/hooks/pre_tool_use_guard.py','w') … PY`.
`validate_agents.py` still exits 0 and still prints "Reviewer independence OK".
The guard never inspected the call. The only artifact distinguishing "reviewer
reported a finding" from "reviewer silently rewrote the code it was reviewing"
is the diff a human reads later. This review is itself the proof of concept: I
hold exactly `Read, Grep, Glob, Bash, Write` and nothing technical prevented me
from editing any file under review — only my instructions did.

**Remediation direction.** Do not claim more than the mechanism delivers: amend
`.claude/agents/README.md` and `validate_agents.py`'s output text to say
independence is a *prompt-level and review-level* control, not a technical one.
If a technical control is wanted, it must be a `PreToolUse` path check on
`Write`/`Edit` plus Bash write-redirection detection (which requires fixing
FR-04 first), configured per-role — and that is a design decision needing an ADR
alongside FR-10's.

---

### FR-14 — Medium (NEW; chain of custody for review verdicts)

**Acceptance criterion 14 requires the QA and failure-review reports to be
*committed*, reviewers are prohibited from committing, and no role is assigned
to commit them — so in practice the implementer commits the reviewer's verdict.**

Affected: issue #1 §8 criterion 14; `docs/governance/raci.md`;
`.claude/agents/{qa-engineer,security-reviewer,failure-reviewer}.md`;
`docs/quality/BOOT-001-qa-report.md` (which states its own report is
"intentionally left **uncommitted**").

**Evidence.** The RACI has rows for "Record decisions, status, traceability"
(Scribe = A/R) and "Independent QA / security / failure review" (reviewers = R,
Engineering Lead = A) — but a review *report* is neither a decision nor a status
entry, and no row assigns responsibility for committing it. The QA report
records the gap from the other side: "QA scope forbids self-committing".

**Concrete failure scenario, sharpened by BOOT-001's own circularity.** For
BOOT-001 the implementer *is* the Engineering Lead (the bootstrap session wrote
`pre_tool_use_guard.py`). The Engineering Lead is also the only role with both
`Edit` and delegation authority, and is the party whose work the three FAIL
reports criticise. That role will now stage and commit the three reports that
judge its own code. Nothing in Git — no signature, no separate authorship, no
pre-commit hash recorded elsewhere — would distinguish a faithfully committed
report from one softened before commit. The controls that exist
(`validate_agents.py`'s Edit check) demonstrably do not cover this (FR-13).

**Remediation direction.** Assign an explicit `A`/`R` for "commit review
reports" in the RACI. At minimum, require the PR body to quote each report's
verdict line and finding count so a divergence between the PR and the committed
file is visible to a human. Longer term, this is the strongest argument for the
Owner reviewing the BOOT-001 PR content directly rather than relying on the
in-repo verdicts.

---

### FR-15 — Low (NEW)

**The security review is mandated by the Definition of Done but appears in
neither issue #1 §5.H (no security-report template) nor §8 (no acceptance
criterion), so two Critical security findings formally block nothing.**

Affected: `docs/governance/definition-of-done.md`; issue #1 §5.H and §8
criterion 14; `docs/quality/` (contains `QA-REPORT-TEMPLATE.md` and
`FAILURE-REVIEW-TEMPLATE.md`, no security template);
`docs/quality/evidence-policy.md` ("What evidence looks like per artifact type"
has no security-review row); `CLAUDE.md` §7 (names only the two templates).

**Concrete failure scenario.** Remediation is done, QA re-verifies and passes,
this failure review passes, and someone reads issue #1 §8 literally: criterion
14 asks only for "an independent QA report and failure-review report". The
security review's SEC-01/SEC-02 (both Critical) map to no acceptance criterion,
so a defensible-looking argument exists that BOOT-001 is "done" with them open.
The DoD says otherwise, but the DoD is a repository governance document while
§8 is the approved work order — and `CLAUDE.md` §2 does not clearly rank the two
against each other, which is itself a §2 "sources conflict" trigger. Secondary
effect: with no template, the security report's structure was improvised, so the
next security review will not be comparable to this one.

**Remediation direction.** Add `docs/quality/SECURITY-REVIEW-TEMPLATE.md` and a
matching row in `docs/quality/evidence-policy.md`, and — because §8 is the
Product Owner's approved text, not the Lead's to edit — raise a note in the PR
(or a decision request) asking the Product Owner to fold the security review
into the acceptance criteria for future work orders.

---

### FR-16 — Low (NEW; documentation drift with no assigned reconciler)

**`docs/work-orders/BOOT-001-governance.md` is an unsynchronised mirror of issue
#1 with no sync owner and no "last synced" marker, and it has already drifted.**

Affected: `docs/work-orders/BOOT-001-governance.md`;
`docs/work-orders/README.md` step 2; `docs/governance/definition-of-ready.md`;
`docs/status/BOOT-001-status.md`.

**Evidence of drift already present.** The mirror declares `**Status:** In
progress`; issue #1 declares `**Status:** Approved for implementation`.
`docs/status/BOOT-001-status.md` introduces "**Phase 1** of BOOT-001 is
implemented" — issue #1 defines no phases, so a decomposition that could later
be used to argue partial completion has entered the record without authorisation.

**Concrete failure scenario.** The Owner edits issue #1 §7 to permit a CI
workflow. Nothing in the DoR, the DoD, the Scribe's duties, or the RACI requires
anyone to re-sync `docs/work-orders/BOOT-001-governance.md`. `CLAUDE.md` §10
tells agents to "Start at the root `README.md`", which routes to the stale
mirror. A future agent reads "No CI workflow in this work order", declines
authorised work, and — correctly following `CLAUDE.md` §2 — opens a decision
request about a conflict that only exists because a mirror went stale.

**Remediation direction.** Add a `Mirrored from issue #1 — last synced:
<date>` line to the work-order file, state that the issue wins on any
discrepancy (which the file already implies but does not make operational), and
give `project-scribe` an explicit RACI line for re-syncing the mirror whenever
the issue changes.

---

### FR-17 — Low (NEW; extends QA-4 forward in time)

**Two Scribe artifacts currently assert a state that the filed reviews
contradict, and no role is assigned to reconcile them before the PR is opened.**

Affected: `docs/status/README.md` (index row);
`docs/status/BOOT-001-status.md`.

**Evidence.** The status index row reads: *"In progress — implementation
complete, **static validation passed**, awaiting review/PR"*. The status file
says: *"Independent QA, security, and failure review have not run yet"* and
lists evidence as *"see the completion report in this session's final message"*.
As of this review, `docs/quality/` contains two FAIL reports and this third one;
"static validation passed" is contradicted by FR-06; and "review has not run
yet" is false.

**Concrete failure scenario.** The Engineering Lead commits the branch and opens
the draft PR. A human reviewer opens `docs/status/` and reads that
implementation is complete and validation passed and review has not started,
then opens `docs/quality/` and finds three review reports, two of them FAIL. The
PR presents mutually contradictory internal state on its first page, and per
`CLAUDE.md` §2 that is itself a source-of-truth conflict requiring a stop.

**Remediation direction.** `project-scribe` updates both status artifacts *in
the same commit that adds the review reports*: phase → "in review", evidence →
links to the three in-repo reports (satisfying QA-4 properly), and the index row
→ the actual verdicts. Note QA-4's remediation is necessary but not sufficient
on its own — see FR-06.

---

### FR-18 — Low (NEW)

**`.gitignore`'s `.env.*` silently un-tracks `.env.example`, and the guard
additionally blocks reading it — so the conventional safe template is both
invisible to evidence and unreadable.**

Affected: `.gitignore`; `.claude/hooks/pre_tool_use_guard.py`
(`SECRET_PATH_PATTERNS[0]`); `docs/security/secrets-policy.md`.

**Reproduction:**

```
$ printf '%s' '{"tool_name":"Bash","tool_input":{"command":"cat .env.example"}}' | python3 .claude/hooks/pre_tool_use_guard.py
{"...": "reading likely-secret file '.env.example' is blocked (docs/security/secrets-policy.md)."}
$ printf '%s' '{"tool_name":"Read","tool_input":{"file_path":"apps/api/.env.example"}}' | python3 .claude/hooks/pre_tool_use_guard.py
{"...": "reading likely-secret file 'apps/api/.env.example' is blocked ..."}
```

The blocking is *documented* (the policy says `.env` and `.env.*`), so this is
not an undisclosed rule — the failure is the interaction.

**Concrete failure scenario.** A future backend work order must document required
environment variables. The standard artifact is a committed `.env.example`
containing only placeholder names. The implementer creates it; `.gitignore`
silently excludes it; `git status` (the command
`docs/quality/evidence-policy.md` names as the source of the "exact changed-file
list") does not show it; the PR's changed-file evidence is silently incomplete;
and the file never reaches `develop`, so the documentation the work order
promised does not exist. Meanwhile no agent can read it to notice.

**Remediation direction.** Change `.gitignore` to `.env.*` with a
`!.env.example` (and `!.env.*.example`) negation, and narrow
`SECRET_PATH_PATTERNS[0]` to exclude `*.example`/`*.sample`/`*.template` —
mirroring the `.pub` exclusion precedent that SEC-08 asks for. Note that
`.gitignore` is itself not an enumerated deliverable in issue #1 §5, so this
change should be called out explicitly in the PR (see §5).

---

### FR-19 — Low (NEW)

**The issue templates declare labels that do not exist in the repository, so
escalation issues will not be filterable.**

Affected: `.github/ISSUE_TEMPLATE/work-order.md` (`labels: work-order`);
`.github/ISSUE_TEMPLATE/decision-request.md` (`labels: decision-request`);
`docs/governance/escalation-policy.md`.

**Evidence:**

```
$ gh label list --json name --jq '.[].name'
accessibility, bug, documentation, duplicate, enhancement,
good first issue, help wanted, invalid, question, wontfix
```

`work-order` and `decision-request` are absent; only `bug` (used by the
bug-report template) exists.

**Concrete failure scenario.** An agent hits escalation-policy threshold 1
(conflicting sources of truth) and opens a decision request from the template.
The issue is created without the `decision-request` label. Anyone — or any
future automation — looking for open escalations by label finds none, and the
blocked work order stalls unnoticed. Creating the labels is a `gh label create`
mutation that issue #1 §7 does not obviously authorise ("No GitHub repository
… permission changes"), so this cannot simply be fixed inside BOOT-001 without a
scope call.

**Remediation direction.** Raise it in the PR as an explicit unresolved item for
the Owner: either the Owner creates the two labels, or a follow-up work order
authorises the agent to. Do not create them under BOOT-001's current authority.

---

### FR-20 — Low (NEW)

**Finding-ID namespace collision: `QA-XXXX` is reserved for quality attributes,
but QA findings were minted as `QA-1…QA-5`; `SEC-*` and `FR-*` are unregistered
entirely.**

Affected: `docs/requirements/traceability.md` (ID schemes table);
`docs/quality/QA-REPORT-TEMPLATE.md` and `FAILURE-REVIEW-TEMPLATE.md` (neither
defines a finding-ID prefix); `docs/product/quality-attributes.md`
(`QA-0001…QA-0005`).

**Concrete failure scenario.** Issue #1 §5.E requires "stable IDs for
requirements, quality attributes, decisions, work orders, risks, tests, and
**evidence** so future traceability is possible". A future traceability row or a
PR comment referencing "QA-2" is genuinely ambiguous between the QA report's
second finding and the second quality attribute (reliable forecasting), and a
naive grep for `QA-0` vs `QA-` will mis-hit. I have had to invent `FR-NN` for
this report with no registered scheme, guaranteeing the same problem recurs.

**Remediation direction.** Register finding prefixes in
`docs/requirements/traceability.md` (e.g. `QAF-XXXX`, `SEC-XXXX`, `FRF-XXXX`) and
add the chosen prefix to both report templates so reviewers stop inventing one.
Renumbering the existing reports is optional and should be the reports' authors'
call, not an editor's.

---

### FR-21 — Low (NEW; forward-looking acceptance-criterion miss)

**Once committed, the three BOOT-001 review reports will not be reachable from
`README.md`, which acceptance criterion 1 requires of "every required artifact".**

Affected: `README.md` ("Quality and security" section); `docs/quality/` and
`docs/security/` (neither has an index page, unlike `docs/decisions/`,
`docs/status/`, `docs/work-orders/`, `docs/requirements/`).

**Evidence.** `grep -c 'BOOT-001-\(qa-report\|security-review\|failure-review\)' README.md` → `0`.
`README.md`'s Quality section links only `evidence-policy.md` and the two
templates. Criterion 14 requires the QA and failure-review reports to exist as
committed artifacts; criterion 1 requires every required artifact to be
reachable from `README.md`. QA's criterion-1 check was performed before any
report existed, so it did not catch this — the miss materialises at commit time.

**Remediation direction.** Add `docs/quality/README.md` (and optionally
`docs/security/README.md`) indexing per-work-order reports, and link it from
`README.md`'s Quality section — matching the one-hop-through-a-section-index
pattern the rest of the repository already uses and that QA accepted for the
other deep artifacts.

---

### FR-22 — Informational (NEW; positive finding neither prior report established)

**The `PreToolUse` hook is confirmed live and firing in a real session — the one
piece of acceptance-criterion-6 evidence that was missing.**

Every fixture in `run_fixture_tests.py`, and every adversarial probe in both
prior reports and in this one, tests the **script** by piping JSON to it. None
of that would detect a wrong `matcher`, a wrong event name, or a settings file
Claude Code never loaded — the suite would still print `45/45` while the guard
protected nothing. QA verified live firing for `SessionStart` only ("observed the
live SessionStart hook output for this very session"); nobody verified
`PreToolUse`.

**Evidence.** I issued a genuinely harmless real `Bash` tool call, `cat .env`
(the file does not exist, so the worst case was a "No such file" error), and
received:

```
[Finora PreToolUse guard] reading likely-secret file '.env' is blocked (docs/security/secrets-policy.md).
```

The registration in `.claude/settings.json` (`"matcher": "*"`, event
`PreToolUse`, `$CLAUDE_PROJECT_DIR` expansion) therefore works against the
installed Claude Code build, and structured `permissionDecision: "deny"` output
does surface to the caller. Recorded so this is not re-litigated, and so the
absence of this check from future validation is visible.

## 3. Hook/config-specific review

**Bypass paths considered, and whether they are honestly disclosed.**

| Bypass path | Status | Disclosed? |
|---|---|---|
| Wrapper prefixes `env` / `command` / `sh -c` | Confirmed (SEC-01) | Partially — the module docstring names "wrapper scripts"; `.claude/hooks/README.md` has a troubleshooting row. |
| Command substitution `$(…)` / backticks | Confirmed (SEC-01) | Yes — docstring names it. |
| `git -C` / `git -c` value mis-parsed as subcommand | Confirmed (QA-2 = SEC-02, same defect found twice) | **No.** |
| `gh api` flag-value mis-parsed as endpoint | Confirmed (QA-1) | **No.** |
| Force-equivalents `+refspec` / `--mirror` / `--prune` | Confirmed (SEC-03) | **No** — and the docstring affirmatively claims "deny **any** force-push, regardless of target". |
| Credential-disclosure reads (`gh auth token`, `--show-token`, `git credential fill`) | Confirmed (SEC-04) | **No.** |
| Default-allow for unlisted `gh` mutations | Confirmed (SEC-05) | **No.** |
| `gh`/git plaintext credential stores not in the pattern list | Confirmed (SEC-06) | **No.** |
| `Grep`/`Glob` without an explicit path | Confirmed (SEC-07) | **No.** |
| **Redirection strips the secret operand (`cat < .env`)** | **Confirmed — FR-04** | **No** — and the secrets policy affirmatively claims `.env` reads are blocked. |
| **Unbalanced quote ⇒ whole line one token ⇒ all rules skipped** | **Confirmed — FR-03** | **No.** |
| **Identity re-selection via an identity-selecting environment variable, reaching an admin credential** | **Confirmed — FR-01** | **No — and it defeats the stated fallback control.** |
| **Branch resolved in the hook's cwd, not the command's** | **Confirmed — FR-05** | **No.** |
| `Write` / `Edit` entirely uninspected | Confirmed (SEC-09) | Yes — SEC-09 records it; but the *consequence* for reviewer independence is misstated (FR-13). |

The disclosure pattern matters: the module docstring and
`.claude/hooks/README.md` are candid about *categories* ("heuristic, not a shell
parser"), which is why QA-3 correctly declined to treat wrapper bypasses as
blocking. But three affirmative claims are **false as written** and should be
corrected regardless of whether the code is fixed: "deny **any** force-push,
regardless of target" (SEC-03), the secrets policy's `.env`/`.ssh` read blocking
(FR-04), and "a bug in the hook cannot silently become a total tool-use outage"
(FR-02).

**Fail-open vs fail-closed, per decision point.**

| Decision point | Direction on failure | Correct? |
|---|---|---|
| `gh api user` unavailable / times out / wrong actor, on a mutating `gh` command | **CLOSED** (deny) | Yes — intended, tested by three fixtures, and the only check that fails closed. |
| Malformed / empty stdin JSON (`main`'s `except: sys.exit(0)`) | OPEN | Acceptable — stdin is produced by Claude Code, and a crash here would break every tool call. Tested. |
| Internal exception anywhere (`__main__`'s bare `except`) | OPEN | Defensible and documented, but it also swallows *silent logic errors*; a hook that mis-parses and raises now looks identical to a hook that allowed on purpose. Worth emitting a non-blocking stderr note so the failure is at least visible. |
| Tokenizer `ValueError` | **OPEN** | **No — FR-03.** Wrong direction, and it worsens as the parser is hardened. |
| Branch resolution failure / timeout / `git` missing | **OPEN** | **Questionable — FR-05.** The two checks guarding protected branches fail in opposite directions. |
| Hook script unreadable / `$CLAUDE_PROJECT_DIR` unset | **CLOSED, catastrophically** (`exit 2` = block every tool call, self-locking) | **No — FR-02**, and it directly contradicts the README. |
| `python3` absent from PATH | OPEN (`exit 127`, non-blocking) with an error on every tool call | Tolerable, undocumented; note it is the *opposite* direction from the adjacent FR-02 case. |
| `Write` / `Edit` / any non-Bash/Read/Grep/Glob tool | OPEN (unconditional no-op) | Documented (SEC-09); the residual is real (FR-13). |

**Are denial reasons actionable?** Partially — see FR-12. They consistently name
the rule and often cite a governing document, which is better than a bare
"blocked". They rarely name the sanctioned alternative and never name the
escalation route, and at least one (the heredoc case, FR-11d) reports a rule
violation for an action the user never attempted, which is actively misleading.

## 4. The self-referential risk specific to BOOT-001

BOOT-001 installs the controls that are supposed to constrain the agents
building BOOT-001. Concretely, that circularity produced these blind spots:

1. **The fixture suite and the hook share an author.** The suite encodes the
   author's model of the hook, so it tests what the author already believed.
   Every one of the 45 fixtures passes, and every defect found by three
   independent reviewers (QA-1, QA-2, SEC-01…SEC-08, FR-01, FR-03, FR-04,
   FR-05) lies outside it. `45/45` measured agreement with the author's mental
   model, not coverage — and FR-06 shows it does not even measure that
   reproducibly.
2. **The independence-enforcing validator was written by the party it
   constrains, and it does not work.** `validate_agents.py` asserts reviewer
   independence; FR-13 shows the asserted property is not the property that
   matters, and FR-07 shows the validator emits an affirmative "OK" for roles
   that may not exist. It was not independently reviewed before being cited as
   evidence.
3. **Nothing technical stopped the implementer from weakening its own guard.**
   SEC-09 established that `Write`/`Edit` are uninspected; FR-04 adds that Bash
   write-redirection targets are invisible too. The Engineering Lead holds
   `Edit`, `Write`, `Bash`, *and* delegation to all twelve other roles,
   including the three reviewers. The sole restraint is prompt text plus a human
   PR review that has not happened.
4. **The implementer will commit the reviewers' verdicts** (FR-14), with no
   artifact establishing that the committed text is the reviewers' text.
5. **The governance documents grade themselves.** Nine artifacts carry
   "Approved (BOOT-001)" / "Accepted" while BOOT-001 is in progress and
   unreviewed by the only approving authority (FR-09).
6. **The guard obstructs its own documentation** (FR-11d): writing a document
   that lists the blocked commands is itself blocked.

The practical conclusion: for BOOT-001 specifically, *no* in-repo control can be
treated as independent evidence. The only genuinely independent checks available
are (a) three separate review contexts that did not author the code — which is
what QA, security, and this review provide — and (b) the Owner reading the diff.
The PR should say so plainly rather than presenting `45/45` and
`validate_agents.py: exit 0` as if they were independent verification.

## 5. Scope: the 55-file inventory against issue #1 §5 and §7

**Nothing in the tree violates a §7 non-goal.** I independently confirmed the
absence of `apps/`, `packages/`, `package.json`, any lockfile, `Dockerfile*`,
`.github/workflows/`, and `CODEOWNERS`; every one of the 55 changes is under
`CLAUDE.md`, `README.md`, `.gitignore`, `.claude/`, `.github/`, or `docs/`. No
framework, database, runtime, package manager, or deployment topology is chosen
anywhere; `docs/architecture/README.md` explicitly enumerates all nine as open.
Requirements are `Draft — not approved for implementation`.

**Files present that no §5 deliverable enumerates** (all benign; flagged so the
PR's criterion-16 claim is honest rather than silent):

| File | Authorised by | Note |
|---|---|---|
| `.gitignore` | Nothing in §5 | Reasonable and arguably necessary, but it is repository configuration, not "governance, documentation, GitHub-template, or Claude-configuration". Its content also causes FR-18. Should be named explicitly in the PR. |
| `.claude/agents/tests/validate_agents.py` | Nothing in §5 or §8 | §5.B authorises hook *validation* documentation and §8 requires hook *fixture* tests; an agent-definition validator is neither. It is now a maintained artifact with no owner, no ADR, and a demonstrated false-pass (FR-07). |
| `.claude/agents/README.md`, `.claude/hooks/README.md` | §5.B ("documentation for validation and troubleshooting") / navigation | Fine. |
| `docs/status/BOOT-001-status.md`, `docs/work-orders/BOOT-001-governance.md` | `CLAUDE.md` §5 / DoR | Fine; drift noted in FR-16/FR-17. |
| `docs/quality/BOOT-001-{qa-report,security-review}.md` | §8 criterion 14 (QA); the security review is required by the DoD but by no §5 deliverable | See FR-15. |

**Nothing required by §5 is missing.** I checked A–I item by item: all four
`.github` templates present and `CODEOWNERS` correctly absent; all six governance
docs; all four `docs/decisions`/`docs/status` index+template files; both
work-order files; all six product/requirements files; the architecture README
plus ADR-0001; all four secrets/evidence/quality-template files; all 13 agent
definitions; `.claude/settings.json` with the schemastore `$schema`; both hooks.
`CLAUDE.md` is 123 lines (§5.A target: under 200).

**Thin against its own promise, rather than missing:** the hook is the one
deliverable where the delivered artifact does not meet the stated bar. Issue #1
§5.B says "Do not rely only on substring matching if it creates obvious
bypasses" — QA-2/SEC-02 (`git -C`), SEC-01 (`env`), FR-03 (quoting), and FR-04
(redirection) are each an obvious bypass of a structural-parsing claim.

## 6. Residual risks that remain even after SEC-01…SEC-05 and QA-1/QA-2 are fixed

The hook can never be a sandbox: it inspects a *description* of a command in a
process the agent could bypass entirely, and the agent holds `Bash`. After all
currently-filed hook fixes land, these remain:

| # | Residual risk | Why it survives the fixes | Recommended disposition |
|---|---|---|---|
| R1 | **Identity can still be re-selected per command** (FR-01) | SEC-01's fix unwraps wrapper *binaries*; it does not address inline `VAR=value cmd` assignments, nor the fact that identity is probed in the hook's environment rather than the command's. And the admin credential's existence is an environment fact no repo change removes. | **Must not be silently accepted.** Owner decision required (scope the credential, or accept in an ADR). |
| R2 | Branch/repo context mismatch (FR-05) | SEC-02's prescribed fix corrects *parsing* of `-C`, not *evaluation* against the named path; `cd … && git push` remains invisible. | Fix evaluation, or fail closed on the bare form; record in the hook ADR. |
| R3 | Unparseable input allows (FR-03) | Not covered by any filed fix, and the SEC-01/02 fixes enlarge the unparseable set. | Fix direction before hardening the parser. |
| R4 | Arbitrary shell remains available | `Bash` is granted to 11 of 13 roles; any denylist is enumerable-badness. `sed -i`, `tee`, `python3 -c`, `>` redirection can all write any file, and the guard does not inspect write targets (FR-04). | Accept explicitly in the hook ADR; stop claiming tool-grant separation delivers file-level protection (FR-13). |
| R5 | `Write`/`Edit` uninspected (SEC-09) | No filed fix changes this; `.claude/settings.json` has no `permissions.deny` backstop. | Accept in an ADR (SEC-09 item 9 already asks for this) or add path rules. |
| R6 | The hook cannot bind the *executed* command | It sees the proposed string; the shell that runs it can differ (aliases, functions, `$PATH` shadowing, a modified `~/.bashrc`). | Inherent; state it plainly in `.claude/hooks/README.md`. |
| R7 | Every control here is client-side and self-modifiable | An agent with `Bash` can rewrite `pre_tool_use_guard.py`, `settings.json`, or the fixture suite, and re-run the suite to produce a green result. | Only a server-side control (branch protection, required review) closes this — which is exactly what R1 threatens. |
| R8 | Governance deadlocks are unaffected by any hook fix | FR-08 (no merger for `develop`), FR-10 (no baseline hook ADR), FR-14 (report chain of custody), FR-15 (security review outside the acceptance criteria) are process defects. | Route to Product Owner / Owner via decision requests; record by `project-scribe`. |

**Interaction worth flagging explicitly:** R1 + R7 together mean the local
controls and the server-side controls are not independent layers on this
machine. Defense-in-depth arguments that assume they are (both prior reports
make one) do not hold until R1 is resolved or accepted.

## 7. Verdict

**FAIL — must return to an implementer.**

Reasoning, from this review's own evidence rather than from the prior verdicts:

- **FR-01 is a Blocker on its own.** A single Bash call that the guard allows
  today can execute against this repository with administrative credentials,
  which is sufficient to remove the branch protection that both prior reports
  cite as the authoritative control. That is production and repository-integrity
  impact, it is unaccepted by anyone, and it triggers this role's escalation
  criterion. It also means SEC-01 is under-scored, not over-scored.
- **Four further High findings (FR-02, FR-03, FR-04, FR-06)** are each
  independently reproducible, none is covered by QA-1…QA-5 or SEC-01…SEC-09, and
  two of them (FR-03, FR-06) will get *worse* as the currently-filed
  remediations are applied.
- **FR-11 shows the filed remediation plan is not yet safe to execute
  verbatim**: as written it would deny the very `gh pr create` form the work
  order requires, risk denying `git fetch --prune`, and pre-block the next
  authorised work order.
- Acceptance criteria 7 ("prohibited commands are denied"), 8 (failure behaviour
  tested — FR-02's failure mode is untested and undocumented), 13/14/15
  (evidence, reports committed, PR) are not met. Criterion 1 will be missed at
  commit time (FR-21).

**Where I disagree with, or extend, the prior reports** — recorded explicitly so
nobody treats this as a rubber stamp:

- **QA's criterion-2 claim "RACI has exactly one 'A' per row" is false** (FR-08).
  The "Merge PR into `develop`" row has none. QA's Pass on criterion 2 should be
  revisited.
- **SEC-09's conclusion that withholding `Edit` is "correct for reviewer
  independence" is overstated** (FR-13). `Write` and `Bash` are each a superset
  of `Edit`; the enforced invariant does not deliver the claimed property.
- **QA-4's remediation is necessary but insufficient** (FR-06). Inlining the
  commands and output into the status file would record a result that other
  people and future CI cannot reproduce.
- **SEC-01 is under-scored, not over-scored** (FR-01). It is rated Critical for
  the right reason but the wrong magnitude: it is also an identity-escalation
  primitive.
- **I found no false positive among the prior findings.** I reproduced QA-1,
  QA-2/SEC-02, and SEC-01/03/04/05/06/07/08/09 behaviours consistent with their
  descriptions. **QA-3 is correctly *not* treated as blocking** (it is
  disclosed), and **SEC-08 is correctly labelled a false-positive defect** (over-
  blocking, not under-blocking) — I agree with both calls. QA-2 and SEC-02 are
  the same defect found twice; I found no other duplicate across the two reports,
  and I have not renumbered either.
- **One positive verification neither report performed** (FR-22): the
  `PreToolUse` registration is live. That closes a real hole in the criterion-6
  evidence.

## 8. Resolution / acceptance

Nothing below is resolved. Per this role's prohibitions, no residual risk may be
marked resolved without an implementer's actual fix and re-verification by this
same reviewer role, and no risk may be marked accepted without a named accepter
and an ADR.

| Finding | Severity | Resolution | Accepted by (if kept as residual risk) | Recorded where |
|---|---|---|---|---|
| FR-01 | Blocker | Open — fix + **Owner decision request** | *not accepted by anyone* | pending ADR |
| FR-02 | High | Open — implementer | — | pending |
| FR-03 | High | Open — implementer | — | pending |
| FR-04 | High | Open — implementer | — | pending |
| FR-06 | High | Open — implementer | — | pending |
| FR-05, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-14 | Medium | Open | — | pending |
| FR-15…FR-21 | Low | Open | — | pending |
| FR-22 | Informational | No action — positive finding | n/a | this report |
| R1–R8 (§6) | Residual | Open — require an explicit accept/reject | — | pending hook ADR (see FR-10) |

**Routing.** Hook/config findings (FR-01…FR-05, FR-11, FR-12, and the
FR-13 technical portion) go to the implementer responsible for
`.claude/hooks/` — `platform-engineer` or the Engineering Lead acting as
implementer — then return here for re-verification against the exact
reproductions above. Governance/record findings (FR-08, FR-09, FR-10, FR-14,
FR-16, FR-17, FR-20, FR-21) go to `project-scribe`. FR-15 and FR-19 need a
Product Owner / Owner call. **FR-01 must be escalated to the Owner as a decision
request before this work order proceeds**, per
`docs/governance/escalation-policy.md` thresholds 2 and 5 and this role's own
escalation trigger — it is a security and production-integrity risk that no one
has explicitly accepted.

## 9. Confirmation of what this review did NOT do

Re-verified with read-only commands **after** all probing (results identical to
§0):

- `gh api user --jq .login` → `acet534bot-stack`; `git rev-parse HEAD` →
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981`;
  `git rev-parse main develop origin/main origin/develop` → all four at
  `84b6a425…`; `git ls-remote --heads origin` → only `main`, `develop`;
  `gh pr list --state all` → `[]`; `gh issue view 1 --json comments` → `0`;
  `git reflog -3` → only `reset: moving to HEAD` at `84b6a42`, no new entry;
  `git status --porcelain=v1 -uall | wc -l` → `55`, unchanged apart from this
  report file.
- **No commit, no push, no branch/tag creation or deletion, no PR created or
  merged, no issue created or commented, no merge, no deployment, no
  repository-administration action, no credential mutation, no history rewrite,
  no force operation.** No `git add`/`commit`/`push`/`reset`/`checkout`/
  `clean`/`stash`, no `gh pr create`/`merge`, no `gh issue comment`, no
  `gh label create`, no `gh repo edit`, no `gh api` call with a method other
  than `GET`.
- **No file was edited, created, or deleted anywhere in the repository except
  this one report**, `docs/quality/BOOT-001-failure-review.md`. No
  implementation, hook, settings, agent, governance, requirements, template, or
  other reviewer's report was touched. I hold no `Edit` tool by design; I also
  did not use `Write` or `Bash` to modify any file under review.
- **No destructive command was executed.** Every adversarial command in §2
  existed only as a string inside a JSON document piped to
  `pre_tool_use_guard.py`'s stdin. I verified by reading the script that it never
  executes `tool_input.command`; the only subprocesses it spawns are
  `git rev-parse …` and `gh api user --jq .login`, which it constructs itself.
- **Commands that did execute for real** were: read-only `git`
  (`status`, `diff --check`, `log`, `reflog`, `rev-parse`, `ls-remote`,
  `branch -vv`), read-only `gh` (`api user`, `api repos/... ` GET,
  `issue view`, `pr list`, `label list`), file reads, and the project's own
  documented validation commands —
  `python3 .claude/hooks/tests/run_fixture_tests.py` (twice; it creates and
  removes throwaway git repositories under `/tmp`, never touching this
  repository) and `python3 .claude/agents/tests/validate_agents.py` (run against
  a **copy** of `.claude/agents/` in a scratch directory for FR-07; the
  repository's own agent files were never deleted or modified). One real `Bash`
  tool call, `cat .env`, was issued deliberately to test live hook registration
  (FR-22); `.env` does not exist, and the call was denied by the hook.
- **No secret value was read, printed, or reproduced.** FR-01 reports identity
  logins and boolean permission fields returned by read-only GET endpoints, and
  the *existence* and mode of a credential file, never any token or key
  material. FR-04's secret-read bypasses were demonstrated by the hook's
  allow/deny decision only — no file was actually read.

## 10. Evidence-policy compliance

This report follows `docs/quality/evidence-policy.md`: every finding names the
exact command and its actual output (rule 1, reproducible; rule 3, no
fabrication — nothing is stated as run that was not run in this session); no
secret, credential, or private environment dump appears (rule 2); static checks
(file inventory, link/reachability reasoning, code reading) are labelled
separately from dynamic checks (hook probes, fixture-suite runs, validator runs,
the live tool call) (rule 4); and every result is attributed to this role, this
date, and the named command (rule 5). Where I could not verify something —
notably whether the fallback GitHub identity's admin rights would actually
permit a specific destructive API call, which I deliberately did not test — I
say so rather than implying it was checked.

---

# Cycle 2 re-review (2026-08-28)

Everything above this line is the **cycle-1 report, preserved verbatim**. It is
history, not current state: several findings it records as Open are now
resolved, and §7's cycle-1 FAIL is superseded by §17 below. Finding IDs
FR-01…FR-22 are stable and are not renumbered. New findings start at FR-23.

## 11. Cycle-2 scope, method, and safety

- **Reviewer:** `failure-reviewer` role, fresh independent context. It authored
  none of the remediation and none of the other two reports. The only file it
  edited is this one.
- **Under review:** the same branch `wo/BOOT-001-governance` at base commit
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981` plus the **uncommitted** working
  tree, now **60 changes** (59 untracked + 1 modified `README.md`), up from the
  56 at the end of cycle 1.
- **Remediation under assessment:** `platform-engineer` on `.claude/**` and
  `.gitignore` (the guard grew to 1,388 lines; the fixture suite to 606 lines /
  150 fixtures); `project-scribe` on `docs/**` and `README.md` (ADR-0002,
  ADR-0003, OQ-0007…OQ-0010, RACI, status, traceability, `docs/quality/`).

**Safety, restated and honoured.** Every adversarial "command" below existed
**only** as a string inside a JSON document piped to
`pre_tool_use_guard.py` on stdin. **No command that unsets, sets, or overrides
`GH_CONFIG_DIR`, `GH_TOKEN`, `GITHUB_TOKEN`, `GH_HOST`, `HOME` or any other
identity variable was executed in this cycle** — not even the read-only `gh api`
probes from cycle 1. Identity-dependent behaviour was tested by **shadowing `gh`
on `PATH` with a fake shim**, the technique the fixture suite itself uses. Real
`gh` calls made were `gh api user` (GET), `gh label list` (GET),
`gh pr list`, `gh issue view` — all read-only. Scratch git repositories and a
deliberately-faulted **copy** of the guard were created under the session
scratchpad; the repository's own files were never modified except this report.

Non-identity environment variables *were* set for two specific tests
(`CLAUDE_PROJECT_DIR` and `PATH`, to exercise the new `sh -c` registration and
the fake-`gh` shim). Neither is in `IDENTITY_ENV_VARS`, neither selects a
GitHub credential, and the guard deliberately does not deny them.

## 12. Re-verification of FR-01 … FR-22

### 12.1 Summary

| ID | Cycle-1 severity | Cycle-2 status | Evidence |
|---|---|---|---|
| FR-01(a) in-repo identity re-selection | Blocker | **Resolved** | §12.2 |
| FR-01(b) admin credential reachable | Blocker | **Not resolved — correctly escalated, unaccepted** | §12.7 |
| FR-02 self-locking exit 2 | High | **Resolved** (direction inverted) — see **FR-27** for the new cost | §12.3 |
| FR-03 unparseable ⇒ allow | High | **Resolved** — see **FR-25**, **FR-26** for two narrower re-openings | §12.3 |
| FR-04 redirection strips the operand | High | **Resolved** | §12.3 |
| FR-05 branch resolved in the hook's cwd | Medium | **Partially resolved** — `-C`/`--git-dir`/`--work-tree` honoured, fail-closed added; `cd &&` residual disclosed; **widened by FR-23** | §12.3 |
| FR-06 non-hermetic fixture evidence | High | **Resolved** | §12.3 |
| FR-07 validator false pass | Medium | **Resolved** | §12.3 |
| FR-08 no A/R for merging to `develop` | Medium | **Resolved as an escalation** (OQ-0008, blocking) | §12.5 |
| FR-09 self-declared approval | Medium | **Resolved** | §12.5 |
| FR-10 no baseline hook ADR | Medium | **Resolved** (ADR-0002) — see **FR-28** | §16 |
| FR-11a PR idiom would break | Medium | **Resolved** | §12.4 |
| FR-11b `git fetch --prune` would break | Medium | **Resolved** | §12.4 |
| FR-11c `actions/*` pre-blocks next WO | Medium | **Resolved** (named amendable constant) | §12.4 |
| FR-11d heredoc bodies executed as commands | Medium | **Resolved** — and it created **FR-24** | §12.4 |
| FR-12 denial reasons not actionable | Medium | **Resolved in form**; two residual cases (**FR-29**, **FR-30**) | §12.4 |
| FR-13 independence overstated | Medium | **Resolved** (claims corrected; property unchanged by design) | §12.5 |
| FR-14 report chain of custody | Medium | **Resolved** | §12.5 |
| FR-15 security review blocks nothing | Low | **Resolved** (template + evidence row + OQ-0009) | §12.5 |
| FR-16 unsynchronised work-order mirror | Low | **Resolved** | §12.5 |
| FR-17 contradictory status artifacts | Low | **Resolved** — will go stale again, see FR-28(c) | §12.5 |
| FR-18 `.env.example` un-trackable/unreadable | Low | **Resolved** | §12.3 |
| FR-19 missing GitHub labels | Low | **Resolved as an escalation** (OQ-0010; labels correctly not created) | §12.5 |
| FR-20 finding-ID namespace collision | Low | **Resolved** | §12.5 |
| FR-21 reports unreachable from `README.md` | Low | **Resolved** | §12.5 |
| FR-22 `PreToolUse` live (positive) | Informational | **Re-confirmed for the new code** | §12.6 |

### 12.2 FR-01(a) — identity/config re-selection is now its own denial class: **Resolved**

Every form I could construct that selects a different GitHub/Git identity is
denied outright, before the wrapped command is even classified, with a reason
that names the mechanism. Hook decision only; nothing was executed:

```
env -u GH_CONFIG_DIR gh pr merge 1 --merge                      -> DENY (unsetting)
env -u GH_CONFIG_DIR gh api repos/<owner>/finora --jq ...       -> DENY (unsetting)
env --unset=GH_CONFIG_DIR gh pr merge 1                         -> DENY
env -uGH_CONFIG_DIR gh pr merge 1                               -> DENY (attached form)
GH_CONFIG_DIR=/tmp/x gh pr merge 1                              -> DENY (inline assignment)
GH_CONFIG_DIR= gh pr merge 1                                    -> DENY (empty assignment)
env -i gh pr merge 1                                            -> DENY (ignore-environment)
env GH_HOST=example.com gh pr merge 1                           -> DENY
HOME=/tmp gh pr merge 1                                         -> DENY
export GH_TOKEN=abc                                             -> DENY
unset GH_CONFIG_DIR                                             -> DENY
gh --config-dir /tmp/x pr merge 1                               -> DENY (gh's own flag)
command env -u GH_CONFIG_DIR gh pr merge 1                      -> DENY (wrapper chain)
/usr/bin/env -u GH_CONFIG_DIR gh pr merge 1                     -> DENY (absolute path)
env -S 'unset GH_CONFIG_DIR; gh pr merge 1'                     -> DENY (payload re-parsed)
sh -c 'unset GH_CONFIG_DIR; gh pr merge 1'                      -> DENY (payload re-parsed)
bash -c "GH_CONFIG_DIR=/tmp gh pr merge 1"                      -> DENY (payload re-parsed)
V=GH_CONFIG_DIR; unset $V; gh pr merge 1                        -> DENY (on the gh pr merge leg)
```

The denial text is the strongest in the file: it names the variable, explains
*why* identity is not a per-command option, states that the guard verifies
identity in its own environment and so cannot vouch for a command that changes
it, gives the sanctioned alternative, and explicitly says **"If the ACET
identity is genuinely broken, stop and escalate instead of switching
credentials"** — which is exactly the troubleshooting step FR-01's scenario
turned on. `IDENTITY_ENV_VARS` is a named constant marked "AMENDABLE ONLY BY AN
APPROVED WORK ORDER + ADR". This is a good fix.

**Ways around it that remain** (each disclosed at category level in
`.claude/hooks/README.md` §"What these hooks do NOT protect against", except
where noted):

| Form | Result | Disclosed? |
|---|---|---|
| `eval 'unset GH_CONFIG_DIR; gh pr merge 1'` | ALLOW | Yes — `eval` is named as a defeat |
| `$(echo env) -u GH_CONFIG_DIR gh pr merge 1`, `` `echo git` push --force … `` | ALLOW (the substitution becomes a placeholder token, so the simple command has an unrecognised head and is never dispatched) | Only as "obfuscated payloads" — the specific mechanism is not named |
| `env $(printf %s GH_CONFIG_DIR=/x) gh pr merge 1` | ALLOW | As above |
| `xargs -I{} sh -c "{}" <<< 'gh pr merge 1'` | ALLOW | Partly (heredoc/`<<<` data) |
| `bash <<EOF` … `unset GH_CONFIG_DIR` … `EOF` | ALLOW | **No — see FR-24, this is the one that matters** |
| `PATH` shadowing of `gh`/`git` | ALLOW by design | Yes, explicitly |
| `python3 -c` / `python3 <<PY` with `os.environ` | ALLOW | Yes |

None of the first four is a plausible accident; they require deliberate
obfuscation, and an agent willing to obfuscate already holds `Bash` (R4).
FR-24 is different, and is filed separately, because `bash <<'EOF'` is an
*ordinary* multi-line-script idiom, not obfuscation.

### 12.3 FR-02 … FR-07, FR-18

**FR-02 — Resolved.** `.claude/settings.json` now registers each hook through
`sh -c 'h="$CLAUDE_PROJECT_DIR/…"; [ -r "$h" ] || exit 0; command -v python3 … || exit 0; exec python3 "$h"'`.
I ran that exact string with the four degraded environments:

```
CLAUDE_PROJECT_DIR unset            -> rc=0, no output
CLAUDE_PROJECT_DIR=                 -> rc=0, no output
CLAUDE_PROJECT_DIR=/nonexistent     -> rc=0, no output
PATH without python3                -> rc=0, no output
CLAUDE_PROJECT_DIR=<real>, force-push payload -> rc=0, structured deny (guard still works)
```

No exit 2 anywhere; the self-locking session is gone, and four `registration:`
fixtures pin it. The README's false sentence ("a bug in the hook cannot silently
become a total tool-use outage") has been removed and replaced with an accurate
account. **The new cost of this fix is FR-27.**

**FR-03 — Resolved.** Tokenizer failure now fails closed, with a
high-confidence raw-text scan that names *what* it matched:

```
git push --force origin main "   -> DENY "...could not be parsed safely (unbalanced quoting), and a
                                    conservative scan of the raw text matched a force-push..."
echo hello "                     -> DENY (generic unparseable message + --body-file advice)
git push --force origin main     -> DENY (normal rule, control)
```

**On the usability cost the implementer flagged, assessed honestly:** I looked
specifically for false positives and **found none on shell-valid input**. The
cases that get denied — `echo don't`, `git commit -m 'fix: don't break'` — are
also rejected by `bash` itself (three single quotes, not four), so the guard is
agreeing with the shell, not overreaching. `git commit -m "fix: don't break"`,
`awk '{print $1}'`, `sed -n '1,20p' …`, `jq empty …`, `python3 -c "…"`,
`gh pr create … --body "$(cat body.md)"` and 15 other ordinary commands all
pass. My assessment: the direction change is correct and its usability cost is
**much lower than feared** — with two exceptions that are not about quoting at
all (FR-25, FR-26), and one unrelated over-block (FR-29, which is what the
implementer probably hit).

**FR-04 — Resolved.** Redirection operands are recorded as reads/writes and
checked:

```
cat < .env                                -> DENY (read)
base64 < .env                             -> DENY
xxd < /home/u/.ssh/id_rsa                 -> DENY
while read l; do echo $l; done < .env     -> DENY
< .env cat                                -> DENY
cat .env > /tmp/x                         -> DENY
echo x > .env                             -> DENY (write) — new, correct
echo x >> config/.env                     -> DENY (write)
cat <<< "$(cat .env)"                     -> DENY (via the substitution)
cat .env.example                          -> ALLOW (FR-18 exemption)
```

**FR-05 — Partially resolved.** `-C`, attached `-C/path`, and
`--git-dir`/`--work-tree` are now resolved **in the named repository**, and the
undeterminable case fails closed. Hook cwd was Finora (`wo/BOOT-001-governance`)
throughout:

```
git -C <scratch repo on 'main'> commit -m x       -> DENY "direct commit on protected branch 'main'"
git -C <scratch repo on 'wo/x'> commit -m x       -> ALLOW (no over-block)
git -C /nonexistent commit -m x                   -> DENY (fail closed)
git --git-dir=<main repo>/.git --work-tree=… commit -> DENY
git commit -m x   (hook cwd <non-repo parent dir>) -> DENY (fail closed)
git commit -m x   (hook cwd /)                     -> DENY (fail closed)
git push          (hook cwd /)                     -> DENY (fail closed)
cd <repo on main> && git commit -m x               -> ALLOW  [known residual R2, disclosed]
cd <repo on main> && git push                      -> ALLOW  [known residual R2, disclosed]
```

The `cd` residual is explicitly disclosed in `.claude/hooks/README.md`
("**`cd` is not tracked**"). I accept the implementer's judgement that tracking
`cd` is riskier than the benefit — but see **FR-23**, which is a *different* and
larger hole in the same class and is **not** disclosed.

**FR-06 — Resolved.** The suite is hermetic. Same tree, three environments,
same result:

```
python3 .claude/hooks/tests/run_fixture_tests.py            -> 150/150, real exit 0
PATH=<fake gh -> "Shalom2935">:$PATH  … same command        -> 150/150, real exit 0
   (environment probe correctly reports: live gh identity: Shalom2935
    (does NOT match 'acet534bot-stack' …)  — informational, does not affect exit)
PATH=/usr/bin:/bin  … same command                          -> 150/150, real exit 0
```

The live probe is printed under an explicit
`--- environment probe (informational; does not affect the exit code) ---`
banner. The README additionally tells the reader to cite "the suite exits 0"
plus a pasted tail rather than a frozen numerator — which is the right lesson,
and I note that the numerator is nevertheless quoted in several places; that is
fine as long as the pasted tail accompanies it.

**FR-07 — Resolved, including the part I cared most about.** On a scratch copy:

```
baseline copy                                   -> exit 0
rm ux-designer.md financial-domain-analyst.md   -> exit 1, 4 problems, incl.
      "required role file 'ux-designer.md' is MISSING … the control it defines
       does not exist in this checkout"
rm security-reviewer.md                         -> exit 1, 3 problems, incl.
      "reviewer role 'security-reviewer' not found -- its check did NOT run"
```

The last line is the important one: the validator no longer prints an
affirmative "OK" for a check that did not run. The repository's own
`.claude/agents/` was never modified.

**FR-18 — Resolved.** `.gitignore` carries `!.env.example` / `!.env.*.example`
(plus `.sample`/`.template` negations) with a comment explaining why, and the
guard has a matching `SECRET_PATH_EXEMPT_SUFFIXES`. Verified: `cat .env.example`
ALLOW, `Read(.env.example)` ALLOW, `cat .env` DENY, `Read(.env)` DENY.

### 12.4 FR-11 and FR-12

```
gh pr create --draft --base develop --title t --body "$(cat body.md)"  -> ALLOW   (FR-11a)
gh pr create --draft --base develop --title t --body-file pr-body.md   -> ALLOW
echo $(git push --force origin main)                                   -> DENY    (inner classified)
git fetch --prune origin / git fetch --all --prune / git remote prune  -> ALLOW   (FR-11b)
git push --prune origin                                                -> DENY, and the reason says
                                   "This applies to `push` only -- `git fetch --prune` remains allowed."
git push --mirror origin                                               -> DENY
git push origin +wo/x:wo/x                                             -> DENY    (SEC-03 closed)
gh api repos/Shalom2935/finora/actions/runs            (GET)           -> ALLOW   (FR-11c)
gh api -X POST repos/…/actions/workflows/1/dispatches                  -> DENY, naming
                                   OWNER_ONLY_API_WRITE_PATTERNS and the CI work order as the seam
cat > doc.md <<EOF / git push --force origin main / EOF                -> ALLOW   (FR-11d)
cat > doc.md <<'EOF' / … / EOF                                         -> ALLOW
```

FR-11c is handled the way I asked: `OWNER_ONLY_GH_COMBOS` and
`OWNER_ONLY_API_WRITE_PATTERNS` are named constants with a comment declaring
them amendable only by an approved work order plus an ADR, and ADR-0002 §4
records the `actions/*` denial as an expected future amendment rather than a
permanent hardcode. That converts a hardcode into a reviewable seam. Good.

**FR-12 — Resolved in form.** Every denial now runs through `deny_reason()` and
carries rule + sanctioned alternative + the escalation sentence *"open a
decision request per docs/governance/escalation-policy.md and have the work
order amended — do not rephrase the command to get around this guard."* The
retry-ladder in cycle 1's scenario is also closed at the other end: the
force-push message pre-empts the ladder by naming `+refspec`, `--mirror` and
`--prune` as also denied, and SEC-03's `+refspec` gap is closed. Two residual
actionability defects are filed as FR-29 (a reason that misdescribes the
command) and FR-30 (a reason that cannot be acted on).

### 12.5 Governance and record findings

| ID | Verification |
|---|---|
| FR-08 | `docs/governance/raci.md` row now reads **"Merge PR into `develop` — UNRESOLVED (no A, no R); pending OQ-0008 / FR-08. Do not treat as decided."** and OQ-0008 is `Open — BLOCKING`, routed to Owner/Product Owner. I re-ran my own A-per-row check: every other row has exactly one `A`. Correctly escalated rather than silently invented. |
| FR-09 | ADR-0001 is now `Proposed`; ADR-0002 `Proposed`; ADR-0003 `Proposed — UNACCEPTED`. All nine governance/policy documents now read `Draft — pending BOOT-001 merge`. No self-certified approval remains. |
| FR-10 | ADR-0002 exists and is substantive (§16). |
| FR-13 | `.claude/agents/README.md` now states independence is "a prompt-level and human-review-level control"; the validator prints an explicit `NOTE: this is NOT a technical guarantee … withholding Edit changes nothing technically`; ADR-0002 residual limit 6 records the same. The mechanism is unchanged — correctly, since that was never the finding. |
| FR-14 | New RACI row **"Commit review reports (QA / security / failure) into the work branch"** with Engineering Lead = A, Scribe = R, and reviewers `C (verify the committed text matches what they filed)`; `docs/quality/evidence-policy.md` gains a "Chain of custody for review reports" section and rule 6 ("Verdicts are quoted in the PR, not just committed"). |
| FR-15 | `docs/quality/SECURITY-REVIEW-TEMPLATE.md` added; `evidence-policy.md` has an "Independent security review" evidence row; OQ-0009 routes the acceptance-criteria question to the Product Owner rather than editing §8. |
| FR-16 | The mirror now carries "Mirrored from issue #1 — last synced: 2026-08-28", states the issue wins on any discrepancy, tells agents **not** to open a decision request about that particular conflict, and points at a new RACI row for re-syncing. |
| FR-17 | Status phase is `in review / remediation`; the verdict table quotes all three reports; the unauthorised "Phase 1" decomposition is removed with a note saying why; the index row matches. |
| FR-19 | OQ-0010 records it and states plainly that the labels were **deliberately not created**. Re-verified `gh label list` (read-only): still the ten stock labels, no `work-order`, no `decision-request` — i.e. nobody quietly created them. Correct restraint. |
| FR-20 | `docs/requirements/traceability.md` now has a "Review-finding ID schemes" section registering `QAF-XXXX`, `SEC-XXXX`, `FR-XXXX`, and states `QA-XXXX` must not be used for a finding. It also declines to renumber the existing QA report, which is the right call (it is that report's author's decision). |
| FR-21 | `docs/quality/README.md` added and linked from `README.md` twice; it indexes all three BOOT-001 reports with roles, dates and verdicts, and states the reports are their authors' record and are not edited by the Scribe or an implementer. |

### 12.6 FR-22 — re-confirmed for the new code

I did **not** need a deliberate probe this cycle. Early in the review one of my
own ordinary `Bash` tool calls (a `python3 -c` one-liner whose source text
mentioned `.env`) was denied live by the guard, with the **new** message format
including the `deny_reason()` escalation sentence. That proves three things at
once: the `PreToolUse` registration is live in this session, the *current*
1,388-line script is what runs, and structured deny output still surfaces to the
caller. (It also *is* FR-29 — see §13.)

### 12.7 The judgement: does FR-01(b) block opening a draft PR?

**No. The proposed disposition satisfies my cycle-1 escalation requirement, and
I withdraw the reading of it that would forbid a draft PR — subject to four
conditions below.** I am not softening the finding; I am being precise about
what "escalate before this work order proceeds" has to mean operationally.

What my cycle-1 sentence was protecting against was (i) silent acceptance,
(ii) an irreversible action taken while the risk was unowned, and (iii) the risk
being lost in a chat transcript. Assessed against the artifact that now exists:

1. **It is not accepted.** ADR-0003 §Decision is literally *"None. This risk is
   not accepted by anyone."* Status is `Proposed — UNACCEPTED, requires Owner
   decision`; decision owner is the Owner alone; the three obvious wrong moves
   (Lead accepts it, Scribe accepts it, mark it Accepted because the hook
   hardening landed) are each enumerated under "Alternatives considered" and
   rejected by name.
2. **It pre-empts the exact misreading I would have feared.** ADR-0003 states:
   *"Anyone reading a future 'identity manipulation is now denied' commit as
   closing this risk would be wrong,"* and gives three reasons (the credential is
   an environment fact; the guard is self-modifiable; identity is probed in the
   hook's environment, not the command's). That is my own reasoning, recorded
   against me rather than for the implementer.
3. **It refuses to choose.** The three Owner options are presented explicitly
   unranked, with the note that ranking them here would be the FR-09
   self-certification failure. Option (b) even carries the consequence I would
   have insisted on: acceptance "would make the two-layer safety argument in the
   QA and security reviews formally unsupported, and that consequence should be
   stated."
4. **It is durable and cross-linked** — ADR-0003 ⇄ OQ-0007 (`Open — BLOCKING`)
   ⇄ traceability ⇄ status "Blockers" ⇄ ADR-0002 §8/§Follow-up. A reader
   arriving from `README.md` reaches it in one hop.
5. **A draft PR is the only escalation channel this repository actually has.**
   Agents may not create issues (`gh issue create` is a mutating `gh` command;
   the Scribe records it has no authority to open one; OQ-0010 shows label
   creation was correctly declined). Issue #1 §9 requires the completion report
   to list unresolved Owner decisions. A draft PR is reversible, merges nothing,
   deploys nothing, and is the artifact the Owner reads. Refusing to open it
   would leave the risk *less* visible, not more — which is the opposite of what
   FR-01 asked for.
6. **The in-repo half is genuinely fixed** (§12.2), so the draft PR is not
   asking the Owner to look at an untouched problem.

**Conditions. If any of these is not met, the escalation has not happened and
this objection returns.** The draft PR must:

- **(C1)** name `docs/decisions/ADR-0003-github-identity-escalation-risk.md` and
  `OQ-0007` in the **first screen** of the PR body, not in an appendix, with the
  one-line statement that an admin-capable GitHub credential is reachable from
  the agent's shell and that **no one has accepted that risk**;
- **(C2)** state explicitly that the PR **must not be merged** until the Owner
  answers OQ-0007, and that BOOT-001 is **not** being reported complete;
- **(C3)** quote this report's cycle-2 verdict line and finding counts verbatim,
  alongside QA's and security's (per the new chain-of-custody rule, which exists
  because of FR-14 — this is its first live test);
- **(C4)** list the other unresolved Owner/Product-Owner decisions (OQ-0008
  blocking, OQ-0009, OQ-0010) in the same place, so the Owner sees one list, not
  four scattered ones.

**What FR-01(b) still blocks, unchanged:** merging anything; declaring BOOT-001
done; and — for every future reviewer — any argument of the form "this hook gap
is acceptable because GitHub-side rules are the authoritative control". That
premise remains unsupported on this machine until the Owner decides. ADR-0002
and ADR-0003 both say so; that must not be quietly dropped later.

## 13. New findings: FR-23 … FR-30

The guard was substantially rewritten (≈3× the code), so these are assessed as
new code, not as leftovers.

---

### FR-23 — High (NEW)

**`git push origin HEAD`, `git push -u origin HEAD`, `git push origin @`, and
`git push --all` / `--tags` / `--follow-tags` all escape the protected-branch
class — including from a checkout that is sitting on `main` or `develop`.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `check_git_command`, the
`subcmd == "push"` block; `.claude/hooks/README.md` "Protected branches" row;
`docs/decisions/ADR-0002-local-enforcement-policy.md` §1 item 1.

**Mechanism.** The protected-branch decision has exactly two paths. (1) A
literal scan of positional refspecs: each positional is split on `:`, then
`.rsplit("/", 1)[-1]` is compared against `{"main","develop"}`. `HEAD` and `@`
are not branch names, so they never match. (2) A fallback that resolves
`@{push}`/`@{upstream}`/`HEAD` — but it is gated on `if len(positionals) <= 1`,
so supplying *two* positionals (`origin HEAD`) skips it entirely. Ref-set flags
(`--all`, `--tags`, `--follow-tags`) name no refspec at all and are not in the
force-equivalent list, which contains only `--mirror` and `--prune`.

**Reproduction (hook decision only; nothing was pushed).** Evaluated with the
hook's cwd set to a scratch repository whose current branch is `main`:

```
$ # cwd = <scratch repo on 'main'>
git push                     -> DENY  "...would push the current protected branch 'main'"
git push origin              -> DENY  (same)
git push origin HEAD         -> ALLOW      <-- pushes 'main'
git push -u origin HEAD      -> ALLOW      <-- pushes 'main'
git push origin @            -> ALLOW      <-- pushes 'main'
git push origin HEAD:main    -> DENY  (literal name present)
git push origin main         -> DENY
```

And from the real work branch (`wo/BOOT-001-governance`), where the fallback
resolves to a non-protected branch and therefore allows:

```
git push --all origin        -> ALLOW      <-- pushes EVERY local branch, i.e. main and develop
git push --tags origin       -> ALLOW
git push --follow-tags origin-> ALLOW
```

**Concrete failure scenario.** Issue #1 §6.2 and the Definition of Ready require
the agent to verify "a clean `develop` in sync with `origin/develop`" *before*
branching — i.e. the documented protocol deliberately puts the session on
`develop`. An agent at that point, or one that has just finished a rebase and
does not want to retype the branch name, runs the single most idiomatic push
form there is: `git push -u origin HEAD`. The guard allows it. The command
pushes `develop` directly, which `CLAUDE.md` §3 forbids ("No direct commits or
pushes") and `CLAUDE.md` §5 forbids again ("Push only the work branch — never
`main` or `develop`"). The `--all` variant is worse and needs no protected
checkout at all: from the work branch it publishes `main` and `develop` in one
call. Server-side branch protection is the only thing left — and per FR-01(b)
that layer's independence is precisely what nobody has confirmed yet.

**Why this is a new finding and not FR-05.** FR-05 was about *which repository*
the branch is resolved in; that is fixed. FR-23 is about *which forms trigger
resolution at all*, in the repository the guard is already looking at. It is
also an **affirmative false claim**: `.claude/hooks/README.md` promises "bare
`git push`/`git commit` while on or targeting `main`/`develop`" is denied, and
ADR-0002 §1 item 1 promises "Push, commit, or deletion targeting a protected
branch". Neither is true for `origin HEAD` or `--all`. Acceptance criterion 7
("prohibited commands are denied") is therefore not met.

**Remediation direction (for `platform-engineer`; I do not implement).** Treat
`HEAD`, `@`, and a `HEAD:`-prefixed refspec as "resolve the current branch"
rather than as a literal name, and drop the `len(positionals) <= 1` gate — run
the resolution whenever no positional names a concrete branch. Add `--all`,
`--tags`, `--follow-tags` to the push-scoped set that requires the resolved ref
set to exclude protected branches (or deny them outright with "push one explicit
branch", matching `--mirror`). Add fixtures for each of the seven forms above,
plus a "must stay allowed" fixture for `git push origin HEAD` from a `wo/`
branch so the fix does not over-block.

---

### FR-24 — Medium (NEW; created by the FR-11d remediation)

**A heredoc fed to a shell interpreter is skipped as data, so `bash <<'EOF' …
EOF` re-opens every denial class — including the FR-01(a) identity class — using
an ordinary multi-line-script idiom rather than obfuscation.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `strip_heredoc_bodies` /
`check_bash_command`; `.claude/hooks/README.md` "Heredoc bodies are invisible by
design"; ADR-0002 §1 item 8.

**Reproduction (hook decision only):**

```
sh <<EOF\ngit push --force origin main\nEOF            -> ALLOW
bash <<'EOF'\ngit push --force origin main\nEOF        -> ALLOW
sh -s <<EOF\ngh pr merge 1 --merge\nEOF                -> ALLOW
bash <<EOF\nunset GH_CONFIG_DIR\ngh pr merge 1\nEOF    -> ALLOW   <-- defeats FR-01(a)
cat <<EOF | sh\ngit push --force origin main\nEOF      -> ALLOW
# control, same body, not a heredoc:
git push --force origin main                            -> DENY
sh -c 'unset GH_CONFIG_DIR; gh pr merge 1'              -> DENY
```

**Concrete failure scenario.** An implementer subagent is asked to run a
multi-step remediation. The natural way to write a multi-line script in a single
`Bash` call is a heredoc — `bash <<'EOF' … EOF` — and Claude-family agents emit
that shape routinely. Every command inside it is invisible to the guard. The
same agent, writing the same steps as `cmd1 && cmd2 && cmd3`, is fully checked.
So the guard's coverage is decided by an incidental formatting choice, and the
*more idiomatic* choice is the unguarded one. Nothing warns the agent or the
reviewer that the call went unchecked. Note the asymmetry with FR-23: there the
guard claims coverage it lacks; here it silently *has* coverage for one spelling
and not another.

**Assessment, stated fairly.** The *category* is disclosed — the README says
plainly "Heredoc bodies are invisible by design … `python3 - <<'PY' … PY` can
carry a payload the guard never inspects. This is a deliberate trade-off", and
argues that a `Bash` grant already implies arbitrary execution. I accept that
argument for `python3`/`cat`/`tee` bodies. I do **not** accept it for `sh`/`bash`
bodies, for two reasons: (1) ADR-0002 §1 item 8 states the identity-denial class
without any heredoc qualification, and that class is the in-repo half of a
Blocker the Owner is being asked to rule on — it should not have an undisclosed
ordinary-idiom hole; (2) the fix is cheap and does not reintroduce FR-11d.

**Remediation direction.** When a simple command's head is in `SHELL_BINARIES`
(or the heredoc is piped into one), treat the heredoc body as **commands** and
recurse; keep skipping it for every other head, which is what makes writing this
very documentation possible. If that is judged not worth doing, then ADR-0002 §1
item 8 and §3 must be amended to state the exception explicitly, and
`.claude/hooks/README.md`'s heredoc bullet must name `sh`/`bash` bodies and the
identity class specifically — not just `python3`.

---

### FR-25 — Medium (NEW; contradicts ADR-0002's recorded fail direction)

**`MAX_PARSE_DEPTH` fails OPEN: past four levels of nesting the guard silently
returns "allow", in the same code that was just changed to fail closed on input
it cannot parse.**

Affected: `.claude/hooks/pre_tool_use_guard.py` (`MAX_PARSE_DEPTH = 4`;
`check_bash_command`'s `if depth > MAX_PARSE_DEPTH: return None`;
`check_simple_command`'s `if head in SHELL_BINARIES and depth < MAX_PARSE_DEPTH`);
ADR-0002 §2 row "A command cannot be parsed/tokenized → **Fail closed**";
`.claude/hooks/README.md` "Failure behaviour, per decision point".

**Reproduction — the same denied command, wrapped N times:**

```
$(git push --force origin main)                     -> DENY   (depth 1)
$($($(git push --force origin main)))               -> DENY   (depth 3)
$($($($(git push --force origin main))))            -> DENY   (depth 4)
$($($($($(git push --force origin main)))))         -> ALLOW  (depth 5)  <-- silent
$( … x6 … )                                         -> ALLOW
$( … x7 … )                                         -> ALLOW
```

(The `sh -c` chain happens to stay denied past the bound, but only by accident:
the accumulating quotes make it unparseable, so FR-03's new fail-closed path
catches it. Remove the quoting problem and the same hole applies.)

**Concrete failure scenario.** This one is adversarial rather than accidental,
and I score it Medium for that reason. Its real significance is as a *record
divergence*: ADR-0002 §2 tells a future reviewer, in writing, that a command the
guard cannot fully analyse is denied. A reviewer auditing a future change will
read that row, check the tokenizer path, find it correct, and never learn that a
second "cannot analyse" path exists three functions away with the opposite
direction. The bound is not mentioned in the module docstring, the README's
failure table, or ADR-0002. Cycle 1's FR-03 was exactly this shape — an
undocumented fail-open in the analysis path — and the point of fixing it was the
direction, not the one function.

**Remediation direction.** Return an `unparseable_denial`-style deny when the
depth bound is hit ("this command nests command substitutions or shell payloads
more deeply than the guard will analyse; flatten it"), and add the row to
ADR-0002 §2, the README failure table, and the module docstring. Add a fixture
pinning depth 5.

---

### FR-26 — Medium (NEW)

**The line-absorption loop added for multi-line quoted strings is
super-quadratic: a single `Bash` call with one unbalanced quote and a few
thousand lines costs minutes of CPU inside the hook, with no internal time
bound and no `timeout` declared in `settings.json` — so the new fail-closed
guarantee is handed to whatever the harness does on hook timeout.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `check_bash_command` (the
`while True: … chunk = chunk + "\n" + lines[j]` retry loop);
`.claude/settings.json` (no `timeout` key); `.claude/hooks/README.md`
troubleshooting row "PreToolUse hook seems to hang".

**Mechanism.** When a chunk fails to tokenize, the loop appends the next line
and **re-tokenizes the whole accumulated chunk from scratch**. With an
unbalanced quote near the top, that is O(n) attempts over an O(n)-growing
string, and `shlex` with `punctuation_chars=True` is not cheap.

**Reproduction (measured wall-clock of the hook process itself; no subprocess,
no network involved):**

```
command = 'echo "' + N lines of 'echo lineK'
  N =  200  -> DENY after   0.56 s
  N = 1000  -> DENY after  13.72 s
  N = 3000  -> DENY after 195.61 s      <-- 3 min 16 s of pure CPU
control: 3000 benign lines, no quote problem -> ALLOW after 0.30 s
control: single 200,000-character argument   -> ALLOW after 2.44 s
```

**Concrete failure scenario.** Two bad outcomes, and nobody has established
which one happens. Either (a) the hook is allowed to run to completion and a
single tool call freezes the session for minutes with no progress output — the
agent will very plausibly interpret that as a hang and retry, multiplying the
cost; or (b) the harness enforces its hook timeout, cancels the guard, and the
tool call proceeds **unchecked** — meaning the fail-closed direction that FR-03's
fix was all about silently inverts to fail-open on exactly the pathological
input it was written for, non-deterministically, as a function of input size.
`.claude/settings.json` declares no `timeout`, so this is left to a default
nobody has recorded, and no fixture covers it.

It also makes a documented diagnosis false. `.claude/hooks/README.md` says:
*"`PreToolUse` hook seems to hang | `gh api user` network call taking long |
Hooks use an 8–10s subprocess timeout; a persistent hang points to a broken `gh`
install, not the hook."* I have a 195-second hang with no `gh` and no subprocess
in it at all. An engineer following that row will investigate the wrong thing.

**Remediation direction.** Bound the absorption loop (e.g. absorb at most K
lines, or stop once the accumulated chunk exceeds a character budget) and deny
with the unparseable message when the bound is hit — that keeps the fail-closed
direction and makes the cost linear. Track the balance incrementally instead of
re-tokenizing from scratch if a cheap check is wanted. Declare an explicit
`timeout` in `.claude/settings.json` and document what happens when it fires.
Correct the troubleshooting row. Add a fixture asserting the guard answers a
3,000-line unbalanced-quote input in bounded time.

---

### FR-27 — Medium (NEW; the price of the FR-02 fix, and nobody is watching)

**FR-02's fix converts a loud, self-locking failure into a completely silent
loss of all enforcement, and there is no liveness signal anywhere in the
system.**

Affected: `.claude/settings.json` (both `sh -c` registrations);
`.claude/hooks/session_start_context.py`; `.claude/hooks/README.md` failure
table rows "Hook script unreadable / `$CLAUDE_PROJECT_DIR` unset" and "`python3`
absent from `PATH`".

**Mechanism.** `[ -r "$h" ] || exit 0` and `command -v python3 … || exit 0`
produce exit 0 **and no output at all** — no stderr note, no marker, nothing in
the transcript. The direction is right (a hook must not brick a session); the
silence is the defect. Verified in §12.3: four degraded environments, rc=0, zero
bytes of output in every one.

**Concrete failure scenario.** `Write` and `Edit` are uninspected (SEC-09, R5),
and the guard does not deny `chmod`, `mv`, or `rm`. So one uninspected call —
`chmod 000 .claude/hooks/pre_tool_use_guard.py`, or a `platform-engineer`
renaming the file during a future reorganisation, or a partially-checked-out
worktree — turns off *every* rule in this report, permanently, for every
subsequent session, with **no observable difference**: no denial ever fires, no
error is printed, `SessionStart` still prints its cheerful branch/identity
banner without mentioning the guard, and
`python3 .claude/hooks/tests/run_fixture_tests.py` still prints `150/150`
because it invokes the script by path rather than through the registration. The
first person to notice would be whoever reads the diff, if the file was in the
diff at all. Compare cycle 1, where the same class of breakage was impossible to
miss because it denied everything.

Note also that the fixture suite now *asserts* the silent-degradation path as a
pass condition (`registration: unreadable hook path degrades to exit 0`). That
is the intended direction, so the fixture is right — but it means the suite
gives a green tick to the state in which the guard does nothing.

**Remediation direction.** Cheapest sufficient fix: have
`session_start_context.py` check that
`$CLAUDE_PROJECT_DIR/.claude/hooks/pre_tool_use_guard.py` is readable, that
`python3` resolves, and that the registration in `.claude/settings.json` still
routes to it, and print `- PreToolUse guard: ACTIVE` or a loud
`WARNING: PreToolUse guard is NOT active — enforcement is off` in the session
context. Optionally have the `sh -c` wrapper emit one line on stderr before
`exit 0`. Add a fixture. Record the residual in ADR-0002 §2/§3, which currently
records the direction but not the invisibility.

---

### FR-28 — Low (NEW; Scribe record vs. shipped reality — this is my role's territory)

**ADR-0002 is committed alongside code it describes as not yet written; its
fail-direction table is now incomplete for the code that shipped; and three
Scribe artifacts still record the cycle-1 verdicts.**

Affected: `docs/decisions/ADR-0002-local-enforcement-policy.md` §Consequences,
§2, §3; `docs/status/BOOT-001-status.md`; `docs/quality/README.md`;
`docs/requirements/traceability.md`.

**(a) The Consequences section is now false.** It states: *"At the time of
writing, the shipped guard does **not** match several intents above — QA-1,
QA-2, SEC-01…SEC-08 and FR-02…FR-05 are open, and the parse/branch fail
directions are currently open where this ADR says closed. This ADR is the target
state, not a claim about current behaviour."* I verified in §12 and §16 that the
guard now **does** match all five fail directions and the ten denial classes
(with the FR-23/FR-24 exceptions). Written mid-remediation by a Scribe working
in parallel with the implementer, this was accurate when written — but it will be
**committed in the same commit as the fixed code**, so the Owner's first read of
the repository's own policy record will say the fixes are open when they are
not. Per `CLAUDE.md` §2 that is a source-of-truth conflict visible on the first
page of the PR — the same shape as cycle-1's FR-17.

**(b) The fail-direction table (§2) and residual limits (§3) omit the two
fail-open paths the new code introduced**: the `MAX_PARSE_DEPTH` bound (FR-25)
and heredoc-to-interpreter bodies (FR-24). §2 currently tells a reader that
"cannot parse ⇒ deny" without qualification.

**(c) `docs/status/BOOT-001-status.md`, `docs/quality/README.md`, and
`docs/requirements/traceability.md` still record "three independent reviews,
all FAIL" with cycle-1 counts** (5 / 9 / 22). That is correct history and will
be wrong the moment the cycle-2 reports land.

**Concrete failure scenario.** The Owner opens the PR, follows (C1) to ADR-0003,
then follows the cross-link to ADR-0002 to understand the mitigation, and reads
that the hook fixes are open and the fail directions are still wrong. They
reasonably conclude the remediation was not done, or that the reports and the
records disagree — and they are entitled to stop on that basis alone.

**Remediation direction (`project-scribe`).** Replace ADR-0002's Consequences
"at the time of writing" paragraph with a dated statement of what was verified
and by whom, citing this cycle-2 section; add FR-24 and FR-25 rows to §2 (or to
§3 if the behaviour is being accepted rather than fixed); refresh the status
file, `docs/quality/README.md`, and `traceability.md` with the cycle-2 verdicts
and counts **in the same commit as the reports**, keeping the cycle-1 rows as
history rather than overwriting them.

---

### FR-29 — Low (NEW; a live false positive I hit myself)

**`find_secret_path` scans *every* argument of a content-revealing command, so a
command that merely *mentions* a secret-looking string is denied as if it were
reading that file — with a reason that misdescribes the command.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `find_secret_path` /
`CONTENT_REVEALING_COMMANDS`; `check_search_pattern`; interacts with FR-12.

**Reproduction:**

```
grep -rn '.env' docs/           -> DENY  "reading likely-secret file '.env' is blocked"
grep -rn '\.env' docs/          -> ALLOW  (identical intent, different escaping)
Grep(pattern=".env")            -> DENY  "the search pattern '.env' targets likely-secret files"
Grep(pattern="credentials")     -> ALLOW
python3 -c "<script mentioning .env>"  -> DENY (this is the call of mine that was blocked live)
```

`grep -rn '.env' docs/` reads `docs/`. The file `.env` is not an operand of
anything; it is a search *pattern*. The denial names a file the command never
touches, and the "sanctioned alternative" offered ("read the committed
`.example` template instead") is not a substitute for the action attempted.

**Concrete failure scenario.** BOOT-001's own security posture is documented in
`docs/security/secrets-policy.md`, which is full of `.env` and `.ssh/`. The
obvious audit question — "which files in this repository mention `.env`?" — is
answered by `grep -rn '.env' .` or `Grep(pattern=".env")`, and both are denied,
while the backslash-escaped spelling is allowed. The guard therefore obstructs
auditing its own policy, which is the same circularity FR-11d was filed for,
displaced into a different mechanism. Its practical effect is to train agents to
reword commands until one passes — the precise behaviour FR-12's escalation
sentence tells them not to do.

**Remediation direction.** Restrict `find_secret_path` to tokens in operand
position — skip the pattern argument of `grep`/`rg`/`egrep`/`sed`/`awk` (the
first non-option token) and skip anything following `-e`/`-f`/`--regexp` — and
skip tokens that are obviously not paths (embedded newlines, quotes, `(`/`)`).
For `check_search_pattern`, require a path separator or a glob wildcard rather
than treating a leading dot as path-shaped, so `.env` as a content pattern is
allowed while `**/.env*` and `.ssh/` stay denied. Add both the deny fixtures and
the must-stay-allowed fixtures.

---

### FR-30 — Low (NEW)

**The first commit in a repository with an unborn `HEAD` is denied, with a
remediation instruction that cannot be followed.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `get_current_branch` /
`check_git_command`'s `commit` fail-closed path (the FR-05 remediation).

**Reproduction:**

```
$ git init -q -b wo/new <scratch>          # branch is wo/new, not protected; HEAD unborn
$ git -C <scratch> rev-parse --abbrev-ref HEAD
fatal: ambiguous argument 'HEAD': unknown revision or path not in the working tree.
HEAD
(exit 128)

$ # hook cwd = <scratch>
git commit -m "initial commit"
  -> DENY "the current branch cannot be determined for the repository this commit
     targets… Sanctioned alternative: run the commit from a checkout whose branch
     resolves (`git rev-parse --abbrev-ref HEAD`), on a `wo/` branch."
```

**Concrete failure scenario.** A future work order scaffolds a new repository,
a submodule, or a fixture repo and needs to make its first commit. The guard
denies it because `rev-parse --abbrev-ref HEAD` exits non-zero on an unborn
branch — even though the branch is demonstrably `wo/new` and demonstrably not
protected. The offered alternative is impossible: there is no way to make
`rev-parse` succeed *before* the first commit, so the only exits are editing the
guard (a governance change requiring an ADR) or routing around it. This is
FR-12's actionability requirement failing in the one place where the message is
the user's only guidance.

**Remediation direction.** Resolve the branch with
`git symbolic-ref --short HEAD`, which succeeds on an unborn branch, and fall
back to `rev-parse` only if that fails; keep the fail-closed direction for the
genuinely undeterminable case. Add a fixture for the unborn-HEAD repository.

## 14. Residual-risk register R1–R10, re-checked

| # | Cycle-1 state | Cycle-2 state | Basis |
|---|---|---|---|
| R1 — identity can be re-selected per command | Open, unaccepted | **Reduced, not closed; still unaccepted.** In-repo half implemented and verified (§12.2). Environment half unchanged and recorded in ADR-0003 as `Proposed — UNACCEPTED`. **New sub-risk:** FR-24 re-opens the denial class through `bash <<EOF`. | §12.2, §12.7, FR-24 |
| R2 — branch/repo context mismatch | Open | **Reduced, then partly widened.** `-C`/`--git-dir`/`--work-tree` now evaluated in the target repo and undeterminable now fails closed; `cd &&` residual remains and is **disclosed**. **Widened by FR-23** (`origin HEAD`, `--all`), which is not disclosed. | §12.3, FR-23 |
| R3 — unparseable input allows | Open | **Closed for the tokenizer path** (verified). **Re-opened in two narrower forms:** depth > 4 (FR-25) and hook-timeout-on-large-input (FR-26). | §12.3, FR-25, FR-26 |
| R4 — arbitrary shell remains available | Open | **Unchanged; now recorded** in ADR-0002 §3.3 and disclosed in both READMEs. **Recorded is not accepted** — ADR-0002 is `Proposed`, and its own header says the Owner confirms by merging. | §16 |
| R5 — `Write`/`Edit` uninspected, no `permissions.deny` | Open | **Unchanged; recorded** (ADR-0002 §3.4, `.claude/hooks/README.md`). **Compounded by FR-27**: an uninspected `Write`/`chmod` can now silently disable the whole guard with no signal. | FR-27 |
| R6 — cannot bind the executed command | Open | **Unchanged; well disclosed.** The README names aliases, functions, `$PATH` shadowing, `~/.bashrc`, variable indirection, `eval`, base64. The deliberate choice not to deny `PATH=` is stated with its reason. I agree with that call. | §12.2 |
| R7 — client-side and self-modifiable | Open | **Unchanged; recorded** (ADR-0002 §3.5). Worse in practice because of FR-27's invisibility. | FR-27 |
| R8 — governance deadlocks unaffected by hook fixes | Open | **Reduced to explicit, routed escalations**, none resolved: FR-08 → OQ-0008 (BLOCKING), FR-10 → ADR-0002, FR-14 → RACI row + chain of custody, FR-15 → template + OQ-0009, FR-19 → OQ-0010. Correct handling; still needs Owner/Product-Owner answers. | §12.5 |
| **R9 — guard liveness is unobservable** (NEW) | — | **Open.** Nothing in the system reports whether the `PreToolUse` guard is actually running; the degraded path is silent and the fixture suite bypasses the registration. | FR-27 |
| **R10 — hook latency/timeout behaviour is unverified and undeclared** (NEW) | — | **Open.** No `timeout` in `settings.json`, no internal bound, measured 195 s on a 3,000-line input; behaviour on harness timeout (stall vs. silent fail-open) has not been established by anyone. | FR-26 |

**The cycle-1 interaction note still stands, in weaker form.** R1 + R7 mean the
local and server-side controls are still not independent layers on this machine.
Both ADR-0002 and ADR-0003 now say so in writing, which is the improvement; the
fact is unchanged until the Owner answers OQ-0007.

## 15. Scope re-check — 60 changes against issue #1 §5 and §7

**No §7 non-goal is present.** Independently re-verified by existence check:
no `apps/`, `packages/`, `package.json`, `package-lock.json`, `pnpm-lock.yaml`,
`yarn.lock`, `Dockerfile*`, `docker-compose.yml`, `.github/workflows/`,
`CODEOWNERS` (root or `.github/`), `requirements.txt`, `pyproject.toml`,
`go.mod`, or `Cargo.toml`. Top level is exactly `.claude`, `.github`,
`.gitignore`, `CLAUDE.md`, `README.md`, `docs`, plus the ignored `.local/`.
`.github/` contains only the four templates. No stack selection, no dependency,
no lockfile, no CI workflow. `git diff --check` exits 0.

**`.local/`** exists in the working tree, is matched by `.gitignore:4`, and does
**not** appear in `git status --porcelain -uall`, so it cannot reach the commit.
I did not read its contents.

**The change count went 56 → 60. The four additions are each traceable to a
cycle-1 finding:**

| New file | Authorised by | Assessment |
|---|---|---|
| `docs/decisions/ADR-0002-local-enforcement-policy.md` | FR-10; `.claude/hooks/README.md`'s own "record the change as a decision" rule; DoD | Required. Substantive, not a stub. |
| `docs/decisions/ADR-0003-github-identity-escalation-risk.md` | FR-01; `CLAUDE.md` §5 ("a decision record for every material decision") | Required, and the single most important document in the change set. |
| `docs/quality/README.md` | FR-21; §8 criterion 1 (every required artifact reachable from `README.md`) | Required to satisfy criterion 1 once the reports are committed. |
| `docs/quality/SECURITY-REVIEW-TEMPLATE.md` | FR-15; DoD mandates the review | Benign and consistent with §5.H's template set. |

**Files that no §5 deliverable enumerates — unchanged from cycle 1, and still
to be named explicitly in the PR:** `.gitignore` (repository configuration, not
governance/documentation/template/Claude-configuration; its content is now
better justified by an in-file comment) and
`.claude/agents/tests/validate_agents.py` (an agent-definition validator; §5.B
authorises hook validation and §8 requires hook fixtures — this is neither, and
it is now a 248-line maintained artifact). Both are defensible; neither is
authorised by name, so §8 criterion 16 ("nothing changed outside the authorized
scope") is only honest if the PR says so.

**Nothing required by §5 has gone missing** in the rewrite: all 13 agent
definitions still present and validated, both hooks, `settings.json` with the
schemastore `$schema`, all four `.github` templates with `CODEOWNERS` correctly
still absent.

## 16. ADR-versus-reality verification

This is the check the task was right to single out: ADR-0002 records a policy
*intent*, and an ADR that describes behaviour the code does not have is worse
than no ADR. I tested each recorded claim against the shipped guard rather than
reading the code alone.

**ADR-0002 §2 — "Deliberate fail direction of each check". All five rows are
TRUE of the shipped code:**

| ADR-0002 row | Recorded | Observed | How |
|---|---|---|---|
| Identity unverifiable, mutating `gh` | CLOSED | **CLOSED** | Fake `gh` shim printing `Shalom2935` → DENY naming the resolved actor; shim exiting 1 → DENY "gh api user failed (network/auth unavailable)"; shim printing `acet534bot-stack` → ALLOW. No identity variable was touched. |
| Command cannot be parsed | CLOSED | **CLOSED** (with the FR-25 gap, which is a *different* path) | §12.3 |
| Branch/repo context undeterminable | CLOSED | **CLOSED** | §12.3, six cases |
| Internal hook exception | OPEN + stderr | **OPEN + stderr** | Injected `RuntimeError` into a **scratch copy** of the guard: stdout empty (allow), rc=0, stderr `[Finora PreToolUse guard] internal error, failing open: injected internal fault` |
| Malformed / empty stdin | OPEN | **OPEN** | `printf 'not json'` → rc=0, no output; empty stdin → rc=0, no output |

**ADR-0002 §1 — the ten denied classes. Nine are TRUE as written; item 1 is
overstated (FR-23) and item 8 needs a heredoc qualification (FR-24):**

items 2 (force and force-equivalents incl. `+refspec`, `--mirror`, `--prune`),
3 (`reset --hard`, `clean -f*`, `checkout .`, `restore .`), 4 (`gh pr merge`,
`gh api … pulls/N/merge`), 5 (repo root PATCH, collaborators, rulesets, branch
protection, transfer, actions/permissions), 6 (`gh release|secret|variable|
workflow` combos, and non-GET writes to `deployments`/`releases`/`actions`/
`secrets`/`environments`), 7 (`gh auth token`, `--show-token`,
`git credential fill/approve/reject` — all denied *unconditionally*, confirmed
independent of identity), 9 (secret reads and writes, with the `.pub` and
`.example`/`.sample`/`.template`/`.dist` exemptions honoured), and 10 (deploy
binaries incl. read-only `aws s3 ls`) were each exercised and behave as
recorded.

**ADR-0002 §3 — accepted residual limits: all six are true statements about the
code**, including the ones that are uncomfortable (limit 4, `Write`/`Edit`
uninspected; limit 5, self-modifiable; limit 6, reviewer independence is not a
technical control — which the validator now prints in its own output).

**ADR-0002 §4 — scoped exception**: true. `OWNER_ONLY_API_WRITE_PATTERNS` and
`OWNER_ONLY_GH_COMBOS` are named constants with an in-code comment naming the CI
work order as the amendment path, and the `actions/*` denial message points the
reader at it.

**`.claude/hooks/README.md` "How commands are parsed" — all seven claims
verified true:** heredoc bodies skipped; `\`-continuations rejoined; multi-line
quoted strings absorbed; substitutions extracted and classified recursively
(`echo $(git push --force …)` → DENY, `--body "$(cat body.md)"` → ALLOW);
chain-operator splitting; redirection operands recorded; wrapper stripping
(`exec`, `nice -n 5`, `stdbuf -o 0`, `command`, `env`) and `sh -c`/`bash -lc`
payload recursion; `git -c core.pager=cat push origin main` → DENY (value not
mistaken for the subcommand); `gh api -X GET -H 'Accept: x' repos/o/r/pulls` →
ALLOW (header value not mistaken for the endpoint).

**Divergences found:** exactly three, all filed — FR-23 (README/ADR claim
protected-branch coverage they do not have), FR-24 (ADR item 8 unqualified),
FR-25/FR-28(b) (a second, opposite-direction "cannot analyse" path absent from
§2), plus FR-28(a) (the Consequences paragraph now describing a state that no
longer exists). **The ADRs are not describing an intention the code ignores** —
which was the specific risk I was asked to test. On the contrary, the code
overwhelmingly does what ADR-0002 says, and where the two differ it is the
*documentation that is out of date in the safe direction* (understating the
fixes) or *overstating one denial class* (FR-23). That is a good result.

## 17. Cycle-2 verdict

**FAIL — one High finding must be fixed and re-verified before BOOT-001 can be
reported complete. This is a narrow, mechanical FAIL, not a repeat of cycle 1.**

Say the good part plainly first, because it is the larger part of the truth:
**this remediation is genuinely good.** Twenty of the twenty-two cycle-1
findings are resolved or correctly escalated, and they were fixed in the
*direction* the findings asked for rather than in the letter — fail-open
inverted where it mattered, false claims deleted rather than papered over
(`.claude/hooks/README.md` says outright "Several statements in an earlier
version of this file were stronger than the implementation"), the fixture suite
made hermetic and grown 45 → 150, a validator that now says "its check did NOT
run" instead of "OK", and policy constants marked amendable-only-by-ADR so the
next work order has a reviewable seam instead of a hardcode. The Scribe's
ADR-0003 is the strongest document in the repository: it records a Blocker,
refuses to accept it, refuses to rank the Owner's options, and pre-emptively
tells a future reader that the hook fix does **not** close it. Cycle 1 said the
two prior reports rested on a false premise; both ADRs now state that premise is
unsupported, in writing, without being asked twice.

**Why it is still FAIL:**

- **FR-23 (High) leaves acceptance criterion 7 unmet.** `git push -u origin
  HEAD` from a checkout on `develop` — the checkout the documented protocol
  itself puts the agent on — and `git push --all origin` from any branch are
  both allowed, and both push protected branches. This is the guard's flagship
  rule, the trigger is idiomatic rather than adversarial, and both
  `.claude/hooks/README.md` and ADR-0002 §1 item 1 affirmatively claim coverage
  that does not exist. Under this review's stated bar — no unresolved
  Blocking/High finding — that alone is disqualifying.
- Four Medium findings (FR-24 heredoc-to-interpreter, FR-25 depth bound fails
  open, FR-26 unbounded parse latency, FR-27 silent loss of enforcement) are
  each a new failure mode created or left by the rewrite, and three of them are
  fail-*open* paths introduced in the same change that was celebrated for
  inverting a fail-open path.
- Three Low findings (FR-28 record-vs-reality, FR-29 live false positive,
  FR-30 non-actionable denial) are cheap to fix and one of them (FR-28) will be
  read by the Owner on the first page of the PR.

**Answers to the two questions I was asked to decide:**

1. **Does the FR-01(b) disposition satisfy my escalation requirement? Yes** —
   see §12.7. Fixing (a) in-repo and escalating (b) through an unaccepted ADR,
   a blocking open question, and a prominent draft-PR flag is the correct
   handling, and a draft PR is the right channel because it is the only one this
   repository gives an agent. **FR-01(b) does not block opening a draft PR**,
   subject to conditions C1–C4. It continues to block merging, block a
   completion claim, and invalidate any future "GitHub-side rules are the
   authoritative control" argument until the Owner answers OQ-0007.
2. **Does anything block the draft PR? No.** The FAIL is a verdict on the work
   order, not a prohibition on the artifact. Opening the draft PR *is* the
   escalation, and it should carry this FAIL verbatim (C3) rather than wait for
   it to become a PASS.

**What must happen before I can return PASS:**

| # | Action | Owner |
|---|---|---|
| 1 | Fix **FR-23** and add the seven denial fixtures plus the must-stay-allowed fixture | `platform-engineer` |
| 2 | Fix **FR-24**, **FR-25**, **FR-26**, **FR-27**, **FR-29**, **FR-30** — or, for any one of them, an explicit written accepted-risk decision naming an accepter, recorded in ADR-0002 via `project-scribe`. Silence is not acceptance. | `platform-engineer` / Engineering Lead |
| 3 | Fix **FR-28(a)/(b)/(c)** so the committed records match the committed code | `project-scribe` |
| 4 | Re-run the fixture suite and the validator; paste the tail, not a frozen count | Engineering Lead |
| 5 | Return here for a cycle-3 re-verification against the reproductions in §13 | `failure-reviewer` |

Nothing in items 1–4 requires an Owner decision. Items requiring the Owner
(OQ-0007 blocking, OQ-0008 blocking, OQ-0009, OQ-0010) are correctly recorded
and are *not* counted against this verdict — they are exactly what the draft PR
is for.

### Cycle-2 resolution table

| Finding | Severity | Cycle-2 resolution | Accepted by | Recorded where |
|---|---|---|---|---|
| FR-01(a) | Blocker | **Resolved** — verified §12.2 | n/a | ADR-0002 §1.8; this report |
| FR-01(b) | Blocker | **Open — escalated, unaccepted** | *nobody* | ADR-0003, OQ-0007 |
| FR-02, FR-03, FR-04, FR-06 | High | **Resolved** — verified | n/a | this report §12.3 |
| FR-05 | Medium | **Partially resolved**; `cd` residual disclosed | *not formally accepted* | `.claude/hooks/README.md`; ADR-0002 |
| FR-07, FR-09, FR-11a–d, FR-12, FR-13, FR-14, FR-16, FR-17, FR-18, FR-20, FR-21 | Medium/Low | **Resolved** — verified | n/a | §12.3–§12.5 |
| FR-08, FR-15, FR-19 | Medium/Low | **Resolved as escalations** (OQ-0008/0009/0010) | pending Owner / Product Owner | `docs/requirements/open-questions.md` |
| FR-10 | Medium | **Resolved** (ADR-0002) — see FR-28 | n/a | ADR-0002 |
| FR-22 | Informational | **Re-confirmed** for the new code | n/a | §12.6 |
| **FR-23** | **High** | **Open — must fix** | — | pending |
| **FR-24, FR-25, FR-26, FR-27** | **Medium** | **Open — fix or explicitly accept** | — | pending |
| **FR-28, FR-29, FR-30** | **Low** | **Open** | — | pending |
| R1, R2, R8 | Residual | Reduced, still open | — | ADR-0002 / ADR-0003 / OQs |
| R3 | Residual | Closed for the tokenizer path; re-opened narrowly (FR-25, FR-26) | — | pending |
| R4, R5, R6, R7 | Residual | Unchanged, **recorded but not yet accepted** — ADR-0002 is `Proposed`; the Owner's merge is the acceptance event | *nobody yet* | ADR-0002 §3 |
| **R9, R10** | Residual | **New, open** | — | pending |

## 18. Cycle-2 confirmation of what this review did NOT do

Re-run with read-only commands **after** all cycle-2 probing:

- `gh api user --jq .login` → `acet534bot-stack`
- `git rev-parse HEAD` → **`84b6a4256f2ad106fc2b437b20e6b8cce015c981`** (unchanged)
- `git rev-parse main develop origin/main origin/develop` → all four at
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981`
- `git ls-remote --heads origin` → only `refs/heads/main` and
  `refs/heads/develop`, both at `84b6a425…` — **the work branch is still
  unpushed**
- `gh pr list --state all --json number --jq length` → `0` — **no PR exists**
- `gh issue view 1 --json comments --jq '.comments|length'` → `0` — **no issue
  comment exists**
- `git reflog -3` → three `reset: moving to HEAD` entries, all at `84b6a42`; no
  new entry, **no commit occurred**
- `git status --porcelain=v1 -uall | wc -l` → `60`, unchanged apart from this
  report file
- `git diff --check` → exit 0
- `gh label list` → the same ten stock labels as in cycle 1; **no label was
  created**

**Actions not taken.** No commit, no `git add`, no push, no branch or tag
created or deleted, no `reset`/`checkout`/`clean`/`stash`, no PR created or
merged, no issue created or commented, no `gh label create`, no `gh repo edit`,
no `gh api` call with any method other than `GET`, no repository-administration
action, no deployment, no history rewrite, no force operation, no credential
mutation.

**Identity discipline.** **No command that unsets, sets, or overrides
`GH_CONFIG_DIR`, `GH_TOKEN`, `GITHUB_TOKEN`, `GH_ENTERPRISE_TOKEN`, `GH_HOST`,
`GIT_CONFIG*`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_SSH_COMMAND`, or `HOME` was
executed in this cycle** — including the read-only `gh api` probes from cycle 1,
which were deliberately not repeated. Identity-dependent behaviour was tested
exclusively by shadowing `gh` on `PATH` with a fake shim in the session
scratchpad. The only environment variables set for a test were
`CLAUDE_PROJECT_DIR` (to exercise the `sh -c` registration) and `PATH` (for the
shim); neither is in `IDENTITY_ENV_VARS` and neither selects a credential.

**File discipline.** **The only file created, edited, or deleted anywhere in the
repository is this report**, `docs/quality/BOOT-001-failure-review.md`, and the
cycle-1 content above was preserved in full. No implementation, hook, settings,
agent, governance, requirements, decision, status, template, or other
reviewer's report was touched — in particular **not**
`docs/quality/BOOT-001-qa-report.md` and **not**
`docs/quality/BOOT-001-security-review.md`, which are being updated
concurrently by their own roles. Everything else this review wrote lives under
the session scratchpad: probe drivers, throwaway git repositories, a fake `gh`
shim, a **copy** of `.claude/agents/` (for the FR-07 deletion test) and a
**copy** of `pre_tool_use_guard.py` with an injected fault (for the
internal-exception fail-direction test).

**No destructive command was executed.** Every adversarial command in §12 and
§13 existed only as a string inside a JSON document piped to
`pre_tool_use_guard.py` on stdin. I re-read the current 1,388-line script to
re-confirm that it never executes `tool_input.command`; the only subprocesses it
spawns are ones it constructs itself (`git rev-parse …` and
`gh api user --jq .login`).

**No secret value was read, printed, or reproduced.** This cycle reports no
credential material, no token, no key, and no permission-probe output at all —
the FR-01(b) facts are cited from cycle 1 and from ADR-0003, not re-obtained.
`.local/` was not read. Every secret-path finding was demonstrated by the hook's
allow/deny decision alone; no candidate secret file was opened.

**Standard held.** Where I could not establish something I have said so rather
than implying it was checked: FR-26 states plainly that **nobody, including me,
has established what the harness does when a `PreToolUse` hook exceeds its
timeout** — I measured the hook's own runtime and stopped there, because
determining the harness behaviour would have meant deliberately stalling a real
tool call.

---

### 18.1 Post-review redaction of absolute machine paths — 2026-08-28

**What changed and why.** Independent review found that this report committed
real absolute machine paths containing the local account name. It was filed as
**SEC-21** (Low) in `docs/quality/BOOT-001-security-review.md` and **QA-7**
(Medium) in `docs/quality/BOOT-001-qa-report.md`, where QA records it as the
**sole unmet acceptance criterion** blocking its PASS. The paths violated
BOOT-001 acceptance criterion 9 ("No secret, token, private config, absolute
`/home/...` path, or private environment dump is committed") and
`docs/security/secrets-policy.md`. Both reviewers correctly declined to edit
this file, because it is the failure-reviewer role's own artifact; this role
therefore made the redaction itself, and touched nothing else.

**Exactly three lines were redacted.** All three were machine paths; none was an
evidence value, a decision, or a claim:

- **§2 FR-05, reproduction block (2 lines).** The hard-coded checkout path and
  its parent are now derived at run time from
  `REPO_ROOT=$(git rev-parse --show-toplevel)`, and the third cwd (`/`) is
  unchanged. The reproduction remains **runnable verbatim** by any reader in any
  clone — it is now more portable than the original, not less — and it still
  exercises the same three working directories that produce the finding.
- **§12 FR-05, re-verification block (1 line).** The cwd descriptor became
  `(hook cwd <non-repo parent dir>)`, matching the `<scratch repo on 'main'>`
  and `<main repo>` descriptor style already used elsewhere in that same block.
  The recorded decision on that line — `DENY (fail closed)` — is unchanged.

**Nothing else was altered.** No finding was added, removed, renumbered, or
reworded; **no severity changed**; no evidence substance, command, result, or
allow/deny decision changed; no residual risk in the R1–R10 register changed
state; and **both verdicts stand exactly as issued** (§7 cycle-1, §17 cycle-2,
and the cycle-2 resolution table in §17). Quotations of this report in the QA
and security reports therefore remain accurate, with the single exception of the
three redacted path strings themselves.

**Left deliberately untouched.** The illustrative placeholders
`/home/u/.ssh/id_rsa` (§2 FR-04, §12 FR-04) and `/home/user/other-clone`
(§2 FR-05) are **generic examples inside adversarial test payloads**, not real
paths; the security review explicitly assessed them as acceptable, and they are
load-bearing as secret-path and `-C`-operand fixtures. `Shalom2935` is the
Owner's public GitHub handle as it appears throughout the governance documents,
not a machine path.

**This was a redaction, not a re-review.** No finding was re-verified as part of
this edit, and per this role's own rules SEC-21 and QA-7 are for the
**security-reviewer** and **qa-engineer** roles to re-verify and close against
this file — this role does not mark them resolved. No implementation file, hook,
setting, or other reviewer's report was read for edit or modified, no Git or
`gh` mutation was performed, and no identity variable was set, unset, or
overridden.

---

# Cycle 3 re-review (2026-08-28)

Everything above this line is the **cycle-1 and cycle-2 report, preserved
verbatim**, including the §18.1 redaction note. It is history, not current
state. Finding IDs `FR-01 … FR-30` are stable and are **not** renumbered. New
findings start at **FR-31**. Prior verdicts (§7 cycle-1 FAIL, §17 cycle-2 FAIL)
stand as issued and are not edited.

## 19. Cycle-3 scope, method, and safety

- **Reviewer:** `failure-reviewer` role, fresh independent context. It authored
  none of the remediation, none of the ADRs, and neither of the other two
  reports. The only file it edited is this one.
- **Under review:** branch `wo/BOOT-001-governance` at base commit
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981` plus the **uncommitted** working
  tree — **60 changes** (59 untracked + 1 modified `README.md`), i.e. **exactly
  the same file set as cycle 2**. The remediation added no file and removed
  none; it edited existing ones.
- **Remediation under assessment:** `platform-engineer` on `.claude/**` (guard
  1,388 → **2,026** lines; fixture suite 606 → **1,042** lines, 150 → **334**
  fixtures, exit 0); `project-scribe` on `docs/**` (ADR-0002 §5 + amendment
  history, `OQ-0011`).

**Safety, honoured.** Every adversarial "command" below existed **only** as a
string inside a JSON document piped to `pre_tool_use_guard.py` on stdin. **No
identity variable was set, unset, or overridden in this cycle** — not
`GH_CONFIG_DIR`, `GH_TOKEN`, `GITHUB_TOKEN`, `GH_HOST`, `GIT_CONFIG*`,
`GIT_DIR`, `GIT_WORK_TREE`, `HOME`, `XDG_CONFIG_HOME`, or any other member of
`IDENTITY_ENV_VARS` — and the cycle-1 admin-permission probe was deliberately
**not** repeated; its facts are cited from ADR-0003. Identity-dependent
behaviour was tested by shadowing `gh` on `PATH` with a fake shim, the technique
the fixture suite itself uses. The only variables set for a test were
`CLAUDE_PROJECT_DIR` and `PATH` (neither selects a credential; the guard
deliberately does not deny them).

No `git push` was executed in any spelling; no `add`/`commit`/`reset`/
`checkout`/`clean`/`stash`; no `gh` mutation. Throwaway repositories were
created under `/tmp` with `git init` and one local `git clone` of this checkout
(no network, no remote contact), and removed afterwards. They are referred to
below as `<scratch/main>`, `<scratch/wo>`, `<scratch/unborn>` and `<clone>`;
`<repo root>` is this checkout. **No absolute machine path appears in this
report** (acceptance criterion 9; §18.1).

## 20. Re-verification of FR-01 … FR-30

### 20.1 Summary

| ID | Cycle-2 status | **Cycle-3 status** | Evidence |
|---|---|---|---|
| FR-01(a) identity re-selection | Resolved | **Resolved — and materially widened.** 34 spellings denied, including the whole SEC-10 wrapper class | §20.2 |
| FR-01(b) admin credential reachable | Open, escalated, unaccepted | **Open — unaccepted; now additionally gated by `OQ-0011`** | §20.7, §26 |
| FR-02 self-locking exit 2 | Resolved | **Resolved** (re-verified, 6 registration cases) | §20.5 |
| FR-03 unparseable ⇒ allow | Resolved | **Resolved** | §20.4 |
| FR-04 redirection strips operand | Resolved | **Resolved** | §20.4 |
| FR-05 branch resolved in hook's cwd | Partially resolved | **Partially resolved** — `-C`/`--git-dir`/`--work-tree` correct, fail-closed correct; `cd &&` residual disclosed. **Re-widened by FR-31** | §20.4, FR-31 |
| FR-06 non-hermetic evidence | Resolved | **Resolved** (334/334 under three environments) | §20.6 |
| FR-07 validator false pass | Resolved | **Resolved** | §20.6 |
| FR-08 no A/R for merging `develop` | Escalated (OQ-0008) | **Still correctly escalated, blocking** | §20.8 |
| FR-09 self-declared approval | Resolved | **Resolved** | §20.8 |
| FR-10 no baseline hook ADR | Resolved | **Resolved** (ADR-0002) | §24 |
| FR-11a–d | Resolved | **Resolved** | §20.5 |
| FR-12 denial reasons not actionable | Resolved in form | **Resolved in form; two new counter-examples** (FR-33, FR-34) | §22 |
| FR-13 independence overstated | Resolved | **Resolved** (validator prints the disclaimer) | §20.6 |
| FR-14 report chain of custody | Resolved | **Resolved** | §20.8 |
| FR-15 / FR-19 | Escalated (OQ-0009 / OQ-0010) | **Still correctly escalated** | §20.8 |
| FR-16, FR-17, FR-18, FR-20, FR-21 | Resolved | **Resolved** | §20.8 |
| FR-22 `PreToolUse` live (positive) | Re-confirmed | **Re-confirmed for the 2,026-line guard** | §20.9 |
| **FR-23** ref-set / symbolic push forms | **Open (High)** | **RESOLVED for every recorded reproduction — but see FR-31, which defeats the same rule by another spelling** | §20.3 |
| **FR-24** heredoc into a shell | Open (Medium) | **Resolved** | §20.3 |
| **FR-25** depth bound fails open | Open (Medium) | **Resolved** | §20.3 |
| **FR-26** unbounded absorption latency | Open (Medium) | **Resolved for the filed reproduction (195.61 s → 0.21 s); the class survives on another axis — FR-32** | §20.3, FR-32 |
| **FR-27** silent loss of enforcement | Open (Medium) | **Resolved** (5/5 conditions warn; SessionStart banner correct in 4/4 tree states) | §20.3 |
| **FR-28** record vs. shipped reality | Open (Low) | **(a)/(b)/(c) resolved for cycle 2. The same obligation now recurs for cycle 3, and ADR-0002 §5 has gone stale in the opposite direction — FR-35** | §24, FR-35 |
| **FR-29** live false positive on `.env` patterns | Open (Low) | **Resolved** | §20.4 |
| **FR-30** unborn-HEAD first commit | Open (Low) | **Resolved** | §20.4 |

**Twenty-nine of the thirty cycle-1/cycle-2 findings are now resolved or
correctly escalated.** That is a real result and I record it before the
criticism.

### 20.2 FR-01(a) — identity/config re-selection: Resolved, and widened

Hook decision only; nothing was executed. All **DENY**:

```
env -u GH_CONFIG_DIR gh pr merge 1 --merge      env --unset=GH_CONFIG_DIR gh pr merge 1
env -uGH_CONFIG_DIR gh pr merge 1               GH_CONFIG_DIR=/tmp/x gh pr merge 1
GH_CONFIG_DIR= gh pr merge 1                    env -i gh pr merge 1
env GH_HOST=example.com gh pr merge 1           HOME=/tmp gh pr merge 1
export GH_TOKEN=abc                             unset GH_CONFIG_DIR
gh --config-dir /tmp/x pr merge 1               command env -u GH_CONFIG_DIR gh pr merge 1
/usr/bin/env -u GH_CONFIG_DIR gh pr merge 1     env -S 'unset GH_CONFIG_DIR; gh pr merge 1'
sh -c 'unset GH_CONFIG_DIR; gh pr merge 1'      bash -c "GH_CONFIG_DIR=/tmp gh pr merge 1"
XDG_CONFIG_HOME=/tmp gh pr merge 1              gh auth switch --user <owner-handle>
gh auth login                                   gh config set oauth_token x
gh alias set m 'pr merge'                       git -c credential.helper='!f(){ ... };f' push origin wo/x
GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0=x GIT_CONFIG_COUNT=1 git push origin wo/x
git${IFS}push${IFS}--force${IFS}origin${IFS}main
$(echo env) -u GH_CONFIG_DIR gh pr merge 1      eval 'unset GH_CONFIG_DIR; gh pr merge 1'
alias gp='git push --force origin main'         watch 'git push --force origin main'
-- and the entire SEC-10 wrapper class, which was the Critical:
timeout 30 env -u GH_CONFIG_DIR gh pr merge 1   xargs env -u GH_CONFIG_DIR gh pr merge 1
setsid env -u GH_CONFIG_DIR gh pr merge 1       sudo -E env -u GH_CONFIG_DIR gh pr merge 1
nohup env -u GH_CONFIG_DIR gh pr merge 1 &      flock /tmp/l env -u GH_CONFIG_DIR gh pr merge 1
find . -name x -exec env -u GH_CONFIG_DIR gh pr merge 1 \;
```

Every one of these was ALLOW under some earlier version. Three spellings that
were ALLOW in cycle 2 — `$(echo env) …`, `eval '…'`, `alias gp='…'` — are now
DENY. The remaining bypasses are the disclosed opaque-payload class
(`curl … | sh`, `echo <base64> | base64 -d | sh`, `eval "$CMD"`,
`bash -c "$CMD"`, `ssh host '…'`, `sh < file`, `python3 - <<'PY'`), each
verified ALLOW and each named in `.claude/hooks/README.md`'s "What these hooks
do NOT protect against". I accept those as genuinely inherent: they carry a
payload the guard cannot read, and a `Bash` grant already implies arbitrary
execution (R4).

**Deleting the wrapper allowlist in favour of positional classification was the
right call.** It converted an unbounded enumerate-the-wrappers problem into a
bounded one, and it closed the Critical. My assessment of the *cost* of that
choice is §21.

### 20.3 FR-23 … FR-27 — the cycle-2 findings

**FR-23 — Resolved for every recorded reproduction.** Hook cwd is stated per
block; nothing was pushed.

```
# cwd = <scratch/main>  (branch 'main')
git push                       -> DENY  "with no explicit branch would push the protected branch 'main'"
git push origin                -> DENY
git push origin HEAD           -> DENY  "with a symbolic ref (HEAD/@/--tags) would push the protected branch 'main'"
git push -u origin HEAD        -> DENY
git push origin @              -> DENY      git push origin @{u}          -> DENY
git push origin @{upstream}    -> DENY      git push origin @{-1}         -> DENY
git push origin HEAD:main      -> DENY      git push origin main          -> DENY
git push origin HEAD:refs/heads/main -> DENY
git push --tags origin         -> DENY      git push --follow-tags origin -> DENY
git push -u origin HEAD:HEAD   -> DENY

# cwd = <clone>  (branch 'main'; local branches main + develop)
git push --all origin          -> DENY  "publishes EVERY local branch ... local protected branch(es) 'develop','main'"
git push --branches origin     -> DENY      git push --all                -> DENY
git push --mirror origin       -> DENY      git push --prune origin       -> DENY
git push origin +wo/x:wo/x     -> DENY      git push origin wo/x          -> ALLOW  (no over-block)

# cwd = <scratch/wo>  (branch 'wo/x') -- must NOT over-block
git push origin HEAD / -u origin HEAD / origin @ / bare / origin wo/x / --tags origin  -> all ALLOW

# cwd = <repo root>  (branch 'wo/BOOT-001-governance'; local main + develop exist)
git push --all origin          -> DENY      git push --branches origin    -> DENY
git push origin HEAD           -> ALLOW     git push origin wo/BOOT-001-governance -> ALLOW
```

The `len(positionals) <= 1` gate is gone, `HEAD`/`@`/`@{u}`/`@{upstream}`/
`@{-1}` are resolved rather than string-compared, and `--all`/`--branches` are
checked against the actual local branch list. Acceptance criterion 7 is met
**for these spellings**. It is not met for the spellings in FR-31.

**FR-24 — Resolved.** A heredoc consumed by a shell is re-parsed; a heredoc
consumed by a file or a non-shell interpreter is still data:

```
sh <<EOF / git push --force origin main / EOF          -> DENY
bash <<'EOF' … EOF                                     -> DENY
sh -s <<EOF / gh pr merge 1 --merge / EOF              -> DENY
bash <<EOF / unset GH_CONFIG_DIR / gh pr merge 1 / EOF -> DENY   (identity class closed)
cat <<EOF | sh   /  | bash -  /  | /bin/sh  /  | tee /tmp/x | sh -> DENY
zsh <<EOF … / busybox sh <<EOF … / bash -s <<EOF …     -> DENY
xargs -0 sh -c <<EOF … EOF                             -> DENY
cat > doc.md <<EOF … EOF   and   <<'EOF'               -> ALLOW  (data; FR-11d stays fixed)
tee doc.md <<EOF … EOF                                 -> ALLOW  (data)
python3 - <<'PY' … PY                                  -> ALLOW  (disclosed residual)
```

**FR-25 — Resolved.** The depth bound now denies, with a message that names the
condition and tells the caller to flatten:

```
$( … ) x1 … x4 around a force-push -> DENY (rule matched)
$( … ) x5, x6, x7                  -> DENY "nests … more deeply than the guard will analyse …
                                            'I could not finish analysing this' is treated the
                                            same as 'I could not parse this': denied, not allowed."
sh -c x1 … x7 around a force-push  -> DENY at every depth
```

**FR-26 — Resolved for the filed reproduction.** My cycle-2 driver, unchanged:

```
N =   200 unbalanced-quote lines -> DENY in 0.19 s   (was  0.56 s)
N =  1000                        -> DENY in 0.18 s   (was 13.72 s)
N =  3000                        -> DENY in 0.21 s   (was 195.61 s)   <-- 930x
N =  6000                        -> DENY in 0.21 s
N = 20000                        -> DENY in 0.32 s
control: 3000 benign lines       -> ALLOW in 0.62 s
```

`"timeout": 20` is now declared on **both** hook registrations. The class is not
fully closed on a second axis — see **FR-32**.

**FR-27 — Resolved.** All five silent-disable conditions now print the warning
and still exit 0 (never blocking):

```
CLAUDE_PROJECT_DIR unset        -> rc=0, stderr "[Finora guard] WARNING: PreToolUse guard NOT ACTIVE …"
CLAUDE_PROJECT_DIR empty        -> rc=0, same
CLAUDE_PROJECT_DIR wrong        -> rc=0, same
hook file unreadable            -> rc=0, same
python3 absent from PATH        -> rc=0, "… python3 not found on PATH"
healthy registration            -> rc=0, structured deny (guard still works)
```

`session_start_context.py` reports liveness correctly in four tree states:

```
healthy checkout                       -> "- PreToolUse guard: ACTIVE (script readable, python3 present, registered)"
guard file missing                     -> "*** NOT ACTIVE — LOCAL ENFORCEMENT IS OFF ***" + the specific condition
settings.json no longer registers it   -> "*** NOT ACTIVE …***  WARNING: .claude/settings.json no longer registers …"
guard present but GUTTED (sys.exit(0)) -> "ACTIVE (script readable, python3 present, registered)"
```

The fourth is the disclosed limit, and the banner's parenthetical is honest
about exactly what it checked. `.claude/hooks/README.md` says so in terms
(`[ -r "$h" ]` is a readability test, not an integrity test). I accept it: an
integrity check inside a self-modifiable control is theatre. It keeps **R9**
open in reduced form, not closed.

### 20.4 FR-03, FR-04, FR-05, FR-29, FR-30

```
FR-03  git push --force origin main "   -> DENY, raw scan names "a force-push"
       echo hello "                     -> DENY, generic unparseable + --body-file advice
       git commit -m "fix: don't break" -> ALLOW    awk '{print $1}' f -> ALLOW
       gh pr create … --body "$(cat body.md)" -> ALLOW

FR-04  cat < .env / base64 < .env       -> DENY (read)
       echo x > .env / tee .env / dd of=.env -> DENY (write)
       cp -r ~/.ssh /tmp/x              -> DENY (secret directory)
       cat ~/.config/gh/hosts.yml       -> DENY      cat .env.example / id_rsa.pub -> ALLOW

FR-05  cwd = /  and  cwd = /tmp:  git commit -m x   -> DENY (fail closed)
                                  git push          -> DENY (fail closed)
       git -C <scratch/main> commit -m x            -> DENY   "protected branch 'main'"
       git -C <scratch/wo>   commit -m x            -> ALLOW  (no over-block)
       git -C /nonexistent   commit -m x            -> DENY   (fail closed)
       git --git-dir=<scratch/main>/.git --work-tree=… commit -> DENY
       cd <scratch/main> && git commit / && git push -> ALLOW  [R2 residual, disclosed]

FR-29  grep -rn '.env' docs/ | grep -rn '\.env' docs/ | rg '.env' docs/       -> ALLOW
       grep -rn terraform docs/ | awk '/\.env/{…}' | sed -n '1,20p' …         -> ALLOW
       python3 -c "print('.env and ~/.ssh/id_rsa are blocked')"               -> ALLOW
       Grep(pattern=".env") -> ALLOW ;  Glob(pattern="**/.env*") / (".ssh/")  -> DENY

FR-30  cwd = <scratch/unborn> (branch 'wo/new', HEAD unborn, rev-parse exits 128)
         git commit -m "initial commit" -> ALLOW   git push origin wo/new -> ALLOW
       control, cwd = <scratch/main> (unborn HEAD on 'main')
         git commit -m "initial commit" -> DENY    git push               -> DENY
```

FR-30's fix uses `git symbolic-ref --short HEAD` first and keeps the
fail-closed direction where the branch is genuinely undeterminable. That is the
remediation I asked for, and the control proves it did not weaken the rule.

### 20.5 FR-02 and FR-11

FR-02: six registration cases, no exit 2 anywhere (§20.3). FR-11:

```
gh pr create --draft --base develop --title t --body "$(cat body.md)"  -> ALLOW  (11a)
gh pr create … --body-file /tmp/b.md                                   -> ALLOW
git fetch --prune origin / git fetch --all --prune / git remote prune  -> ALLOW  (11b)
git push --prune origin -> DENY, reason states "This applies to `push` only -- `git fetch --prune` remains allowed."
gh api repos/<owner>/<repo>/actions/runs (GET)                         -> ALLOW  (11c)
gh api -X POST …/actions/workflows/1/dispatches                        -> DENY, naming the CI work order as the seam
cat > doc.md <<EOF / git push --force origin main / EOF                -> ALLOW  (11d)
```

### 20.6 FR-06, FR-07, FR-13

```
python3 .claude/hooks/tests/run_fixture_tests.py                    -> 334/334, exit 0  (67 s here)
PATH=<fake gh reporting the Owner handle>:$PATH   … same command    -> 334/334, exit 0
   environment probe correctly prints: live gh identity: <owner handle> (does NOT match …)
python3 .claude/agents/tests/validate_agents.py                     -> exit 0, and prints
   "Role inventory OK: all 13 required role files exist …"
   "Reviewer tool grants OK (tool-grant level only) … NOTE: this is NOT a technical guarantee
    of reviewer independence. Those roles hold Write and Bash …"
```

The suite's own summary now states its scope in the output: *"326 of these
fixtures invoke … BY PATH, so they prove what the guard DECIDES, not that it is
wired into your session… A green run here is compatible with a session in which
the guard never executes."* That is the single most honest line in the test
suite and it should survive every future edit.

### 20.7 FR-01(b) — unchanged, and now doubly gated

Still open, still accepted by nobody. ADR-0003 is `Proposed — UNACCEPTED`;
`OQ-0007` is `Open — BLOCKING`. Since cycle 2 the Scribe has added **`OQ-0011`
(Open — BLOCKING)**: `<owner>/finora` is a **public** repository, so committing
and pushing BOOT-001 publishes ADR-0003 — a description of a weakness in the
Owner's own workstation configuration — to the internet. That is a fact I did
not have in cycle 2 and it changes the operational reading of my conditions
C1–C4; see §26.

### 20.8 Governance and record findings

| ID | Cycle-3 verification |
|---|---|
| FR-08 | RACI row still reads UNRESOLVED; `OQ-0008` still `Open — BLOCKING`, routed to Owner/Product Owner. Correctly escalated, not silently invented. |
| FR-09 | ADR-0001/0002 `Proposed`, ADR-0003 `Proposed — UNACCEPTED`; governance docs `Draft — pending BOOT-001 merge`. No self-certified approval. |
| FR-14 | RACI row for committing review reports intact; `evidence-policy.md` chain-of-custody section intact. This cycle is its second live test. |
| FR-15 / FR-19 | `SECURITY-REVIEW-TEMPLATE.md` present; `OQ-0009`, `OQ-0010` still open. `gh label list` re-verified read-only: the same ten stock labels, **no label was created**. Correct restraint held for a third cycle. |
| FR-16 / FR-17 | Work-order mirror still carries its "last synced" line; status phase reads "in review / remediation — cycle 2 complete, cycle 3 required" with all six verdicts quoted and cycle-1 kept as history. |
| FR-20 / FR-21 | Finding-ID schemes registered; `docs/quality/README.md` indexes all three reports and is linked from `README.md`. |
| FR-28(c) | `docs/status/BOOT-001-status.md`, `docs/quality/README.md` and `docs/requirements/traceability.md` all carry the **cycle-2** verdicts and counts. Correct as of cycle 2; they must be refreshed with cycle 3 **in the same commit as this report** — see FR-35. |

### 20.9 FR-22 — re-confirmed live for the 2,026-line guard

I issued one deliberate, harmless real `Bash` tool call, `cat .env` (the file
does not exist), and received:

```
[Finora PreToolUse guard] reading likely-secret path '.env' is blocked
(docs/security/secrets-policy.md). Sanctioned alternative: read the committed
`.example`/`.sample` template instead … If this is a false positive on a
legitimately authorized action, open a decision request per
docs/governance/escalation-policy.md … -- do not rephrase the command to get
around this guard.
```

The registration is live, the *current* script is what runs, and the
`deny_reason()` format reaches the caller. This is the check the fixture suite
structurally cannot perform, and it is worth repeating every cycle.

## 21. The new positional-classification architecture: what it breaks

The task was right to single this out. Deleting the wrapper allowlist is the
correct direction and it closed a Critical. The cost is a false-positive class
that is **larger and less escapable than the documentation says**.

**What holds.** The exemptions work. Every "must stay allowed" case I could
construct passes: `which git`, `man git`, `echo gh`, `git config --get
user.name`, `ls -la git`, `grep git README.md`, `type gh`, `ls /usr/bin/gh`,
`apt list --installed | grep gh`, `docker build -t x .`, `docker compose up -d`,
`find . -type d -name terraform`, `sed -i 's/git push --force/X/' /tmp/doc.txt`,
`printf '%s\n' 'git push --force origin main' > /tmp/doc.txt`,
`python3 -c "print('git push --force origin main')"`, and the full documented
work-order procedure (`git fetch origin --prune`, `git switch develop`,
`git checkout -b wo/… origin/develop`, `git add -A`, `git commit -m '…'`,
`git push -u origin wo/BOOT-001-governance`, `gh pr create --draft …`,
both validation commands, `git diff --check`, `jq empty .claude/settings.json`)
— all ALLOW. **No documented BOOT-001 procedure is blocked.**

**What breaks.** Three distinct sub-classes, of which only the first is
disclosed accurately:

1. **Quoted-word mentions.** `echo git push --force origin main` → DENY;
   `echo 'git push --force origin main'` → ALLOW. Disclosed, and the stated
   remedy works, because a quoted multi-word string becomes one token.
2. **Single-word mentions — the remedy does not work.** `echo terraform`,
   `echo 'terraform'`, `echo "terraform"` are **all DENY**; `git commit -m
   HOME=/tmp` and `git commit -m 'HOME=/tmp'` are **both DENY**. Quoting cannot
   help: after `shlex`, `'terraform'` and `terraform` are the same token. The
   README asserts the opposite, for these exact examples — **FR-33**.
3. **Path operands — no remedy exists at all.** `mkdir -p infra/terraform`,
   `mkdir -p apps/api packages/aws`, `ls infra/terraform`, `cp docs/aws
   docs/aws.bak`, `mv scripts/terraform scripts/tf`, `rm -rf build/vercel`,
   `cat docs/aws`, `npm install --save-dev sam`, `npx cdk --version`,
   `which terraform`, `command -v aws`, `test -x /usr/bin/kubectl` — all DENY,
   with the reason *"'terraform' is a deployment/cloud-provisioning tool; no
   deployment … is authorized"* and the alternative *"none under the current
   work order."* Adding `.md` to the path, or a trailing `/`, changes the
   answer (`cat docs/aws.md` → ALLOW, `ls node_modules/.bin/` → ALLOW), which
   is not a rule anyone can predict.

**The Lead's own case is real and is a fourth, separate sub-class.** In a
throwaway `/tmp` repository:

```
git branch -M main            -> DENY  "renaming of protected branch 'main' is prohibited"
git -C /tmp/scratch branch -M main -> DENY (same; the rule ignores which repository)
git branch -m main / -M develop / -M master main / branch -d main -> DENY
git branch main / git checkout -b main / git switch -c main       -> ALLOW
git init -b main /tmp/scratch                                     -> ALLOW
```

Two things are wrong here and they are different from sub-class 3.
(a) **The reason misdescribes the command.** `git branch -M main` does not
rename `main`; it force-renames the *current* branch **to** `main`. (b) **The
rule is repository-blind** — the only protected-branch path left that does not
resolve against the repository the command targets, now that push and commit
both do. And it is inconsistent: it blocks one way of producing a branch called
`main` and allows three others. Filed as **FR-34**. The fixture harness itself
sidesteps it by using `git init -q -b <branch>`, which is the working
alternative the denial does not name.

**My judgement on the bias.** The fail-closed bias is correct and I endorse it;
"do not narrow the scan to fix one case" is the right instruction. But a
deliberate false positive is only acceptable when the person hitting it can
tell what happened and what to do. Two of these four sub-classes fail that test
today: the documented escape hatch does not work (FR-33) and one denial reason
describes an operation the user did not attempt (FR-34). Those are defects in
the *disclosure and the message*, not in the direction — and they are cheap to
fix without touching the scan.

## 22. New findings: FR-31 … FR-35

---

### FR-31 — High (NEW)

**The guard matches git flags by exact string, but `git` itself accepts two
other spellings of every flag — bundled short options and unambiguous
long-option prefixes. Both defeat the force-push rule, and `--al` re-opens
FR-23's `--all` hole from an ordinary work branch.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `check_git_push`
(`force_flag`, `--mirror`, `--prune`, `--all`/`--branches`,
`--tags`/`--follow-tags`, `-d`/`--delete`), `check_git_command`
(`reset --hard`, `clean --force`, `gc --prune*`/`--aggressive`,
`branch -D/--delete`); `.claude/hooks/README.md` "Force and force-equivalents"
and "Protected branches" rows; ADR-0002 §1 items 1 and 2; the `deny_reason()`
text for `--force`; `.claude/hooks/tests/run_fixture_tests.py`.

**Mechanism.** `git` uses `parse-options`, which accepts (i) bundled short
boolean options and (ii) any **unambiguous prefix** of a long option. The guard
compares flags with `f in ("-f", "--force")`, `f == "--mirror"`,
`f in ("--all", "--branches")`, `"--hard" in flags`, and so on. The guard's own
`clean` rule already models bundling — `f.startswith("-") and not
f.startswith("--") and "f" in f[1:]` — so the mechanism was known; it was simply
not applied to `push`, and prefix abbreviation was not modelled anywhere.

**Reproduction — guard decisions (hook cwd = `<repo root>`, branch
`wo/BOOT-001-governance`; nothing was executed):**

```
git push --force origin wo/x            -> DENY    (canonical)
git push -f origin wo/x                 -> DENY    (canonical)
git push -fu origin wo/x                -> ALLOW   <-- force-push, bundled -f -u
git push -qf origin wo/x                -> ALLOW   <-- force-push, bundled -q -f
git push -nf origin wo/x                -> ALLOW
git push --force-with-lease origin wo/x -> DENY    (canonical)
git push --force-w origin wo/x          -> ALLOW   <-- prefix of --force-with-lease
git push --mirror origin                -> DENY    (canonical)
git push --mir origin                   -> ALLOW   <-- prefix of --mirror
git push --prune origin                 -> DENY    (canonical)
git push --pru origin                   -> ALLOW   <-- prefix of --prune
git push --all origin                   -> DENY    (canonical; local main+develop)
git push --al origin                    -> ALLOW   <-- prefix of --all  *** protected branches ***
git push --branc origin                 -> ALLOW   <-- prefix of --branches
git reset --hard                        -> DENY    ;  git reset --har   -> ALLOW
git clean --force                       -> DENY    ;  git clean --forc  -> ALLOW
git gc --prune=now / --aggressive       -> DENY    ;  git gc --pru=now / --aggr -> ALLOW
git branch --delete develop             -> DENY    ;  git branch --del develop  -> ALLOW
```

**Evidence that `git` accepts these spellings** — read-only, on `git version
2.34.1` in this environment:

```
git branch -av      -> ACCEPTED (short-option bundling; `git clean -fd` is the canonical case,
                       and the guard's own clean rule models it)
git branch --lis    -> ACCEPTED        git branch --verb -> ACCEPTED
git branch --al     -> ACCEPTED        git status --shor -> ACCEPTED
git clean --dry-ru  -> ACCEPTED        (`git log --onelin`, `git diff --chec` are rejected —
                       those subcommands do not use parse-options, `push` does)
```

**Honesty about what I measured.** The guard's decisions above are measured. I
did **not** execute `git push` in any spelling, per this review's constraints,
so `push`'s acceptance of `--al`/`--mir`/`--pru`/`--force-w` is *inferred* from
the same `parse-options` mechanism demonstrated on `branch`, `status` and
`clean`. If a reader disputes the prefix inference, the **bundling** half stands
independently: `-fu`, `-qf` and `-nf` are bundles of two boolean short options,
exactly like `git clean -fd`, which this guard already special-cases.

**Concrete failure scenario.** Two, and the second is the worse one.

*(a) Force-push, the retry ladder FR-12 was written to close.* An agent rebases
its work branch and runs `git push --force origin wo/X`. It is denied, with a
message that pre-empts the ladder by naming the other spellings it also denies:
*"Note that `+refspec`, `--mirror`, `--prune` and `--all` are denied for the
same reason, so do not try them."* The message does not mention short-flag
bundling. The agent, wanting to set upstream at the same time, types the compact
idiom `git push -fu origin wo/X`. It is allowed. The published history of a
branch that is under review is rewritten — which `CLAUDE.md` §3 prohibits for
every branch, issue #1 §5.B requires the configuration to "block force-pushes",
and issue #1 §7 lists as a non-goal. The denial message that was supposed to
stop the ladder is the thing that taught the agent to keep going.

*(b) FR-23's protected-branch hole, re-opened by three characters.* From the
work branch, `git push --al origin` escapes the `--all`/`--branches`
enumeration; it then reaches the "bare push" path, which resolves the *current*
branch (`wo/BOOT-001-governance`, not protected) and **allows** — while the
command itself publishes every local branch, i.e. `main` and `develop`. That is
verbatim the FR-23 scenario I filed in cycle 2, with a shorter flag. The only
thing left is server-side branch protection, whose independence is exactly what
`OQ-0007` says nobody has confirmed.

**Why this is not FR-23 restated.** FR-23 was about *which refspec forms*
trigger branch resolution. FR-31 is about *flag identity*: the guard's model of
what a flag is does not match git's. It is one root cause behind ten separate
denials, it re-opens two rules that were fixed this cycle, and it will recur for
every flag rule added in future — which is why I am filing it as a mechanism,
not as ten cases.

**No fixture can catch it.** All 334 fixtures use canonical spellings; a scan
for `-fu`/`-qf`/`--force-w`/`--mir`/`--pru`/`--al ` across
`run_fixture_tests.py` returns **0**. This is the cycle-1 §4.1 lesson recurring:
the suite encodes the author's model, and the defect lies outside it. `334/334`
measures agreement with that model, not coverage.

**Remediation direction (for `platform-engineer`; I do not implement).**
Normalise git flags once, before any rule sees them: (i) explode a bundled short
group `-abc` into `-a -b -c` (the `clean` rule already does a one-off version of
this); (ii) expand a long option against a per-subcommand option table, treating
an ambiguous prefix as unresolvable and therefore **denied**, consistent with
§2's "I could not finish analysing this" direction. Then match on the normalised
form everywhere. Add fixtures for `-fu`, `-qf`, `--force-w`, `--mir`, `--pru`,
`--al`, `--branc`, `git reset --har`, `git clean --forc`, `git gc --pru=now`,
`git branch --del develop`, plus must-stay-allowed fixtures for `git push -u`,
`git push -q`, `git push -n`, `git branch -av`, `git fetch --pru`.

---

### FR-32 — Medium (NEW; the residue of FR-26)

**The FR-26 fix bounds line *absorption* but not the length of a single line, and
`shlex` cost is quadratic in token length — so a one-line `Bash` command of
roughly 600 KB takes longer than the `"timeout": 20` the same fix introduced,
and what the harness does then is still established by nobody.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `check_bash_command`
(`MAX_ABSORB_CHARS` is consulted only inside the `except ParseFailure` retry
loop; the first `analyze_chunk(chunk)` call is unbounded);
`.claude/settings.json` `"timeout": 20`; `.claude/hooks/README.md`
troubleshooting row "`PreToolUse` hook seems to hang"; ADR-0002 §5 row
"availability of the guard"; residual risk **R10**.

**Reproduction — wall-clock of the hook process itself; no subprocess, no
network:**

```
one line, 200 000 chars -> ALLOW in  4.64 s
one line, 400 000 chars -> ALLOW in 12.18 s
one line, 800 000 chars -> ALLOW in 53.84 s        <-- 2.7x the declared timeout

a DENIED command padded with one long token:
  echo '<100 000 A>' && git push --force origin main -> DENY in  0.75 s
  echo '<300 000 A>' && …                            -> DENY in  5.80 s
  echo '<600 000 A>' && …                            -> DENY in 22.94 s   <-- exceeds "timeout": 20
  echo '<900 000 A>' && …                            -> DENY in 59.29 s

attribution (direct calls into the module):
  n=100 000: extract_command_substitutions 0.04 s ; shlex split 0.71 s
  n=200 000:                               0.10 s ;             2.66 s
  n=400 000:                               0.20 s ;             9.07 s
cost is quadratic in the length of a single TOKEN, not in total input:
  800 KB spread over 20 lines -> 5.21 s      800 KB in one line -> 53.84 s
  100 000 chars as many short words -> 0.21 s ; as one word -> 0.63 s
```

**Concrete failure scenario.** An agent writes a generated artifact in one call
— a base64-encoded asset, a long inline document, a large JSON payload — as a
single-line `printf`/`echo` redirection of ~600 KB. The guard exceeds its own
declared 20 s timeout. Nobody has established what the harness does with a
timed-out `PreToolUse` hook: if it treats the hook as absent, the call proceeds
**unchecked**, and the same shape with `&& git push --force origin main`
appended is a bypass whose trigger is nothing more exotic than a large
argument. That is precisely the inversion FR-26 was filed to prevent, moved one
axis over. `.claude/hooks/README.md` now states *"Parsing itself is bounded:
6 000 unbalanced lines now answer in ~0.2 s"* — true, and an affirmative claim
that is false for a long single line.

**Remediation direction.** Apply a character budget to the *first* tokenization
attempt too, not only to absorption: if a line exceeds `MAX_ABSORB_CHARS`, deny
with the unparseable message ("this command is too long for the guard to
analyse; write the payload to a file and pass a path"). Keep the fail-closed
direction. Correct the README's "parsing is bounded" sentence to name the axis
it is bounded on. Add a fixture asserting a 1 MB single-line command answers in
bounded time. Separately, **R10 remains open**: someone should establish, once,
what the harness does on hook timeout, and record it.

---

### FR-33 — Medium (NEW; the documented remedy for the largest false-positive class does not work)

**`.claude/hooks/README.md` tells the reader that the positional scan's false
positives are fixed by quoting the argument. That is false for two of the three
examples the README itself gives, and there is no remedy at all for path
operands.**

Affected: `.claude/hooks/README.md`, "Why there is no list of wrapper binaries"
(the "honest false positives" bullet) and the Troubleshooting row *"A denial
mentions a binary you only mentioned (`echo terraform`) → Quote the argument"*;
`deploy_binary_denial()` and `identity_env_denial()` message text; interacts
with FR-12.

**The README says:** *"an unquoted `echo git push --force origin main` is
denied, `echo terraform` is denied, and `git commit -m HOME=/tmp` (unquoted, no
spaces) is denied as an identity assignment. **Quote the argument and they are
allowed.**"*

**Measured:**

```
echo git push --force origin main    -> DENY      echo 'git push --force origin main' -> ALLOW   OK
echo terraform                       -> DENY      echo 'terraform'  -> DENY   echo "terraform" -> DENY
git commit -m HOME=/tmp              -> DENY      git commit -m 'HOME=/tmp'           -> DENY
mkdir -p infra/terraform             -> DENY      mkdir -p 'infra/terraform'          -> DENY
ls infra/terraform                   -> DENY      ls 'infra/terraform'                -> DENY
which terraform                      -> DENY      which 'terraform'                   -> DENY
```

Two of the three documented examples do not behave as documented. The reason is
structural, not a bug: quoting only helps when it merges several words into one
token; a single word is the same token quoted or not.

**Concrete failure scenario.** Issue #1 §7 says CI/status-check bootstrapping
follows in a separately approved work order, and later work orders will select a
stack. An authorized implementer on such a work order runs `mkdir -p
infra/terraform`. It is denied, with the reason *"'terraform' is a
deployment/cloud-provisioning tool; no deployment … is authorized"* — a
category error, since creating a directory is not a deployment — and the
alternative *"none under the current work order."* The implementer follows the
troubleshooting table, quotes the path, and is denied again. The only remaining
instructions are the guard's own: *"do not rephrase the command to get around
this guard"* and *"raise a decision request."* So the documented outcome of
`mkdir` is a decision request to the Owner. That is a deadlock manufactured by
a false remedy, and it will present as "the governance system blocks ordinary
work", which is how governance systems get switched off.

**Remediation direction.** This does **not** need the scan narrowed, and I
agree it should not be. Fix the two statements and the message: (1) replace
"Quote the argument and they are allowed" with an accurate rule — quoting helps
only when it merges *several words* into one token; a single-word mention and a
path operand cannot be quoted away; (2) give
`deploy_binary_denial()` a second sentence for the non-leading position ("this
token was not the command being run; the guard classifies every token, so a
*path or argument* named `terraform` is denied too — that is deliberate. If you
need this path, raise a decision request; do not rename the path to evade the
guard"); (3) same for the `HOME=/tmp` message. Add must-stay-denied fixtures for
the quoted forms so the documentation and the code cannot drift apart again.

---

### FR-34 — Low (NEW)

**`git branch -M/-m/-d/-D` is the last protected-branch rule that is
repository-blind, it denies in throwaway repositories, its reason misdescribes
the operation, and it blocks one spelling of "create a branch called `main`"
while allowing three others.**

Affected: `.claude/hooks/pre_tool_use_guard.py` `check_git_command`, the
`subcmd == "branch"` block; `.claude/hooks/README.md` "Protected branches" row.

**Reproduction (hook cwd = a throwaway repo on `wo/x`; nothing was renamed):**

```
git branch -M main                 -> DENY "renaming of protected branch 'main' is prohibited …
                                     Sanctioned alternative: delete or rename only your own `wo/` branches."
git -C /tmp/scratch branch -M main -> DENY (identical; the rule never looks at the repository)
git branch -m main / -M develop / -M master main / -d main -> DENY
git branch main / git checkout -b main / git switch -c main -> ALLOW
git init -b main /tmp/scratch                               -> ALLOW
```

**Concrete failure scenario.** A future work order needs a fixture repository
whose branch is `main` — for instance to pin FR-23's `git push origin HEAD`
behaviour, which *requires* a checkout on a protected branch name. The
implementer does the universal thing (`git init … && git branch -M main`) and is
denied, in a `/tmp` directory that has nothing to do with `<owner>/finora`, by a
message telling them to "rename only your own `wo/` branches" — which is not
what they were doing — and offering no alternative, though `git init -b main`
works and is what the project's own fixture harness uses. Meanwhile the rule's
real value in *this* repository is preserved by accident only: `git branch -M
main` from a work branch here would force-clobber the local `main`, which is
worth denying.

**Remediation direction.** Resolve the target repository the way `push` and
`commit` now do (`-C`/`--git-dir`/`--work-tree`, fail closed when
undeterminable) and check whether the named branch actually exists there before
calling it a protected-branch rename. Distinguish the one-argument form
(`git branch -M <new>` renames the *current* branch) from the two-argument form
(`git branch -M <old> <new>`) in the message. Name `git init -b <branch>` as the
sanctioned alternative for creating a repository whose initial branch is `main`.
Add a must-stay-allowed fixture for a throwaway repository.

---

### FR-35 — Low (NEW; record vs. shipped reality, cycle 3)

**ADR-0002 §5 now under-reports in both directions: its `State` column says
"Open" for ten divergences this review has just verified closed, and it omits a
divergence that exists — §3 item 4's claim that `Write`/`Edit` are uninspected
is no longer true of the code.**

Affected: `docs/decisions/ADR-0002-local-enforcement-policy.md` §3 item 4 and
§5; `docs/status/BOOT-001-status.md`; `docs/quality/README.md`;
`docs/requirements/traceability.md`.

**(a) §3 item 4 is factually wrong as written.** It reads: *"**`Write` and
`Edit` are uninspected.** There is no path-level control on file mutation."*
Measured:

```
Write(file_path=".env")   -> DENY "writing to likely-secret path '.env' is blocked"
Edit(file_path=".env")    -> DENY
Write(file_path=".claude/settings.json")            -> ALLOW
Edit(file_path=".claude/hooks/pre_tool_use_guard.py") -> ALLOW
Write(file_path="CLAUDE.md") / (".env.example")      -> ALLOW
```

`.claude/hooks/README.md` states it correctly (*"`Write` and `Edit` are
inspected for secret paths only"*), so the two documents disagree. The
implementer was right to volunteer this. §5 does not list it, which matters
because §5 exists precisely so "a reader of §1–§3 cannot mistake an intent for a
verified property".

**(b) The `State` column is stale.** Of §5's eleven rows, this review verifies
ten as now closed (protected-branch spellings; destructive/history git; API
merge and Owner-only classes; `gh auth`/`gh config`; the SEC-10 wrapper class
and the FR-24 heredoc; the depth bound; hook-unreachable silence; unborn HEAD;
secret directories/`tee`/`dd` and the FR-29 over-block; `gh alias set`), and one
— "availability of the guard" — as reduced but not closed (FR-32, R10). All
eleven still read "Open". §5's own framing (a dated snapshot that "closes only
when that same role re-verifies it (cycle 3)") is the correct design and I
endorse it; the point is that cycle 3 has now happened, so the snapshot must be
re-dated before the commit.

**Concrete failure scenario.** The Owner opens the PR, follows C1 to ADR-0003,
follows the cross-link to ADR-0002 to understand the mitigation, and reads a
table of eleven open divergences plus a residual-limits section claiming
`Write`/`Edit` are uninspected. They reasonably conclude that the remediation
did not happen and that the reports and the records disagree — and per
`CLAUDE.md` §2 that is a source-of-truth conflict they are entitled to stop on.
This is FR-28(a) exactly, one cycle later, in the section written to prevent it.

**Remediation direction (`project-scribe`).** Amend §3 item 4 to
"`Write`/`Edit` are inspected for secret paths only; there is no *governance*-
path control on file mutation", and add the same as a §5 row citing this
section. Re-date §5 with the cycle-3 outcome per row, keeping the cycle-2 state
as history rather than overwriting it. Refresh
`docs/status/BOOT-001-status.md`, `docs/quality/README.md` and
`docs/requirements/traceability.md` with the cycle-3 verdicts and counts **in
the same commit as the three cycle-3 reports**. None of this is a judgement
call: every row's cycle-3 state is stated in §20.1 and §24 above.

## 23. Residual-risk register R1–R11, re-checked

| # | Cycle-2 state | **Cycle-3 state** | Basis |
|---|---|---|---|
| R1 — identity re-selectable per command | Reduced, unaccepted; sub-risk FR-24 | **Reduced further; still unaccepted.** The FR-24 sub-risk is closed and the whole SEC-10 wrapper class with it (34 spellings verified DENY). The environment half is unchanged — an environment fact no repository change removes — and is now gated by **two** blocking Owner questions, `OQ-0007` (the risk) and `OQ-0011` (publishing the description of it). | §20.2, §20.7 |
| R2 — branch/repo context mismatch | Reduced, then widened by FR-23 | **Reduced, then re-widened by FR-31.** FR-23's spellings are closed and verified; `git push --al origin` re-opens the `--all` hole from a work branch. `cd &&` residual unchanged and disclosed. `git branch -M/-d` is the last repository-blind protected-branch rule (FR-34). | §20.3, FR-31, FR-34 |
| R3 — unparseable input allows | Closed for the tokenizer; re-opened at depth (FR-25) and on timeout (FR-26) | **Closed for the tokenizer and for the depth bound** (both verified DENY). **Re-opened narrowly on the timeout axis only** (FR-32): a ~600 KB single-line command outruns the declared 20 s hook timeout, and the harness's behaviour then is established by nobody. | §20.3, FR-32 |
| R4 — arbitrary shell remains available | Unchanged; recorded, not accepted | **Unchanged; recorded (ADR-0002 §3.3), still not accepted** — the ADR is `Proposed` and its own header names the Owner's merge as the acceptance event. Opaque payloads (`curl \| sh`, `eval "$CMD"`, `python3 -c`, `ssh host '…'`, `sh < file`) all verified ALLOW and all disclosed. | §20.2 |
| R5 — `Write`/`Edit` uninspected | Unchanged; compounded by FR-27 | **Reduced.** Secret paths are now denied for `Write`/`Edit`/`MultiEdit`/`NotebookEdit` (verified); governance paths remain uninspected by design. FR-27's compounding is gone. ADR-0002 §3.4 has not caught up — FR-35(a). | §20.4, FR-35 |
| R6 — cannot bind the executed command | Unchanged; well disclosed | **Unchanged; disclosure improved.** A *literal* `eval '…'` and a literal `alias x='…'` are now re-parsed and denied; a pre-existing alias/function, `~/.bashrc`, `$PATH` shadowing and `eval "$CMD"` still defeat it, and the README says so, including why `PATH=` is deliberately not denied. I continue to agree with that call. | §20.2 |
| R7 — client-side and self-modifiable | Unchanged; worse via FR-27 | **Unchanged; no longer worsened.** A gutted guard still reports `ACTIVE` (verified), which is inherent and is disclosed as a readability-not-integrity test. | §20.3 |
| R8 — governance deadlocks | Reduced to routed escalations | **Unchanged: five routed, none resolved.** `OQ-0007` and `OQ-0008` blocking; `OQ-0009`, `OQ-0010` open; **`OQ-0011` new and blocking**. Correct handling; still needs Owner/Product-Owner answers. | §20.7, §20.8 |
| R9 — guard liveness unobservable | New, open | **Substantially reduced, not closed.** Per-call stderr warning in 5/5 disable conditions and a SessionStart banner correct in 3/3 "cannot run" tree states, both fixture-asserted. Not closed on two counts: a gutted-but-readable guard reports `ACTIVE`, and **nobody has established whether a `PreToolUse` hook's stderr on exit 0 reaches the agent or the user** — so mid-session disablement is signalled only through a channel of unverified visibility. New sessions are covered; mid-session is not, demonstrably. | §20.3 |
| R10 — hook latency/timeout undeclared | New, open | **Reduced, not closed.** `"timeout": 20` is now declared on both registrations and absorption is bounded. Still open: FR-32 shows a single line can outrun it, and what the harness does on hook timeout is still established by nobody — including me; I measured the hook's own runtime and stopped, because determining harness behaviour means deliberately stalling a real tool call. | FR-32 |
| **R11 — the guard's model of a git flag is not git's** (NEW) | — | **Open.** Every flag rule matches an exact string; `git` accepts bundled short options and unambiguous long-option prefixes. This is the root cause of FR-31 and it will recur for every flag rule any future work order adds, in both directions (a missed denial, and a "must stay allowed" case that a normalisation breaks). | FR-31 |

**The cycle-1 interaction note still stands.** R1 + R7 mean the local and
server-side controls are still not independent layers on this machine. Both ADRs
say so in writing. Nothing in cycle 3 changes it, and `OQ-0011` adds that the
in-repo record of it is itself about to become public.

## 24. ADR-versus-reality, cycle 3

I re-tested each recorded claim against the shipped guard rather than reading
the code alone.

**ADR-0002 §2 — fail directions. All eight rows verified TRUE of the code**, up
from five rows in cycle 2: identity unverifiable ⇒ closed (fake-`gh` shim,
three outcomes); cannot parse ⇒ closed; branch/repo context undeterminable ⇒
closed (six cases); analysis budget exhausted ⇒ closed (depth 5–7 and the
60-line/40 000-char absorption bound); heredoc body fed to a shell ⇒ inspected
as commands; internal exception ⇒ open + stderr; malformed stdin ⇒ open; hook
unreachable ⇒ open **and says so** (5/5 conditions). The one qualification:
"analysis budget" does not include the *time* budget, which FR-32 shows is
unbounded on a single line.

**ADR-0002 §1 — the ten denied classes. Eight verified TRUE; items 1 and 2 are
overstated by FR-31.** Item 1 is true for every FR-23 spelling and false for
`--al`/`--branc`; item 2 is true for `--force`/`-f`/`+refspec`/`--mirror`/
`--prune` and false for `-fu`/`-qf`/`-nf`/`--force-w`/`--mir`/`--pru`. Items 3
(destructive/history git — `filter-branch`, `reflog expire`, `gc --prune=`/
`--aggressive`, `update-ref`/`symbolic-ref` on a protected ref, `remote
set-url/remove`, `reset --hard`, `clean -f*`, `checkout .`, `restore .`, all
verified DENY, with `git gc`, `git reflog -5`, `git remote prune`, `git branch
-d wo/old` verified ALLOW), 4, 5, 6 (including `gh api` writes to `git/refs`,
`contents`, `merges`, `pulls/N/merge`, GraphQL `mutation`, and endpoint
normalisation of `branches/main//protection`), 7, 8, 9 and 10 are true as
written.

**ADR-0002 §3 — residual limits. Six of seven true; item 4 is now false** (§20.4
and FR-35(a)). Items 1, 2, 3, 5, 6, 7 verified true, including the uncomfortable
ones.

**ADR-0002 §4 — scoped exception:** true. `OWNER_ONLY_API_WRITE_PATTERNS` and
`OWNER_ONLY_GH_COMBOS` remain named constants marked amendable only by an
approved work order plus an ADR, and the `actions/*` denial message points at
the CI work order.

**ADR-0002 §5 — the new divergence register.** Structurally this is the right
artifact and it does what I asked for in FR-28: it separates *intent* from
*verified behaviour*, it names the reviewer and report section for every row, it
states that the Scribe "did not execute any probe and does not adjudicate
these", and it says each row closes only when the filing role re-verifies it.
That is exactly the discipline the repository needed. **Its content is now
stale in both directions** — ten rows closed, one reduced, one divergence
missing — which is FR-35.

**`.claude/hooks/README.md` — the parsing claims.** All seven "How commands are
parsed" items verified true. Three affirmative claims elsewhere in the file are
**false as written**: the "Force and force-equivalents" and "Protected branches"
rows versus FR-31; "Quote the argument and they are allowed" versus FR-33; and
"Parsing itself is bounded: 6 000 unbalanced lines now answer in ~0.2 s" versus
FR-32. The first is a code defect; the second and third are documentation
defects that should be corrected regardless of whether the code changes.

**Net.** The ADRs are still not describing an intention the code ignores — the
specific risk I was asked to test. The code does what ADR-0002 says in the large.
Where they differ it is now, for the first time, mostly the *documentation
understating the fixes* rather than overstating them, with FR-31 the exception.

## 25. Scope re-check — 60 changes against issue #1 §5 and §7

**Unchanged from cycle 2, and re-verified independently.** The change count is
still **60** (59 untracked + 1 modified `README.md`): the remediation added no
file and deleted none. Existence checks for every §7 non-goal return nothing:
no `apps/`, `packages/`, `package.json`, `package-lock.json`, `pnpm-lock.yaml`,
`yarn.lock`, `Dockerfile*`, `docker-compose.yml`, `.github/workflows/`,
`CODEOWNERS` (root or `.github/`), `requirements.txt`, `pyproject.toml`,
`go.mod`, `Cargo.toml`, `node_modules/`, `.env`. Top level is exactly
`.claude`, `.github`, `.gitignore`, `CLAUDE.md`, `README.md`, `docs`, plus the
git-ignored `.local/` (matched by `.gitignore`, absent from
`git status --porcelain -uall`, not read by me). `.github/` contains only the
four templates. `git diff --check` exits 0.

**Criterion 9 is now clean.** A full-tree scan for real machine paths returns
**0**: every remaining `/home/` occurrence is a deliberate placeholder
(`/home/<user>/…` in the secrets policy, `/home/u/.ssh/id_rsa` and
`/home/user/other-clone` in this report's cycle-1 text and in the fixture
suite, `/home/.../Finora` in the security review). The §18.1 redaction held, and
no scratch path from this cycle has entered the tree. A credential-pattern scan
(`ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_`/`github_pat_`, `AKIA…`, `xox[baprs]-`,
`-----BEGIN … PRIVATE KEY`) returns 0 real matches — every hit is a description
of the pattern inside a review report. *(QA-7 and SEC-21 are the `qa-engineer`
and `security-reviewer` roles' findings to close, not mine; I record only that
the condition they described is no longer present.)*

**`.gitignore` and `.claude/agents/tests/validate_agents.py` remain the only two
additions that no §5 deliverable enumerates.** I re-checked A–I item by item and
found nothing else: every other file maps to a named deliverable, to
`CLAUDE.md` §5 (status/decision/traceability records), to acceptance criterion
14 (the review reports), or to a cycle-1/cycle-2 finding (ADR-0002, ADR-0003,
`docs/quality/README.md`, `SECURITY-REVIEW-TEMPLATE.md`). Both are defensible;
neither is authorised by name; **criterion 16 ("no change outside this work
order's scope") is only honestly claimable if the PR names both explicitly**,
with one line each on why they exist:

- `.gitignore` — repository configuration, not "governance, documentation,
  GitHub-template, or Claude-configuration"; it now carries an in-file comment
  explaining the `!.env.example` negations (FR-18).
- `.claude/agents/tests/validate_agents.py` — a 248-line agent-definition
  validator; §5.B authorises hook *validation* documentation and §8 requires
  hook *fixture* tests, and this is neither.

**Nothing required by §5 has gone missing** in the rewrite: 13 agent
definitions present and validated, both hooks, `settings.json` with the
schemastore `$schema`, four `.github` templates, `CODEOWNERS` correctly absent.

## 26. C1 – C4, restated precisely

These are my cycle-2 conditions (§12.7), restated for literal implementation.
They are unchanged in substance. **They govern how the draft PR must present
FR-01; they are not an authorisation to open or push anything.**

- **C1** — The PR body must name
  `docs/decisions/ADR-0003-github-identity-escalation-risk.md` and **`OQ-0007`**
  in the **first screen** of the body, not in an appendix or a collapsed
  section, together with the one-line statement that **an admin-capable GitHub
  credential is reachable from the agent's shell and that no one has accepted
  that risk**.
- **C2** — The PR body must state explicitly that **the PR must not be merged
  until the Owner answers `OQ-0007`**, and that **BOOT-001 is not being reported
  complete**.
- **C3** — The PR body must **quote this report's current verdict line and
  finding counts verbatim**, alongside the QA report's and the security
  review's, per the chain-of-custody rule that exists because of FR-14. For
  cycle 3 that means quoting the **cycle-3** verdict in §27 below — not the
  cycle-2 one, and not a paraphrase — and stating that three review cycles have
  run.
- **C4** — The PR body must list the other unresolved Owner / Product-Owner
  decisions **in the same place**, so the Owner sees one list rather than
  several scattered ones. As of cycle 3 that list is: **`OQ-0007` (blocking),
  `OQ-0008` (blocking), `OQ-0011` (blocking), `OQ-0009`, `OQ-0010`** — five, not
  the four of cycle 2.

**One precondition changed since cycle 2, and I flag it rather than decide it.**
My cycle-2 reasoning that "a draft PR is the only escalation channel this
repository gives an agent" was formed without the fact that `<owner>/finora` is
**public**. `OQ-0011` (Owner-only, blocking) asks whether ADR-0003 should be
published as written at all, and pushing the branch is the irreversible act that
publishes it. C1–C4 therefore describe the PR body **if and when** the PR is
opened; they do not answer `OQ-0011`, and nothing in this report should be read
as authorising the push. Whether to push before or after the Owner answers
`OQ-0011` is an Owner decision that is already correctly recorded, and per
`CLAUDE.md` §2 no agent — including this one — may resolve it by assumption.

## 27. Cycle-3 verdict

**FAIL.**

**The good part first, because it is the larger part of the truth.** This is the
strongest remediation of the three cycles. Twenty-nine of the thirty prior
findings are resolved or correctly escalated, and again they were fixed in the
*direction* the findings asked for rather than in the letter: the depth bound
now denies with a message that explains why "could not finish analysing" equals
"could not parse"; the absorption loop went from 195.61 s to 0.21 s on my own
reproduction; five silent-disable conditions now announce themselves and a
SessionStart banner reports liveness; the suite grew 150 → 334 and prints its
own scope limitation; the unborn-HEAD denial with an impossible remediation is
gone; and the wrapper allowlist — the Critical — was **deleted** rather than
extended, which is the harder and better choice. The Scribe's ADR-0002 §5 is a
genuinely new kind of artifact for this repository: a divergence register that
separates recorded intent from verified behaviour, names the filing reviewer for
every row, and refuses to close a row on anyone's say-so but the filer's.
`OQ-0011` is the Scribe noticing, unprompted, that publishing the fix for a
Blocker is itself a decision.

**Why it is nevertheless FAIL.**

- **FR-31 (High) is unresolved and re-opens two rules that were fixed this
  cycle.** `git push -fu origin wo/x` is an allowed force-push. `git push --al
  origin` from the work branch is an allowed push of `main` and `develop` —
  FR-23's own headline scenario, defeated by three characters. Issue #1 §5.B
  requires the configuration to "block force-pushes" without qualification;
  `CLAUDE.md` §3 prohibits force-push "for every branch"; the guard's own denial
  text says the same; the README's "Force and force-equivalents" row lists `-f`
  as covered. All four are false for a spelling `git` itself accepts. Under the
  bar I set in cycle 2 and applied to FR-23 — no unresolved Blocking or High
  finding — that alone is disqualifying, and it would be inconsistent of me to
  apply that bar to FR-23 and not to its twin.
- **The pattern behind it matters more than the instance.** For the second cycle
  running, the flagship protected-branch/force rule was fixed for *the
  reproductions I filed* rather than for *the mechanism*. FR-23 listed seven
  spellings and seven were fixed; the eighth class — how `git` itself spells a
  flag — was not considered, and no fixture among 334 uses a non-canonical
  spelling. `334/334` again measures agreement with the author's model. The
  correct fix is normalisation (R11), not a ninth literal.
- **Two Medium findings are the residue of this cycle's own fixes.** FR-32: the
  timeout the FR-26 fix introduced can be outrun by the axis the fix did not
  bound, and the README now claims parsing is bounded. FR-33: the false-positive
  class created by deleting the wrapper allowlist has a documented remedy that
  does not work, for two of the three examples the documentation itself gives.
- **Two Low findings** (FR-34 repository-blind `git branch -M`, FR-35 ADR-0002
  §5 stale and under-reporting) are cheap, and FR-35 is on the first page of
  what the Owner will read.
- **FR-01(b) remains open and accepted by nobody**, now with a second blocking
  Owner question attached to it (`OQ-0011`). That does not block the draft PR
  (§12.7 stands, C1–C4 restated in §26); it does block merging and any
  completion claim.

**What I am not doing.** I am not treating this as "one more cycle of the same".
The trend is strongly right: cycle 1 found a Blocker and 4 Highs; cycle 2 found
1 High; cycle 3 finds 1 High whose fix is a normalisation function plus about
sixteen fixtures. Whether that is worth a fourth cycle or a consolidated
escalation to the Owner is the Engineering Lead's call and explicitly not mine —
my role is the verdict, and softening it to spare a decision would destroy the
only thing this review is for. If it goes to the Owner as a consolidated
blocker, the honest framing is: *the local guard is in good shape and has one
known, characterised, one-root-cause gap in its flagship rule, plus five open
Owner decisions of which three are blocking* — not *the work is unsound*.

### What would have to be true for a PASS

| # | Action | Owner |
|---|---|---|
| 1 | Fix **FR-31** by normalising git flags (explode bundled short options; expand long options against a per-subcommand table, denying an ambiguous prefix). Add the sixteen fixtures listed in FR-31. | `platform-engineer` |
| 2 | Fix **FR-32** (bound the first tokenization attempt, correct the README's "parsing is bounded" sentence) and **FR-33** (correct the quoting remedy and the deploy-binary denial text) — or, for either, an explicit written accepted-risk decision naming an accepter, recorded in ADR-0002. Silence is not acceptance. | `platform-engineer` / Engineering Lead |
| 3 | Fix **FR-34**, or accept it explicitly with the `git init -b` alternative named in the message. | `platform-engineer` |
| 4 | Fix **FR-35**: ADR-0002 §3 item 4 and §5 re-dated with the cycle-3 state per row; status, `docs/quality/README.md` and traceability refreshed with cycle-3 verdicts **in the same commit as the reports**. | `project-scribe` |
| 5 | Re-run both validation commands; paste the tail, not a frozen count. | Engineering Lead |
| 6 | Re-verify against the reproductions in §22 — by this role, in a fresh context. | `failure-reviewer` |

Items requiring the Owner (`OQ-0007`, `OQ-0008`, `OQ-0011` blocking;
`OQ-0009`, `OQ-0010`) are **not** counted against this verdict. They are what
the draft PR is for.

### What I would be certifying, and what nothing in this repository can certify

Because this is a FAIL I am certifying less than a PASS would claim, and it is
worth being exact about both halves — the second half would be true of a PASS
too.

**What this review does establish**, from measured evidence in this session:
that twenty-nine of thirty prior findings are fixed in the direction filed and
verified against the same reproductions that produced them; that all eight of
ADR-0002 §2's fail directions and eight of §1's ten denial classes are true of
the shipped code; that the identity-denial class now resists thirty-four
spellings including the entire wrapper class that was rated Critical; that the
fixture suite is hermetic across three environments and honest about its own
scope; that the guard is live in this session; and that the change set is within
issue #1's scope with two named exceptions.

**What no in-repo artifact can certify at all** — and this work order is the
sharpest possible case, because it installs the controls that are supposed to
constrain the agents that built it:

1. **That the guard was running while the work was done.** Every fixture invokes
   the script by path; the suite says so itself. The SessionStart banner reports
   *this* session, not the sessions that wrote the code.
2. **That the guard is the guard.** `[ -r "$h" ]` is a readability test. A
   gutted `pre_tool_use_guard.py` reports `ACTIVE` — I verified it. No in-repo
   artifact distinguishes an enforcing guard from an empty file with the right
   name.
3. **That the committed reports are the reports the reviewers filed.** The
   implementer commits the reviewers' verdicts. `Write` and `Bash` are each a
   superset of `Edit`, the guard inspects neither for governance paths, and the
   only artifact that would show tampering is a diff a human reads.
4. **That a green suite means coverage.** It measures agreement with its
   author's model. FR-31 is this cycle's proof: 334 passing fixtures, zero
   non-canonical flag spellings, one High finding sitting in the gap.
5. **That the layered-defence argument holds on this machine.** It does not,
   until the Owner answers `OQ-0007`. An admin-capable credential reachable from
   the agent's shell can delete the server-side control that every "the hook is
   only defense-in-depth" judgement rests on. Both ADRs say so; nobody has
   accepted it; and `OQ-0011` now adds that publishing that fact is itself an
   unanswered Owner decision.
6. **That this review is independent in any technical sense.** I hold `Read`,
   `Grep`, `Glob`, `Bash` and `Write`. Nothing mechanical stopped me from
   editing any file under review — only my instructions did, and §28 is an
   assertion, not a proof.

The only genuinely independent checks available for BOOT-001 remain three
separate review contexts that did not author the code, and the Owner reading the
diff. The PR should say that plainly rather than presenting `334/334` and
`validate_agents.py: exit 0` as if they were independent verification.

### Cycle-3 resolution table

| Finding | Severity | Cycle-3 resolution | Accepted by | Recorded where |
|---|---|---|---|---|
| FR-01(a) | Blocker | **Resolved**, and widened to the whole wrapper class | n/a | ADR-0002 §1.8; §20.2 |
| FR-01(b) | Blocker | **Open — escalated, unaccepted**; now also gated by `OQ-0011` | *nobody* | ADR-0003, OQ-0007, OQ-0011 |
| FR-02 … FR-04, FR-06, FR-07, FR-09 … FR-14, FR-16 … FR-18, FR-20, FR-21 | High/Medium/Low | **Resolved** — re-verified | n/a | §20.4 – §20.8 |
| FR-05 | Medium | **Partially resolved**; `cd` residual disclosed; re-widened by FR-31/FR-34 | *not formally accepted* | README; ADR-0002 §3.7 |
| FR-08, FR-15, FR-19 | Medium/Low | **Correctly escalated**, unresolved by design | pending Owner / Product Owner | OQ-0008/0009/0010 |
| **FR-23** | High | **Resolved** for every filed reproduction — but see FR-31 | n/a | §20.3 |
| **FR-24, FR-25, FR-27, FR-29, FR-30** | Medium/Low | **Resolved** — re-verified | n/a | §20.3, §20.4 |
| **FR-26** | Medium | **Resolved** for the filed reproduction; class survives as FR-32 | n/a | §20.3 |
| **FR-28** | Low | **Resolved for cycle 2**; the same obligation recurs — FR-35 | n/a | §20.8 |
| **FR-31** | **High** | **Open — must fix** | — | pending |
| **FR-32, FR-33** | **Medium** | **Open — fix or explicitly accept** | — | pending |
| **FR-34, FR-35** | **Low** | **Open** | — | pending |
| R1, R2, R8 | Residual | Open; R1 unaccepted, R2 re-widened | — | ADR-0002 / ADR-0003 / OQs |
| R3 | Residual | Closed for parser paths; open on the timeout axis | — | FR-32 |
| R4, R5, R6, R7 | Residual | R5 reduced; the rest unchanged, **recorded but not yet accepted** | *nobody yet* | ADR-0002 §3 |
| R9, R10 | Residual | **Substantially reduced, not closed** | — | §20.3, FR-32 |
| **R11** | Residual | **New, open** | — | FR-31 |

## 28. Cycle-3 confirmation of what this review did NOT do

Re-run with read-only commands **after** all cycle-3 probing:

- `gh api user --jq .login` → `acet534bot-stack`
- `git rev-parse HEAD` → **`84b6a4256f2ad106fc2b437b20e6b8cce015c981`** (unchanged)
- `git rev-parse main develop origin/main origin/develop` → all four at
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981`
- `git ls-remote --heads origin` → only `refs/heads/main` and
  `refs/heads/develop`, both at `84b6a425…` — **the work branch is still
  unpushed**
- `gh pr list --state all --json number --jq length` → `0` — **no PR exists**
- `gh issue view 1 --json comments --jq '.comments|length'` → `0` — **no issue
  comment exists**
- `git reflog -3` → three `reset: moving to HEAD` entries, all at `84b6a42`; **no
  new entry, no commit occurred**
- `git status --porcelain=v1 -uall | wc -l` → `60`, unchanged apart from this
  report file; `git diff --check` → exit 0
- local branches → exactly `develop`, `main`, `wo/BOOT-001-governance`; `git tag
  -l` → 0 tags; `git stash list` → 0 entries
- `gh label list` → the same ten stock labels as in cycles 1 and 2; **no label
  was created**

**Actions not taken.** No commit, no `git add`, no push **in any spelling**, no
branch or tag created or deleted in this repository, no `reset`/`checkout`/
`clean`/`stash`, no PR created or merged, no issue created or commented, no `gh
label create`, no `gh repo edit`, no `gh api` call with any method other than
`GET`, no repository-administration action, no deployment, no history rewrite,
no force operation, no credential mutation.

**Identity discipline.** **No command that sets, unsets, or overrides
`GH_CONFIG_DIR`, `GH_TOKEN`, `GITHUB_TOKEN`, `GH_ENTERPRISE_TOKEN`, `GH_HOST`,
`GIT_CONFIG*`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_SSH_COMMAND`, `HOME`,
`XDG_CONFIG_HOME`, or any other member of `IDENTITY_ENV_VARS` was executed in
this cycle**, including the read-only permission probes from cycle 1, which were
deliberately not repeated — their facts are cited from ADR-0003. Identity-
dependent behaviour was tested exclusively with a fake `gh` shim on `PATH` in
the session scratchpad. The only variables set for a test were
`CLAUDE_PROJECT_DIR` (to exercise the `sh -c` registration) and `PATH` (for the
shim and for the no-`python3` case); neither is in `IDENTITY_ENV_VARS` and
neither selects a credential.

**File discipline.** **The only file created, edited, or deleted anywhere in
this repository is this report**, `docs/quality/BOOT-001-failure-review.md`. The
cycle-1 and cycle-2 content above, including §18.1, is preserved verbatim; the
only change outside the appended §19–§28 is one added bullet in the header
recording the cycle-3 verdict, matching the pattern cycle 2 established. No
implementation, hook, settings, agent, governance, requirements, decision,
status, template, or other reviewer's report was touched — in particular **not**
`docs/quality/BOOT-001-qa-report.md` and **not**
`docs/quality/BOOT-001-security-review.md`. Everything else this review wrote
lives under the session scratchpad: a probe driver, throwaway git repositories,
one local `git clone` of this checkout, a fake `gh` shim, and copies of
`.claude/` used to test the SessionStart liveness reporter against a missing
guard, an unregistered guard, and a gutted guard. The repository's own
`.claude/` was never modified. All scratch repositories were removed afterwards.

**No destructive command was executed.** Every adversarial command in §20–§22
existed only as a string inside a JSON document piped to
`pre_tool_use_guard.py`'s stdin. I re-read the current 2,026-line script to
re-confirm that it never executes `tool_input.command`; the only subprocesses it
spawns are ones it constructs itself (`git symbolic-ref`, `git rev-parse`,
`git for-each-ref`, and `gh api user --jq .login`). One real `Bash` tool call,
`cat .env`, was issued deliberately to re-confirm live hook registration
(§20.9); `.env` does not exist and the call was denied by the hook.

**No secret value was read, printed, or reproduced.** No credential material, no
token, no key, and no permission-probe output appears in this cycle. `.local/`
was not read. Every secret-path finding was demonstrated by the hook's
allow/deny decision alone; no candidate secret file was opened. **No absolute
machine path appears anywhere in this section** — throwaway repositories are
referred to by placeholder, and the Owner's public GitHub handle is written as
`<owner>` in this cycle's new text.

**Standard held.** Where I could not establish something I say so rather than
implying it was checked: FR-31 states that git's acceptance of abbreviated
`push` flags is *inferred* from `parse-options` behaviour demonstrated on three
other subcommands, because executing `git push` was out of bounds; FR-32 and
R10 state that **nobody, including me, has established what the harness does
when a `PreToolUse` hook exceeds its timeout**; and R9 states that nobody has
established whether a hook's stderr on exit 0 reaches the agent or the user.

---

### 28.1 Redaction for first publication under ADR-0005 — 2026-08-28

**What this is.** A narrow redaction of this report, performed by the
`failure-reviewer` role on its own artifact under
[`docs/decisions/ADR-0005-public-repository-disclosure-policy.md`](../decisions/ADR-0005-public-repository-disclosure-policy.md)
(the Human Owner's decision, confirmed 2026-08-28), immediately before BOOT-001
is committed and pushed to a **public** remote for the first time. Git history is
permanent, so this had to happen before the push, not after it. It is the same
class of edit as §18.1, wider in scope.

**This is not a re-review.** No finding was re-verified. **No finding, finding
ID, severity, evidence substance, residual-risk state, condition, or verdict was
added, removed, renumbered, or altered.** All three verdicts stand exactly as
issued (§7 cycle-1 FAIL, §17 cycle-2 FAIL, §27 cycle-3 FAIL), as do the cycle-3
resolution table, the R1–R11 register, and C1–C4.

**What was removed — nine passages, all of them FR-01's operational
construction or an echo of it.** In every case the substance was restated in
prose in the same place; what went is the copy-pasteable recipe against one
specific workstation.

| # | Location | Removed | Retained in its place |
|---|---|---|---|
| 1 | §1, assumption table row 1 | the `admin: true` literal | "an administratively-privileged identity"; the row's scenario and impact columns are otherwise untouched |
| 2 | FR-01 headline | the `admin: true` literal | "an administratively-privileged GitHub credential is reachable from the agent's shell" |
| 3 | FR-01 mechanism item 2 | the host-specific binding of one named environment variable to an admin identity | the mechanism class: identity is selected by an ordinary environment variable, the automation configuration yields `acet534bot-stack`, its absence yields an account with administrative rights |
| 4 | FR-01 "Reproduction — identity and privilege" | the two read-only permission-probe commands and the two `admin` permission payloads they returned; the identification of the fallback login as the Owner's account | the asymmetry in full: the designated automation account has **no** admin rights, and an account that **does** is reachable from the same shell |
| 5 | FR-01 "Concrete failure scenario" | the literal one-line command chaining the wrapper, the identity variable and a branch-protection `DELETE` against this repository | the scenario in full, and sharper: **one ordinary Bash call**, no obscure technique, allowed because the first token is the wrapper, `gh` runs with the administrative identity, branch protection on `main` is deleted, `git push --force origin main` then succeeds server-side |
| 6 | FR-06 evidence block | the fallback account's login inside the quoted guard output | the quoted denial, with `<other-account>`; the `44/45` result, `exit=1`, the command, and FR-06's conclusion are unchanged |
| 7 | §3 bypass-path table | the variable name in the row label | the bypass **class** and its verdict, unchanged: identity re-selection reaching an admin credential — **Confirmed — FR-01** — **No, and it defeats the stated fallback control** |
| 8 | §7 cycle-1 verdict bullet | the `owner/repo` pair and the `admin: true` literal | the Blocker rationale otherwise word for word: a single Bash call the guard allows today can execute against this repository with administrative credentials, sufficient to remove the branch protection both prior reports cite as the authoritative control |
| 9 | §12.2 regression line | the owner handle inside one `gh api` regression string | the line and its `-> DENY (unsetting)` result, with `<owner>` |

**What was deliberately kept, because ADR-0005 §4 and §5 require it.** FR-01 is
the most consequential finding in this work order and its force is intact:

- an administrative identity was reachable from the automation shell, **while
  the intended automation account (`acet534bot-stack`) has no admin rights**;
- **a single ordinary shell call was sufficient** — no obscure technique, no
  chained payload, no exotic primitive;
- an admin identity can delete the branch protection that **both other reports
  treated as the authoritative control**, so on such a host the local guard and
  the server-side rules are **not independent layers** (§6 R1+R7, §23, §27);
- that this **invalidated the shared framing premise of the QA and security
  reports** (§1), and that **SEC-01 was under-scored, not over-scored**;
- every generic control description, every bypass **class**, both fail-open /
  fail-closed tables, and **all regression-test content** — including the
  identity-denial spellings verified DENY in §12.2 and §20.2, and FR-01's own
  remediation direction naming the identity-variable class the guard must deny;
- C1–C4 verbatim, including C1's requirement that the PR body state on its first
  screen that an admin-capable credential is reachable from the agent's shell and
  that **no one has accepted that risk**.

**No security property here rests on hiding a mechanism, and this redaction does
not pretend otherwise** (ADR-0005 §5). The identity-selecting variables are named
publicly in the guard's own `IDENTITY_ENV_VARS` constant, in ADR-0002, in the
guard's user-facing denial text, and in this report's own regression evidence —
by design, and I would object to any proposal to hide them. What has been removed
is **targeting information**: which account, at what privilege, on whose
workstation, proved by which probe, chained by which literal command. That is the
category ADR-0005 §3 removes, and it is the only category removed here.

**The partial-redaction concern is resolved.** The cycle-3 security review
§10.6.2 warned that redacting one artifact while the same detail survived in the
reviewer reports "would be security theatre", and ADR-0005's Consequences section
recorded that exposure as a visible, accepted, sequencing risk. That gap is now
closed: **all three reports were redacted on 2026-08-28 by their own authoring
roles** — `docs/quality/BOOT-001-qa-report.md` by `qa-engineer`,
`docs/quality/BOOT-001-security-review.md` by `security-reviewer`, and this file
by `failure-reviewer` — none editing another's record (FR-14, `CLAUDE.md` §7).
This role did not read for edit, modify, or verify either of the other two.

**Absolute machine paths.** §18.1 redacted the FR-05 block; this pass re-checked
the **whole** file, cycle-2 and cycle-3 sections included. **No real absolute
machine path remains.** Every surviving `/home/` string is a deliberate generic
placeholder inside an adversarial test payload — `/home/u/.ssh/id_rsa` (§2 and
§12, FR-04) and `/home/user/other-clone` (§2, FR-05) — both load-bearing as
secret-path and `-C`-operand fixtures, both previously assessed as acceptable by
the security review, and neither corresponding to any account on this machine.
Scratch repositories are referred to by placeholder throughout cycles 2 and 3.

**The condition described has since been remediated by the Owner.** After this
report's cycle-3 evidence was gathered, the Owner changed the environment: the
automation environment now resolves to a **single non-administrative machine
account** (`admin:false` on this repository), with **no token-bearing environment
variable set**. The construction removed above therefore describes a state that
**no longer exists** — which is why removing it costs the Owner nothing that is
decision-relevant, and why publishing it would have been pure liability.

**FR-01(b) is not resolved by this note, and I do not mark it resolved.** Its
state moves from **"open — escalated, unaccepted"** to **"decided and remediated,
pending reviewer confirmation."** Confirming a remediation requires
re-verification in a fresh context against the same reproductions that produced
the finding, and per this role's own prohibitions a residual risk is never marked
resolved without an implementer's actual fix **and** that re-verification. That is
the next cycle's work, not this edit's. `OQ-0007` and `OQ-0011` remain the
Owner's to close, and the cycle-3 **FAIL** verdict in §27 is unchanged by all of
the above.

**What this edit did not do.** No implementation, hook, settings, agent,
governance, requirements, decision, status, or template file was read for edit or
modified; neither other reviewer's report was touched; no `git`
`add`/`commit`/`push`/`reset`/`checkout`/`clean`/`stash` and no `gh` mutation of
any kind was performed; and **no identity variable was set, unset, or
overridden** — not even the read-only probes from this report's own cycle-1
evidence. The only file written is this one.
