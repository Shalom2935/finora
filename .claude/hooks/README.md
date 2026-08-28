# Finora Claude Code hooks

Version-controlled hooks configured in `../settings.json`. These are local
**defense-in-depth**, not a security boundary — see `CLAUDE.md` and
`docs/security/secrets-policy.md`. Authoritative enforcement is GitHub
branch protection and repository rules.

Read the "What these hooks do NOT protect against" section below before
citing a hook as evidence that something is prevented. Several statements in
earlier versions of this file were stronger than the implementation; they
have been corrected rather than backed by a code change alone.

## Hooks

### `session_start_context.py` — `SessionStart`

Fast, read-only context check. Reports current branch, working-tree status,
whether the GitHub actor resolves to `acet534bot-stack`, and — first line —
**whether the `PreToolUse` guard is actually resolvable**. Never blocks the
session: on any internal error it degrades to a warning message and exits `0`.

The guard-liveness line exists because the `PreToolUse` registration
deliberately degrades to `exit 0` when it cannot run (see "The hook must not
be able to brick a session"). That is the right direction, but it used to be
**silent**, so a completely unguarded session was indistinguishable from a
guarded one. Now:

```
- PreToolUse guard: ACTIVE (script readable, python3 present, registered)
```

or

```
- PreToolUse guard: *** NOT ACTIVE — LOCAL ENFORCEMENT IS OFF ***
  WARNING: hook script is not readable at <path>
```

### `pre_tool_use_guard.py` — `PreToolUse` (matcher: all tools)

Structured, deterministic safety checks before a tool call runs. Acts on
`Bash`, `Read`, `Grep`, `Glob`, and — for secret paths only —
`Write`/`Edit`/`MultiEdit`/`NotebookEdit`. See the module docstring in the
script for the full policy list. Denials are returned as a structured
`{"hookSpecificOutput": {"permissionDecision": "deny", ...}}` JSON decision,
never a raw exit-2/stderr message, so the reason is shown to the user.

**It is an allowlist, not a denylist.** Three review cycles defeated three
successive lists of dangerous option spellings: cycle 1 lost to wrapper
binaries, cycle 2 to `timeout`/`xargs`, cycle 3 to `-fu`, `--al`, `--har`,
`--forc` and `query=@file`. Each fix was a longer list, and each list lost to
a spelling that was not on it. The model is now inverted: five **restricted
families** — `git`, `gh`, credential tooling, deployment/provisioning CLIs,
publication tooling — are deny-by-default, and a command in one of them is
allowed only when it matches an explicitly supported argv grammar. An
unknown subcommand, an unknown option, an abbreviated long option, or a
bundled short group containing an unlisted letter is a *parse failure*, and a
parse failure is a denial. Nothing here has to predict the next spelling.

The allowlist is **family-scoped, never global**: `grep`, `rg`, `find`, `ls`,
`cat`, `python3`, `jq`, `sed`, `awk`, `rm`, `mkdir`, `npm test` and everything
else are untouched. A global allowlist would break ordinary work without
adding protection, because a `Bash` grant is already arbitrary code execution.

Denial messages carry three things: the rule, the sanctioned alternative
where one exists, and the escalation route. If a denial looks wrong, open a
decision request per `docs/governance/escalation-policy.md`. Do **not**
rephrase the command until something is allowed — several force-equivalent
spellings were reachable that way before the current version, and that is
exactly the failure mode the messages now warn against.

## What the `PreToolUse` guard denies

| Class | Examples | Notes |
|---|---|---|
| Identity / config re-selection | `env -u GH_CONFIG_DIR …`, `GH_TOKEN=… gh …`, `XDG_CONFIG_HOME=… gh …`, `GIT_CONFIG_KEY_0=… git …`, `unset GH_HOST`, `env -i …`, `HOME=/tmp git …`, `gh --config-dir …`, `gh auth switch/login/logout/refresh/setup-git`, `gh config set`, `gh alias set`, `git -c credential.helper=…` | Denied **outright**, whatever the wrapped command is, and **at any position** in the command — `timeout 30 env -u GH_CONFIG_DIR gh …` is denied exactly like the bare form. The guard verifies identity in its own environment, so it cannot vouch for a command that changes that environment, or that changes the configuration it was verified against. |
| Every `git push` except one grammar | everything that is not `git push [-u\|--set-upstream] <remote> <wo/…-branch>` — including `--force`, `-f`, `-fu`, `--forc`, `--force-with-lease`, `--all`, `--mirror`, `--prune`, `--tags`, `--delete`, `+ref:ref`, `src:dst`, bare `git push`, and `git push <remote>` | There is one supported push grammar, and it is parameterised on the `wo/*` pattern, not on a hardcoded branch name. `HEAD`, `@` and `@{u}` are **resolved** to the branch they actually name — in the repository the command targets, honouring `-C`/`--git-dir` — and the resolved destination must match `wo/<WORK-ORDER-ID>-<slug>`. Resolution failure is a denial. Every other option is simply not in the table, so no force spelling has to be enumerated. |
| Whole destructive subcommand families | `git reset`, `git checkout`, `git restore`, `git switch`, `git clean`, `git rebase`, `git merge`, `git cherry-pick`, `git revert`, `git am`, `git apply`, `git rm`, `git filter-branch`, `git update-ref`, `git symbolic-ref`, `git submodule`, `git bisect`, `git notes`, `git replace`, `git prune`, `git repack` | These are denied by **absence from the grammar table**, not by matching their destructive spellings — so `git reset --har`, `git clean --forc` and `git checkout --for .` are denied for the same reason as the full spellings. Plain `git gc`, `git reflog <n>`, `git remote -v`/`show`/`prune` and `git branch` listing stay allowed. `git reflog expire/delete/drop`, `git gc --prune=`/`--aggressive`, `git remote set-url/add/rename`, `git branch -D`/`-M`, and `git tag <name>`/`-d` are denied by their own checks. |
| Mutating verbs of the two read-narrowed families | bare `git stash`, `git stash push/pop/apply/drop/clear/branch/create/store/save`; `git worktree add/remove/move/prune/repair/lock/unlock`, and bare `git worktree` | `stash` and `worktree` **are** in the grammar table, but a per-subcommand verb check narrows each to its read-only verbs (`git stash list`/`show`, `git worktree list`). Every mutating verb is denied, so the working-tree-destruction property of the family-level denial is preserved while reviewers keep the inspection commands they need. |
| Branch and ref writes | `git branch -D develop`, `git branch -M main`, `git branch --del …`, `git branch -d <not-a-work-branch>`, `git tag v1`, `git tag -d v1` | Branch deletion is denied by default: only `-d` (never `-D`) of a fully named `wo/…` work branch passes. Tag creation and deletion are release actions and are denied outright; `git tag --list` reads. |
| Configuration and remote re-selection | `git config <key> <value>`, `git config --add/--unset/--replace-all`, `git remote set-url/add/remove/rename`, `git -c credential.helper=…`, `git -c http.extraheader=…`, `git --config-env=…`, `git --exec-path=…` | Configuration selects credentials, transports and hooks — the things identity was verified against. `git config --get <key>` and `git config --list` read. |
| Credential disclosure | `gh auth token`, `gh auth status --show-token/--show-secrets`, `git credential fill/approve/reject` | Denied **unconditionally**, never gated on identity — a correct identity does not make printing a live token acceptable. |
| Every `gh` command except the enumerated ones | `gh pr close/reopen`, `gh repo edit/delete/archive/rename/transfer`, `gh release create/edit/delete/upload`, `gh secret\|variable set/delete`, `gh workflow run/enable/disable`, `gh ruleset …`, `gh auth switch/login/logout/refresh/setup-git/token`, `gh config set`, `gh alias set/import`, `gh gist`, `gh codespace`, … | `gh` is a **(noun, verb) allowlist**. The reads are `pr view/list/status/diff/checks`, `issue view/list/status`, `repo view`, `release view/list`, `label list`, `run/workflow view/list`, `auth status`, `config get/list`, `alias list`, `cache list`, `search issues/prs`, and `gh api` GET. Everything else is denied because it is not on the list — including commands added in a future `gh` release. `gh pr merge/ready/edit` are the one narrow exception, and only under every condition in the Delivery-Controller row below. |
| Every `gh pr merge` except one grammar, on one base ref | bare `gh pr merge`; `gh pr merge 2` (no method); `--admin` in any position; `--auto`; `--rebase`; `--repo`; `-s`/`-d` and every other short option; `--sq` and every other abbreviation; a URL or branch name instead of a number; two positionals; **any PR whose base ref is not positively verified as `develop`** | See "The Delivery-Controller merge class" below. Six conditions must ALL hold, and any one of them being unknown is a denial. `--admin` is denied unconditionally — including on a verified `develop` PR and with a verified identity — because it bypasses exactly the required checks and reviews that the Owner's decision preserves. |
| `gh api` beyond GET | any `-X`/`--method` other than `GET`, so `-X DELETE …/branches/main/protection`, `-X PATCH …/git/refs/heads/main`, `-X PUT …/contents/…`, `-X POST …/merges`, `-X PUT …/pulls/N/merge`, `-X PUT …/actions/secrets/FOO` are all one rule | Restricting the **method** subsumes every Owner-only endpoint list: a write cannot reach any endpoint, enumerated or not. Endpoint paths are still normalised (repeated `/`, `./` segments, an `https://api.github.com/` prefix, query strings) for the GraphQL check below. `--hostname` is denied because it re-selects the host and therefore the credential. |
| GraphQL execution, entirely | `gh api graphql`, `gh api graphql -f query='query { viewer { login } }'`, `gh api graphql -F query=@f.graphql`, `gh api /graphql`, `gh api https://api.github.com/graphql` | **Changed in cycle 4**: read-only-looking `query` documents used to be allowed. Deciding read-vs-write requires parsing a second language whose text can arrive from a file, from stdin, or from a server-side alias, and `mergePullRequest` sits behind the same endpoint as `viewer { login }`. The endpoint, not the document, is the boundary. |
| `gh api` file / stdin expansion | `-F key=@path`, `-f query=@-`, `--input body.json`, `--input -`, `gh api @endpoint.txt` | A body the guard cannot read at decision time cannot be classified, and unclassifiable is denied. |
| The four `gh` write grammars | `gh pr create` **must** be `--draft` and **must** carry `--base` naming a non-production branch; `gh issue create`, `gh issue comment`, `gh pr comment` | These plus the Delivery-Controller class are the only writes. Each additionally fails **closed** when the actor cannot be verified as `acet534bot-stack`. `gh pr create --base main` and `gh pr create` without `--base` (whose default is the repository default branch) are both denied. |
| Deployment / provisioning CLIs | `terraform`, `aws`, `kubectl`, `gcloud`, `vercel`, `docker`, `twine`, `npm publish`, … | No deployment is authorized by any current work order. The whole binary is denied **in command position**, not a list of its verbs, because `apply`/`up`/`deploy`/`sync` and their aliases are not enumerable across these tools. Package managers are not wholesale-restricted: `npm test` works, `npm publish`/`login` does not. |
| Likely-secret paths | `cat .env`, `cat < .env`, `echo x > .env`, `tee .env`, `cp x .env`, `dd of=.env`, `cp -r ~/.ssh /tmp/x`, `grep -r . ~/.config/gh`, `Read`/`Grep`/`Glob`/`Write`/`Edit`/`MultiEdit`/`NotebookEdit` on `.env*`, `*.pem`, `.ssh/`, `.aws/`, `.git-credentials`, `~/.config/gh/…`; **and a git revspec naming the same path**: `git show HEAD:.env`, `git cat-file -p HEAD:.env`, `git show HEAD~3:secrets.yml`, `git show :.env`, `git cat-file blob :0:.env` | Secret **directories** are matched as well as filenames. Redirection operands and argument-position output paths are both checked. A `<rev>:<path>` operand is matched on its **path portion** — the patterns anchor on `(^|/)`, so `HEAD:.env` is not `.env` and used to pass — for the subcommands that can print a blob (`show`, `cat-file`, `diff`, `log`, `grep`, `ls-tree`); `git check-ignore` is deliberately excluded because it tests paths against ignore rules and never opens them. The path portion must be genuinely path-shaped (no whitespace, no further colon, not starting with `/`), which is what keeps ordinary colons — a URL, `git log --grep 'fix: thing'`, a `<src>:<dst>` refspec — out of the scan. Free-text option values (`git commit -m`, `git log --grep`, `gh issue create --title`) are **not** path operands, so a message that mentions `.env` is fine; file-taking options (`--body-file`, `-F`, `--pathspec-from-file`) still are. Public keys (`*.pub`) and placeholder templates (`*.example`, `*.sample`, `*.template`, `*.dist`) are deliberately **allowed**, through a revspec too (`git show HEAD:.env.example`, `git show HEAD:id_rsa.pub`). `.claude/settings.json` carries an independent `permissions.deny` block for the read side. |
| Unparseable, over-budget, or too deeply nested commands | `git push --force origin main "` (unbalanced quote); more than 4 levels of `$( … )` / `sh -c` nesting; input past any size bound | Fail **closed**. "I could not understand this, therefore it is safe" is the wrong direction, and so is "I ran out of analysis budget, therefore it is safe". |
| Unknown options and unknown subcommands, as a class | `git push --al`, `--har`, `--forc`, `--force-w`, `--mir`, `--pru`, `--del`; `-fu`, `-qf`, `-Dt`; `git pf`; `gh <anything not enumerated>` | This row is the architecture. git accepts any unambiguous long-option prefix, so `--forc` reaches `--force`; bundled short groups hide a letter inside `-fu`. Options are matched **exactly** against a per-subcommand table and bundled groups are exploded letter by letter, so a spelling nobody thought of fails closed **by construction**. Known-good bundles (`-vv`, `-am`, `-uall`) still work. |

### The Delivery-Controller merge class

**Owner decision, 2026-08-28.** A pull request targeting `develop` is
*internal* and must never wait on Human Owner review or an Owner merge. After
every applicable independent review and check has **passed**, the ACET
Delivery Controller updates the PR body, marks it ready, and merges it into
`develop`. The Human Owner reviews and merges only a release PR from
`develop` to `main`.

This is the most dangerous capability in the guard, so it is the one with the
most conditions. **Exactly three commands** are allowed, and only when **all
six** conditions below hold. Any condition that cannot be established is a
denial — the guard never infers and never defaults to allow.

| Allowed | Denied, in the same class |
|---|---|
| `gh pr edit <number> --body-file <path>` | `gh pr edit` with any other option — `--base` in particular would **retarget** a verified `develop` PR onto `main` — and `gh pr edit <number>` with no `--body-file` |
| `gh pr ready <number>` | `gh pr ready --undo`, and `gh pr ready` with no number |
| `gh pr merge <number> (--squash\|--merge) [--delete-branch]` | `--admin`, `--auto`, `--rebase`, `--repo`, every short option, every abbreviation, no method, two methods, no number, two numbers, a URL or branch name instead of a number |

1. **The grammar matches exactly.** Minimal option tables, long options only.
   Anything else is an unknown option, i.e. a parse failure, i.e. a denial —
   the same architecture as everywhere else in this file.
2. **An explicit PR number is present**, and is a plain decimal number. A bare
   `gh pr merge` acts on whatever PR the *current branch* happens to have:
   the same class of accident as a bare `git push` following an implicit
   upstream. A URL or branch name is refused because the guard would then
   resolve the target differently from the way it verifies the base ref.
3. **`--admin` is absent.** Denied **unconditionally** — on a `develop` PR,
   with a verified identity, in every spelling and position. `--admin` merges
   with administrator privileges, bypassing required status checks and
   required reviews, and those checks *are* the gate this decision preserves.
   Allowing the Delivery Controller to merge **after** the checks pass while
   also allowing it to **skip** them would make the delegation meaningless.
4. **Exactly one repository-approved merge method** (`--squash` or `--merge`).
   No method means the method comes from a repository default or an
   interactive prompt the guard cannot see; two methods are ambiguous.
   `--rebase` rewrites the commits it lands and is not approved.
5. **The identity verifies as `acet534bot-stack`.** A merge is a mutating
   operation like every other write in this family, so it fails closed on a
   missing `gh`, an unreachable API, or a wrong login.
6. **The base ref is positively verified as `develop`**, by querying it with
   `gh pr view <number> --json baseRefName` inside the same
   subprocess/timeout/cache machinery as the identity probe (6 s, so that the
   worst case — identity probe plus base probe — still lands inside the
   declared 20 s hook timeout).

Condition 6 is the one the whole class rests on, so its failure modes are
enumerated rather than summarised. **Every one of these is a denial**, and
each has its own fixture:

| Base-ref probe outcome | Decision |
|---|---|
| `baseRefName` is `develop` | the only ALLOW |
| `baseRefName` is `main` | **DENY** — production is the Human Owner's, never an agent's |
| `baseRefName` is anything else (e.g. `release/1.0`) | **DENY** — only `develop` is delegated |
| `gh` is absent from `PATH` | **DENY** |
| `gh pr view` exits non-zero (network failure, API error, unknown PR) | **DENY** |
| `gh pr view` returns no output | **DENY** |
| the response is not valid JSON | **DENY** |
| the response is valid JSON but not an object | **DENY** |
| `baseRefName` is missing, `null`, non-string, or blank | **DENY** |
| the probe times out | **DENY** (`run()` reports a failure, which is the row above) |

A merge is irreversible from the agent's side, so "unknown" must never mean
"allowed" here — the same rule already applied to an unresolvable push
destination, applied to the more dangerous operation.

The `gh api` equivalents of merging stay denied and are **not** an alternative
route: `gh api -X PUT …/pulls/N/merge` is blocked by the GET-only rule and
`gh api graphql … mergePullRequest` by the no-GraphQL rule. Neither carries a
base-ref check, which is precisely why `gh pr merge` is the sanctioned path.
`gh pr close` and `gh pr reopen` remain denied outright. Nothing about
`main` changed: `git push` to `main`, a merge of a `main`-based PR, and
branch-protection changes are unchanged and unwaivable.

### How commands are parsed

Parsing is structural, not a substring match:

1. heredoc bodies are classified by **who consumes them**: a body fed to a
   file or to an interpreter (`cat > doc.md <<EOF`, `python3 - <<'PY'`) is
   skipped as **data**, so writing documentation that quotes a blocked
   command is not itself blocked; a body fed to a **shell** (`sh <<EOF`,
   `bash <<'EOF'`, `cat <<EOF | sh`) is a command list and is re-parsed;
2. `\`-continued lines are rejoined, and a quoted string spanning several
   lines is absorbed until it tokenizes — for at most 60 lines / 40 000
   characters, after which the command is denied as unparseable;
3. command substitutions (`$(…)`, backticks) are extracted and classified
   **recursively** — `gh pr create --body "$(cat body.md)"` (the idiom the
   work order requires) stays allowed, while `echo $(git push --force …)` is
   denied because the inner command is denied;
4. each line is tokenized with `shlex` and split on chain operators
   (`&&`, `||`, `;`, `|`, `&`, subshell parentheses);
5. redirection operands are recorded (`<`/`<<<` as reads, `>`/`>>` as writes)
   and checked, instead of being dropped. A leading **file-descriptor digit**
   attached to the operator (`2>&1`, `2>/dev/null`, `1>&2`, `2>>log`, `0<f`)
   is stripped first, because `shlex` splits the punctuation run off the word
   and used to emit the descriptor as a *positional argument*: `git push -u
   origin wo/X` was allowed while `git push -u origin wo/X 2>&1` was denied
   for "supplying 3 positional arguments", and `git status 2>&1` was allowed
   only because it has no positional count to break. That was a tokenizer
   bug, not a policy — it changed the decision based on where output goes,
   and `2>&1` is how stderr is captured everywhere. Stripping follows bash's
   own rule (digits must be at a word boundary *and* attached to `<`/`>`), so
   `cmd >2>&1` keeps `2` as the output filename, `cmd a2>&1` keeps `a2` as a
   word, `cmd 2 >&1` keeps the space-separated `2` as an argument, and quoted
   text (`git commit -m "see 2>&1"`) is untouched. The token removed is always
   a bare digit run — never a branch, remote, path or command — so no denial
   can be redirected away: `git push --force origin main 2>&1` stays denied,
   and `gh pr merge 2>&1` correctly reads as *bare* `gh pr merge`, which is
   what bash would run and is denied for naming no pull request;
6. a shell that reads its command list from **stdin** on the same line
   (`echo '<cmd>' | sh`, `printf … | bash`) has the literal text of the
   emitters on that line re-parsed — the same reasoning that closed the
   heredoc case, so coverage does not depend on a formatting choice. A shell
   fed from a stream whose contents are unknowable (`curl … | sh`,
   `cat script.sh | sh`) is still not inspected;
7. **classification is positional, not head-only** — see the next section;
8. each restricted-family slice is parsed against its own **argv grammar**:
   options must match a per-subcommand table exactly, bundled short groups
   are exploded letter by letter, and a value-taking option's value is
   recorded as DATA. That last point is why `git commit -m 'HOME=/tmp'` is a
   commit message rather than an identity assignment, why `git grep terraform
   docs/` is a search rather than an invocation of terraform, and why `git
   log --grep .env` is not a read of a secret file.

### Why there is no list of "wrapper" binaries

There used to be one, and it was a bypass. `env`, `command`, `nice`, `nohup`,
`time`, `stdbuf`, `exec`, `builtin` were stripped before dispatch — so
`timeout`, `xargs`, `setsid`, `sudo`, `flock`, `strace`, `unshare`,
`systemd-run`, `script`, `find -exec`, `runuser`, `doas`, `ionice`,
`taskset`, `watch`, `chroot`, and anything else nobody had thought of made
**every rule inert**, including the identity-denial class. Enumerating
wrappers is enumerable-badness applied to the wrong axis.

The guard classifies from **every token** of a simple command, not only the
first. A restricted-family binary is an invocation when it is:

- token 0 (after any `VAR=value` prefix), matched on its **basename**, so
  `/usr/bin/terraform apply` and `./bin/git push …` are caught; or
- any later token that is a **bare name** (`git`, `terraform`) or an
  **explicit executable path** (`/x`, `./x`, `../x`, `~/x`) *and* is followed
  by at least one more token — the wrapper shape, recognised without naming a
  single wrapper.

`timeout 30 env -u GH_CONFIG_DIR gh pr merge 1` is therefore denied three
times over, and so is `stdbuf -o0 git push --forc origin main` even though
`stdbuf` appears nowhere in the file.

A **mention is not an invocation**, and that distinction is structural rather
than a list of exceptions:

- a trailing family name is a mention: `which terraform`, `command -v aws`,
  `echo 'terraform'`, `man git`, `type git`, `ls -la git`, `file git`;
- a family name inside a path operand is a mention, because it is not a bare
  name and not an explicit executable path: `git add infra/terraform`,
  `ls docs/aws`, `mkdir -p infra/terraform`, `rm -rf build/vercel`,
  `git mv src/render src/renderer`;
- the **positionals of a family command that parsed** are operands, never
  nested commands, so `git add ./infra/terraform src/` is a path;
- **data operands are excluded**: the pattern argument of
  `grep`/`rg`/`sed`/`awk`, the value of `-e`/`-f`/`--regexp`/`--include`/
  `-name`, the `-c`/`-e` script of `python3`/`node`/`perl`, and the first
  positional of `git grep`. Without that, `grep -rn terraform docs/` and
  `grep -rn '.env' docs/` were denied — i.e. the guard obstructed auditing
  its own policy.

What remains is a small, disclosed class of **honest false positives**:

- an unquoted `echo git push --force origin main` is denied (quote it and it
  is allowed);
- an absolute path whose basename is a family binary, in the middle of a
  path list, reads as a wrapper invocation: `mkdir -p /opt/terraform /opt/x`
  is denied, while the relative `mkdir -p infra/terraform` is not.

Both are the same fail-closed bias already chosen for unparseable input, and
both are preferred to a bypass. Do not "fix" one of these by narrowing the
scan; raise a decision request.

### Amending policy

Under an allowlist, widening policy means **adding a grammar**, which is a
visible diff in a named table rather than a subtle weakening of a regular
expression. The tables are:

| Constant | Governs |
|---|---|
| `IDENTITY_ENV_VARS`, `IDENTITY_ENV_VAR_PATTERNS` | which variables count as identity/config re-selection |
| `SENSITIVE_GIT_CONFIG_PREFIXES` | which `git -c <key>=…` keys re-select credentials/transport |
| `GIT_SUBCOMMAND_SPECS`, `GIT_PUSH_SPEC`, `GIT_GLOBAL_*` | every reachable `git` subcommand and its exact option table |
| `GIT_REMOTE_READ_VERBS`, `GIT_REFLOG_WRITE_VERBS`, `GIT_WORKTREE_READ_VERBS`, `GIT_STASH_READ_VERBS` | which verbs of a partly-allowed `git` subcommand read rather than write |
| `GIT_PATH_TEST_SUBCOMMANDS` | `git` subcommands whose operands are paths **tested against rules**, never opened, so the secret-path read scan must not fire on them (`git check-ignore -v .env`) |
| `GIT_REVSPEC_PATH_SUBCOMMANDS` | `git` subcommands that can **print a blob** named by a `<rev>:<path>` operand, so the path portion of such an operand is scanned as a read (`git show HEAD:.env`). `check-ignore` is excluded, by the row above |
| `GH_READ_COMMANDS`, `GH_WRITE_COMMANDS`, `GH_API_SPEC` | every reachable `gh` (noun, verb) and its exact option table |
| `GH_DELIVERY_PR_COMMANDS`, `GH_DELIVERY_BASE_REF`, `GH_PR_MERGE_METHOD_FLAGS`, `GH_PR_NUMBER_RE`, `GH_BASE_REF_PROBE_TIMEOUT` | the Delivery-Controller class: which `gh pr` verbs it covers, the one base ref it may target, the approved merge methods, the shape of an acceptable PR number, and the base-ref probe timeout |
| `FD_PREFIX_BOUNDARY` | which characters may precede a redirection's file-descriptor digits (`>`, `<` and `&` are deliberately excluded) |
| `DEPLOY_BINARIES`, `PUBLICATION_BINARIES`, `CREDENTIAL_BINARIES`, `PACKAGE_MANAGERS`, `PACKAGE_PUBLICATION_VERBS` | restricted-family membership |
| `SECRET_PATH_PATTERNS`, `SECRET_PATH_EXEMPT_SUFFIXES`, `GIT_REVSPEC_PATH_RE`, `FREE_TEXT_OPTIONS` | the secret-path surface, including the `<rev>:<path>` spellings of it |

All of them are documented in the script as **amendable only by an approved
work order plus an ADR**. That is the deliberate, reviewable seam for the
CI/status-check work order that issue #1 §7 says follows next: it will
legitimately need `gh run`/`gh workflow` reads and possibly `actions/*`, and
it must widen a named table explicitly — with a fixture for the new
capability *and* a fixture for what must stay denied — rather than an
implementer quietly loosening the parser.

Two consequences of the allowlist are deliberate scope decisions, not
oversights, and either would need a work order to change:

- **Branch creation and switching are denied.** `git checkout` and
  `git switch` are absent from the table as whole families, and `git stash`
  is narrowed to its read-only verbs, so an agent cannot create or change the
  checked-out branch, nor shelve the working tree.
  `git branch wo/<ID>-<slug>` (create without switching) is allowed, as is
  `git init` for a **new, empty scratch** repository — creating one destroys
  nothing, and `git init -b main <dir>` names the initial branch of *that*
  repository, which is not this repository's protected `main`. If a future work order needs an
  agent to create and enter its own work branch, that needs an explicit
  grammar — for example `git checkout -b <wo/…>` only, with no pathspec
  form, no `-f`, and no switching to an existing branch.
- **`gh pr close`/`reopen` stay denied.** `gh pr merge`/`ready`/`edit` are
  allowed only in the Delivery-Controller class documented above — one
  grammar each, and only against a base ref positively verified as
  `develop`. Widening that class (a new merge method, a second base ref, a
  `pr edit` option) means editing a named table plus an ADR, exactly like
  every other widening here. Note that the class is *narrower* than the noun,
  not a blanket unlock of `gh pr`.

## What these hooks do NOT protect against

State these plainly rather than relying on the hook as a guarantee:

- **`Write` and `Edit` are inspected for secret paths only.** Any role
  holding `Write`, `Edit`, or `Bash` can still rewrite `CLAUDE.md`,
  `.claude/settings.json`, these hooks, or the fixture suite, and re-run the
  suite to produce a green result. The `permissions.deny` block in
  `.claude/settings.json` is a second layer for the **read** side only
  (`Read`/`Grep`/`Glob` on secret paths); it is not a governance-path control
  and it does not protect itself. The secret-path check exists because
  `echo x > .env` being denied while `Write(file_path=".env")` was allowed
  was one rule contradicting itself.
- **The guard inspects a proposed command string, not the process that
  runs.** A *literal* `eval '…'` and a literal `alias x='…'` definition are
  re-parsed, but an alias or shell function that **already exists**, a
  modified `~/.bashrc`, `$PATH` shadowing, variable indirection
  (`eval "$CMD"`), and base64/obfuscated payloads all still defeat it.
  `PATH` is deliberately *not* in `IDENTITY_ENV_VARS` because denying every
  `PATH=` prefix would break ordinary work — so `PATH`-based shadowing of
  `git`/`gh` remains an open bypass. Renaming or symlinking a family binary
  to a name outside the family tables has the same effect.
- **A payload the guard cannot read is not inspected.** `curl … | sh`,
  `cat script.sh | sh` and `echo <base64> | base64 -d | sh` feed a shell from
  a stream whose contents are not in the command string; `python3 -c '…'` /
  `perl -e '…'` carry a program in a language the guard does not parse — the
  script argument is deliberately excluded from scanning so that
  `grep -rn '.env' docs/` is not denied. `ssh host '…'` runs on another
  machine entirely. A *literal* `echo '<cmd>' | sh` **is** now re-parsed, and
  so is a heredoc fed to a shell; the residue is the cases where the text
  genuinely is not present to read. None of these is closable by a string
  inspector; all are subsumed by the fact that a `Bash` grant is already
  arbitrary code execution.
- **`Grep` content patterns are not inspected.** Only `Glob`'s `pattern`,
  `Grep`'s `glob` filter, and either tool's `path` are matched against the
  secret-path list. `Grep(pattern=".env")` is a content search and is
  allowed, so a directory-scoped `Grep` can still surface the contents of a
  secret file that exists in the tree. That is a deliberate trade against
  blocking audits of this repository's own policy.
- **A heredoc body fed to a non-shell interpreter is still invisible.**
  `python3 - <<'PY' … PY` can carry a payload the guard never inspects. A
  `Bash` grant already implies arbitrary code execution, so this is a
  deliberate trade-off. Bodies fed to `sh`/`bash`/`busybox sh`, and bodies
  piped into one, **are** re-parsed — that spelling is an ordinary
  multi-line-script idiom, not obfuscation, and leaving it uninspected made
  the guard's coverage depend on a formatting choice.
- **`cd` is not tracked**, and this **qualifies the "fail closed" claim in
  the protected-branch row above**. `-C`/`--git-dir`/`--work-tree` are
  honoured, so `git -C /other/repo push` is evaluated in that repository and
  fails closed when its branch cannot be resolved. A preceding `cd` is not:
  `cd /other/repo && git push` resolves a branch successfully — in the
  *wrong* repository — so the fail-closed property does not apply to it, and
  the command is allowed. The two statements must be read together. The same
  caveat applies to the **base-ref probe**: `gh pr view <n> --json baseRefName`
  resolves the repository from the guard's own working directory, so a
  preceding `cd` into another checkout would have it answer about *that*
  repository's PR #n. `--repo`/`-R` is denied on the merge class for exactly
  this reason — it is the spelling the guard can see — but `cd` is not, and
  that residue is real. It is bounded by the fact that the base ref must still
  verify as `develop` and the identity must still verify as
  `acet534bot-stack`.
- **A `gh` alias that already exists is not resolved.** `gh alias set` is now
  denied, which closes the composition, but an alias created before this
  version (or outside the guard) still resolves to an unknown noun.
- **It is client-side and self-modifiable.** Only server-side controls
  (branch protection, required review) close that, which is why the identity
  denial class above matters so much: an admin-capable credential reachable
  from the agent's shell could remove the server-side control that the whole
  defense-in-depth argument rests on. See `ADR-0003` — that risk is **not**
  closed by this file.

## Failure behaviour, per decision point

Every **CLOSED** row below has at least one fixture in `tests/` asserting it;
that is a hard rule for this table, because a README that claimed a closure
with no test behind it is precisely how SEC-25 happened.

| Decision point | Direction on failure | Why |
|---|---|---|
| Unknown option, abbreviated long option, or bundled short group with an unlisted letter | **CLOSED** (deny) | The architecture. An option outside the table is a parse failure, and a parse failure is a denial — so a spelling nobody enumerated fails closed by construction. |
| Unknown `git` subcommand or unknown `gh` (noun, verb) | **CLOSED** (deny) | Same reason, one level up: an alias or a newly released command has no path through. |
| `gh api` with any method other than GET | **CLOSED** (deny) | Restricting the method subsumes every endpoint list, including endpoints that do not exist yet. |
| `gh api graphql`, in every spelling | **CLOSED** (deny) | Read-vs-write requires parsing a second language that can arrive from a file or an alias. |
| `gh api user` unavailable / times out / wrong actor, on a `gh` write | **CLOSED** (deny) | Identity cannot be confirmed. A merge counts as a write here: it is checked against `EXPECTED_ACTOR` like every other one. |
| PR base ref not positively verified as `develop`, on `gh pr merge`/`ready`/`edit` — `gh` absent, non-zero exit, no output, malformed JSON, JSON that is not an object, missing/`null`/blank `baseRefName`, or a timeout | **CLOSED** (deny) | The base ref is the *only* thing separating an authorized internal merge from an unauthorized production merge, and a merge is irreversible from the agent's side. The guard does not infer the base and does not fall back to a default. One fixture per row of the table in "The Delivery-Controller merge class". |
| `--admin` on `gh pr merge` | **CLOSED** (deny), regardless of identity **and** regardless of base ref | It bypasses the required status checks and independent reviews that the Owner's decision preserves; a delegation to merge *after* the gate cannot include the power to skip the gate. |
| `gh pr merge` with no explicit PR number | **CLOSED** (deny) | It would act on the current branch's PR implicitly — the same class of accident as a bare `git push`. |
| Owner-only `gh` operation classes | **CLOSED** (deny), regardless of identity | Identity is not authorization. |
| Identity/config-selection variable, flag, or `gh auth`/`gh config` subcommand touched | **CLOSED** (deny) | The guard cannot vouch for an environment or configuration the command changes. |
| Branch or upstream resolution failure on `git commit`, or on a `HEAD`/`@`/`@{u}` push destination | **CLOSED** (deny) | The asset being protected is `main`/`develop`; "unknown" must not mean "allowed". |
| Tokenizer `ValueError` (unbalanced quoting) | **CLOSED** (deny) | Unparseable input must not silently skip every rule. |
| Line absorption exceeds 60 lines / 40 000 characters; any size bound (command length, line length, line count, token count, family-slice count, heredoc openers) | **CLOSED** (deny, as unparseable) | Bounds the cost *and* keeps the direction. Previously unbounded: 3 000 lines with one stray quote cost 195 s, which handed the fail-closed guarantee to a hook timeout. Measured now: 0.15 s at 6 000 lines, 0.36 s for 3 000 clean lines. |
| Analysis budget (5 s) exhausted | **CLOSED** (deny) | "I could not finish analysing this" is treated exactly like "I could not parse this", and the budget expires well inside the declared 20 s hook timeout. |
| Nesting deeper than `MAX_PARSE_DEPTH` (4) | **CLOSED** (deny) | Same condition as "cannot parse", so the same direction. |
| Internal exception while analysing a **`Bash` command** | **CLOSED** (deny) | Changed in cycle 4. A half-completed analysis is an unfinished one; this is the surface the guard exists for, and a systematic bug is loud rather than silent. |
| Malformed / empty / wrong-typed hook stdin | OPEN (allow) | stdin is produced by Claude Code, not by the agent; denying over it would break every tool call. |
| Internal exception in **path analysis** (`Read`/`Write`/`Edit`/`Grep`/`Glob`) | OPEN (allow), with a note on stderr | Deliberately different from the `Bash` row: if this failed closed too, a guard bug would deny the very `Write` needed to repair it. Keeping one repair path open is what stops FR-02's self-locking failure. |
| Hook script unreadable / `$CLAUDE_PROJECT_DIR` unset or wrong / `python3` absent | OPEN (exit 0), **with a `NOT ACTIVE` warning on stderr per call and in the SessionStart banner** | See below. |
| `Write` / `Edit` to a non-secret path, and every other tool | OPEN (no-op) | Not covered by design; see the section above. |

### The hook must not be able to brick a session

`.claude/settings.json` does **not** invoke `python3 "$CLAUDE_PROJECT_DIR/…"`
directly. A missing script or an unset `$CLAUDE_PROJECT_DIR` makes `python3`
exit `2`, and `PreToolUse` treats exit 2 as a *blocking* error — every tool
call in the session would be denied, including the `Write` needed to restore
the file. That is self-locking.

Each hook is therefore registered through a small `sh -c` guard that checks
the script is readable and that `python3` exists, prints a warning to stderr,
and exits `0` otherwise:

```sh
sh -c 'h="$CLAUDE_PROJECT_DIR/.claude/hooks/pre_tool_use_guard.py"; [ -r "$h" ] || { echo "[Finora guard] WARNING: PreToolUse guard NOT ACTIVE ..." >&2; exit 0; }; command -v python3 >/dev/null 2>&1 || { echo "..." >&2; exit 0; }; exec python3 "$h"'
```

The trade this makes is real and was previously understated: five plausible
conditions (`$CLAUDE_PROJECT_DIR` empty, unset, or wrong; the hook file
unreadable; `python3` absent) turn the **entire** guard off. Documenting the
direction did not make it detectable, so two signals were added: the stderr
warning above on every affected call, and the `PreToolUse guard: ACTIVE /
NOT ACTIVE` line in the SessionStart banner. Both are asserted by fixtures.

Each hook also declares an explicit `"timeout": 20` (seconds). Without it the
harness default applies, and nobody had recorded what that was; an
undeclared timeout is where a fail-closed guarantee quietly becomes a skipped
hook.

`[ -r "$h" ]` is a readability test, not an integrity test: a guard file that
has been emptied or replaced passes it. That is inherent to a client-side,
self-modifiable control and is recorded as a residual limit in `ADR-0002`.

## Validating the configuration

```bash
# settings.json is valid JSON
jq empty .claude/settings.json && echo OK
python3 -c "import json; json.load(open('.claude/settings.json'))" && echo OK

# both hook scripts parse as valid Python
python3 -m py_compile .claude/hooks/session_start_context.py
python3 -m py_compile .claude/hooks/pre_tool_use_guard.py

# run the safe, non-destructive fixture suite (see tests/)
python3 .claude/hooks/tests/run_fixture_tests.py

# agent role definitions
python3 .claude/agents/tests/validate_agents.py
```

`.claude/settings.json` also carries a `permissions.deny` block covering
`Read`/`Grep`/`Glob` on the secret-path families. It is an **independent**
second layer: it is enforced by Claude Code's own permission system rather
than by this hook, so an emptied or buggy guard still leaves it standing, and
a deleted deny list still leaves the guard. It deliberately does **not** list
`*.example`, `*.sample` or `*.pub`, so templates and public keys stay
readable exactly as the hook allows them. Fixtures prefixed `settings:`
assert its presence, its coverage, and that absence of over-block.

The fixture suite is **hermetic**: it makes no decision that depends on the
network, on `gh` being authenticated, or on which account `gh` resolves to.
Fixtures that need a particular identity **or a particular PR base ref** use a
fake `gh` shim on `PATH` that answers both probes the guard makes
(`gh api user` and `gh pr view … --json baseRefName`), so every base-ref
outcome — `develop`, `main`, another branch, a non-zero exit, no output,
malformed JSON, a missing field — is exercised without a network call. The
suite **never executes any `gh` mutation**: it only pipes a JSON *description*
of a proposed tool call to the guard's stdin, so no fixture can merge, close
or edit a real pull request. A fixture asserting "`gh` absent from `PATH`"
builds a directory containing only a `git` symlink rather than reusing
`env_with_path`, because `git` and `gh` usually share `/usr/bin` and a PATH
built from `git`'s directory still resolves a real `gh` — which would make
that fixture pass for the wrong reason. A live identity probe runs at the end,
but it is clearly separated, informational, and does **not** affect the exit
code — so the Owner, a fresh clone, and a future CI runner all get the same
result. Cite "the suite exits 0" plus the pasted tail, not a frozen fixture
count: the count changes every time a regression fixture is added.

**A green suite is not evidence that the guard is running.** Almost every
fixture invokes the script *by path*; only the `registration:` and
`session-start:` fixtures exercise the `.claude/settings.json` command. The
suite prints this limitation in its own summary. For "is it actually wired
in?", read the SessionStart banner.

To check hermeticity, shadow `gh` on `PATH` with a fake that reports a
different login (the technique the suite itself uses). Do **not** try to
check it by unsetting `GH_CONFIG_DIR`: that is an identity re-selection and
the guard denies it, correctly.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| SessionStart shows "PreToolUse guard: NOT ACTIVE" | The registration cannot resolve the script or `python3` | Fix the listed condition. Until then **no local rule is enforced**; only GitHub branch protection applies |
| SessionStart shows "GitHub identity: unverified" | `gh` missing, not authenticated, or offline | `gh auth status`; hooks fail open here (informational only) |
| A command you expected to run is denied | `pre_tool_use_guard.py` matched a policy rule | Read the `permissionDecisionReason` — it names the rule, the sanctioned alternative, and the escalation route. Raise a decision request; do not rephrase the command until it passes |
| "`'--x'` is not an option this grammar accepts" on a harmless option | The option is simply not in that subcommand's table. This is the allowlist working, not a bug report about your option | Use a documented form of the command. If the option is genuinely needed for the work, amend the table under a work order + ADR and add both fixtures — do **not** widen the parser to make one command pass |
| "`git <sub>` is not one of the supported subcommands" | Whole families (`checkout`, `switch`, `reset`, `restore`, `clean`, `rebase`, `merge`, …) are outside the grammar by design | See "Amending policy": branch switching in particular is a known, deliberate scope gap |
| "`git stash <verb>` …" / "`git worktree <verb>` is not a read-only …" | Only the read-only verbs of these two families are supported | Use `git stash list`/`git stash show` and `git worktree list`; a mutating verb needs an approved work order |
| A denial mentions a binary you only *mentioned* | Almost all mention cases are now allowed. What remains: an absolute path whose basename is a family binary in the middle of a path list (`mkdir -p /opt/terraform /opt/x`), and an unquoted `echo git push …` | Quote the argument or use a relative path. Do not narrow the scan to fix one case |
| "could not be parsed safely (unbalanced quoting)" | The command's quoting could not be tokenized, or absorption hit the 60-line bound, so the guard failed closed | Simplify the quoting — e.g. write a long body to a file and use `--body-file`, or split a chain into separate calls |
| "nests … more deeply than the guard will analyse" | More than 4 levels of `$( … )` / `sh -c` nesting | Flatten it into separate tool calls |
| "the guard raised an internal error while analysing this command" | A bug in the guard. `Bash` analysis fails **closed**, so the command was denied | Report it as a hook defect. `Write`/`Edit` still work — that is deliberate, so the guard can be repaired from inside the session |
| A dangerous command was NOT denied | Parsing gap (alias/function, `PATH` shadowing or a renamed binary, `cd` into another repo, `eval "$VAR"`, obfuscation, a stream piped into a shell, a non-shell heredoc body) | See "What these hooks do NOT protect against"; file a governance decision to extend the rule, and never rely on the hook alone |
| No tool call works at all, with a Python "can't open file" error | Should be impossible now — the `sh -c` registration exits 0 when the script is unreadable | Verify `.claude/settings.json` still uses the `sh -c` wrapper; if it was replaced by a bare `python3 …` invocation, restore the wrapper |
| Hook errors with a Python traceback in the transcript | Bug in the hook script | The `try/except` in `__main__` fails open and prints a note on stderr; a raw traceback reaching the tool result is itself a bug |
| "the pull request's base ref could NOT be determined" | The base-ref probe did not return a trustworthy `baseRefName`: `gh` missing, unauthenticated, offline, a wrong PR number, or a malformed response | This is fail-closed working as designed. Fix the underlying condition (`gh auth status`, network, the PR number) and retry. Do **not** work around the check — the base ref is the only thing separating an internal merge from a production one |
| "targets a pull request whose base ref is 'main'" | The PR is a release PR | Leave it to the Human Owner. The Delivery Controller merges only `develop`-based PRs |
| "`--admin` is denied unconditionally" | `--admin` bypasses the required checks and reviews the merge delegation is conditioned on | Merge without `--admin`, after the checks and independent reviews have actually passed |
| `PreToolUse` hook seems to hang | Most likely a `gh` probe: the `gh api user` identity probe (8 s subprocess timeout) and, for the Delivery-Controller class only, the `gh pr view … --json baseRefName` base-ref probe (6 s). Both are cached per hook process, and 8 + 6 s is inside the declared 20 s. Parsing itself is bounded: 6 000 unbalanced lines answer in ~0.2 s | Check `gh auth status` and network. A hang longer than the declared `"timeout": 20` in `.claude/settings.json` is a bug — report it rather than retrying, because a retry loop is the behaviour the denial messages warn against |

## Adding or changing a rule

Hook changes are governance changes: they alter enforced policy, not just
documentation. Record the change as a decision
(`docs/decisions/`, using `ADR-TEMPLATE.md`) before or alongside the edit,
add a fixture that pins the new behaviour **and** a fixture that pins what
must stay allowed, and re-run the suite in `tests/` before committing.
