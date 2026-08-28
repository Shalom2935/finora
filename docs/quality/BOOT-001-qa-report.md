# QA Report: BOOT-001

- **Reviewer:** QA Engineer (`.claude/agents/qa-engineer.md` role), running in a
  session independent of the implementer's bootstrap session. This report was
  produced without editing any implementation, governance, hook, settings,
  template, or requirements file, and without committing, pushing, opening a
  PR, commenting on the issue, merging, deploying, or making any repository-
  administration change.
- **Date:** 2026-08-28
- **Work order / issue:** [#1](https://github.com/Shalom2935/finora/issues/1) (BOOT-001)
- **PR reviewed:** none exists yet — reviewed as branch + commit SHA
  (pre-PR, pre-commit): branch `wo/BOOT-001-governance`, HEAD
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981`, plus the complete uncommitted
  working tree on top of that commit.
- **Verdict (current — cycle 3, 2026-08-28): FAIL (narrow).**
  All 13 prior QA findings (QA-1 … QA-13) are resolved and independently
  re-verified — including QA-7, the cycle-2 gate — and criterion 9 is now met.
  But **acceptance criterion 7 is literally unmet**: flag spellings `git` itself
  accepts (`git push -fu`, `git push --al`, `git reset --har`,
  `git branch -Dt main`) and `gh api graphql -F query=@file` defeat five of the
  denial classes issue #1 §5.B enumerates, and `.claude/hooks/README.md`
  affirmatively claims two of them are denied. Seven new findings are filed
  (QA-14 … QA-20): **1 High (QA-20)**, 2 Medium, 3 Low, 1 Informational.
  **§C3.10 recorded a PASS and is SUPERSEDED by §C3.13**, which explains why the
  verdict changed and preserves the earlier reasoning rather than deleting it.
  The `security-reviewer` and `failure-reviewer` cycle-3 verdicts are also
  **FAIL** (SEC-25 High; FR-31 High), and three blocking Owner questions
  (`OQ-0007`, `OQ-0008`, `OQ-0011`) are open. This is a **narrow** FAIL on the
  strongest of the three remediation cycles — see §C3.13.f for what turns it
  into a PASS.
- **Verdict (cycle 2, 2026-08-28 — kept as history): FAIL (narrow).** Every cycle-1
  finding (QA-1 … QA-5) is resolved and re-verified, there is no Blocker and no
  High finding left, and there are zero regressions — but acceptance criterion 9
  is literally unmet in the tree as it stands (QA-7). See
  "Cycle 2 re-verification (2026-08-28)" below for the full re-check, findings
  QA-6 … QA-13, and exactly what turns this into a PASS.
- **Verdict (cycle 1, 2026-08-28 — kept as history): FAIL** (not ready for PR).
  See "Overall verdict" for the exact blocking reasons; most content
  deliverables are strong and complete, but two reproducible hook-bypass
  defects and several not-yet-performed process steps prevent a PASS.

## 0. Pre-review environment verification

| Check | Command | Result |
|---|---|---|
| GitHub identity | `gh api user --jq .login` | `acet534bot-stack` ✅ |
| Current branch | `git branch --show-current` | `wo/BOOT-001-governance` ✅ |
| HEAD commit | `git rev-parse HEAD` | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` ✅ |
| `origin/main`, `origin/develop`, local `main`/`develop` all at baseline | `git fetch origin --dry-run -v`; `git rev-parse origin/main origin/develop main develop` | All four resolve to `84b6a4256f2ad106fc2b437b20e6b8cce015c981`; `git fetch --dry-run` reported both remote refs `[up to date]` ✅ |
| Working-tree change count | `git status --porcelain=v1 -uall \| grep -c '^??'` / `'^ M'` / total | 52 untracked + 1 modified (`README.md`) = 53 total ✅ matches the stated 52 new / 1 modified |
| No mutation occurred | `gh issue view 1 --json comments --jq '.comments\|length'` → `0`; `gh pr list --state all` → `[]`; `git reflog -20` shows only `checkout`/`reset` events, all at `84b6a42`; `git ls-remote --heads origin` shows only `main`,`develop` (no `wo/BOOT-001-governance` pushed); `gh api repos/Shalom2935/finora --jq '{visibility,default_branch}'` unchanged (`public`, `main`) | Confirmed — no commit, push, PR, issue comment, merge, deployment, or repo-admin action has occurred ✅ |

I re-ran every one of these checks myself; none of the above was taken on
the implementer's word.

## Scope of this review

Checked: every BOOT-001 acceptance-criteria item (issue #1 §8) against the
actual working tree; the exact file inventory against issue #1 §5's
required-deliverables list; all 13 agent definitions' frontmatter and
delegation restrictions; JSON validity of `.claude/settings.json`; Python
compilation of all `.py` files; internal Markdown link reachability from
`README.md`; hook behavior via the implementer's own fixture suite *and*
independent adversarial variants I constructed myself; secret-path
protections; absence of credentials/machine-specific absolute paths;
requirements/decision/traceability consistency; consistency of the
documented lifecycle and review sequence; and reproducibility of every
validation the implementer's status note (`docs/status/BOOT-001-status.md`)
claims was run.

Not checked (explicitly out of scope for this role): a full security review
(secrets/privilege-creep review is `security-reviewer`'s report, not filed
yet) and a full failure review (`failure-reviewer`'s report, not filed
yet). This QA report's hook findings below overlap with what a security
review would also flag; they are reported here because they directly block
an acceptance criterion ("Safe fixture tests prove ... prohibited commands
are denied") and are trivially reproducible without any dangerous
execution.

## Acceptance-criteria check (issue #1 §8)

| # | Criterion | Checked how | Result |
|---|---|---|---|
| 1 | Every required artifact exists and is reachable from `README.md` | Diffed issue #1 §5.A–I deliverable list against `git status --porcelain=v1 -uall` (53-file inventory); wrote an independent Markdown-link checker (`/tmp/link_check.py`) that resolves every relative link in all 47 tracked/untracked `.md` files against the filesystem | **Pass.** All 51 non-README required files exist; link checker found 49 local links checked, 0 broken. Deep artifacts (agent files, ADR/status/work-order templates) are reachable via one hop through their section `README.md`/index files, which are themselves linked from the root `README.md`. |
| 2 | Authority, scope, Scribe ownership, decision flow, escalation thresholds unambiguous | Read `CLAUDE.md`, `docs/governance/team-charter.md`, `operating-model.md`, `raci.md`, `escalation-policy.md` in full; cross-checked wording against issue #1 §3–4 | **Pass.** RACI has exactly one "A" per row; escalation thresholds in `CLAUDE.md` §1 and `escalation-policy.md` match issue #1 §4 verbatim in substance. |
| 3 | `CLAUDE.md` concise, factual, consistent with governance docs | `wc -l CLAUDE.md` → 123 lines (< 200 target); spot-diffed against `docs/governance/*` for contradictions | **Pass.** No contradiction found; content matches the copy provided as this session's own project instructions. |
| 4 | Every subagent file has valid frontmatter, unique name, least-privilege tools, explicit handoffs | Ran implementer's `python3 .claude/agents/tests/validate_agents.py` (exit 0); **independently** re-validated all 13 frontmatter blocks with `yaml.safe_load` (not the implementer's simplified parser) — all 13 parsed as valid YAML dicts with `name`/`description`/`tools`; manually read all 13 files' `## Handoff rules` sections | **Pass.** 13 unique lowercase-hyphenated names matching filenames; `engineering-lead` carries exactly the 12-role `Agent(...)` allowlist with no self-delegation; `qa-engineer`/`security-reviewer`/`failure-reviewer` hold no `Agent(...)` grant and no `Edit` tool (independently confirmed by reading their frontmatter, not just trusting the validator). |
| 5 | `.claude/settings.json` valid JSON, official schema reference | `python3 -c "json.load(...)"` succeeded; schema URL `https://json.schemastore.org/claude-code-settings.json` present; `curl -o/dev/null -w '%{http_code}'` → `301` (redirects, i.e. reachable, not dead) | **Pass.** |
| 6 | Hook configuration matches installed Claude Code behavior, uses structured decisions | Read both hook scripts in full; confirmed `PreToolUse` denials use the documented `hookSpecificOutput.permissionDecision` structured JSON (not raw exit-2/stderr); observed the live `SessionStart` hook output for this very session and confirmed it matches what `session_start_context.py` produces line-for-line | **Pass on structure; see Findings QA-1 and QA-2 for correctness gaps in the decision logic itself.** |
| 7 | Safe fixture tests prove allowed commands stay allowed and prohibited commands are denied; no destructive command actually executed | Ran `python3 .claude/hooks/tests/run_fixture_tests.py` myself: **45/45 fixtures passed**, reproducing the implementer's claim exactly. Additionally constructed **6 new adversarial variants** never executed destructively (each is only a JSON description piped to the hook's stdin — the hook itself never runs `tool_input.command`, confirmed by reading `pre_tool_use_guard.py`, which only ever calls `subprocess.run` on `git`/`gh` diagnostic commands it constructs itself, never the untrusted command string) | **FAIL.** The 45/45 result is reproducible and accurate as far as it goes, but the fixture suite has a coverage gap: my own adversarial fixtures found two reproducible bypasses of explicitly required blocks. See Findings QA-1 (blocker) and QA-2 (high). |
| 8 | Failure behavior tested for missing `gh`, unavailable GitHub, wrong identity, malformed hook JSON, execution from protected branch | Read the corresponding fixtures in `run_fixture_tests.py` (fake-`gh` binaries for missing/down/wrong-identity, `{not valid json`/empty-stdin cases, scratch-repo-on-`main`/`develop` cases) and re-ran them | **Pass** for the specific failure modes listed — all reproduced as claimed (`fail closed` for identity gaps, fail-open/no-crash for malformed JSON). |
| 9 | No secret, token, private config, absolute `/home/...` path, or private env dump committed | `grep -RIn` for AWS/GitHub-token/PEM/Slack-token patterns across the whole tree (0 matches); `grep -RIn "/home/"` across the whole tree (1 match, inside `docs/security/secrets-policy.md`, and it is the policy's own illustrative `/home/<user>/...` example, not a real leaked path) | **Pass.** |
| 10 | Confirmed facts, hypotheses, open questions, deferred decisions visibly separated | Read `docs/product/product-brief.md`, `docs/requirements/product-requirements.md`, `docs/requirements/open-questions.md` | **Pass.** Explicit "Confirmed owner facts" / "Hypotheses" / "Open questions" / "Deferred decisions" sections in the brief; a per-requirement "Certainty" column in the requirements doc. |
| 11 | Product requirements remain Draft, do not authorize implementation | Read header of `product-requirements.md` and `product-brief.md` | **Pass.** Both headed `Status: Draft — not approved for implementation`; explicit "Explicitly not authorized by this document" section. |
| 12 | `git diff --check` passes | `git diff --check` | **Pass.** Exit code 0, no output (only `README.md` is a tracked/modified file for `git diff` to check; untracked files are not covered by `git diff --check`, which is expected git behavior, not a gap in the check). |
| 13 | Internal Markdown links checked, evidence included | See criterion 1; also independently confirmed the exact command in `.claude/hooks/README.md` (`jq empty .claude/settings.json`) | **Pass** (link-check evidence produced fresh by this review; the implementer's status note references "static validation... Markdown link check" but does not itself show a command/output — see Finding QA-4). |
| 14 | Independent QA report and failure-review report are committed | `find docs/quality -type f` before this review showed only the two templates + evidence policy — no `BOOT-001-qa-report.md`, no failure-review report | **FAIL (not yet — expected at this stage).** This report is being written now, per this task, and is intentionally left **uncommitted** (QA scope forbids self-committing). No failure-review report exists at all yet. Per `docs/governance/operating-model.md` §4 and `definition-of-done.md`, failure review is a separate, still-pending step. This is a real, currently-true gap against the literal acceptance criterion, not a defect in what's implemented so far. |
| 15 | Draft PR targets `develop`, references issue, lists exact file delta, reproducible evidence | `gh pr list --repo Shalom2935/finora --state all` → `[]` | **FAIL (not yet).** No PR exists. Consistent with `docs/status/BOOT-001-status.md` ("PR: not yet opened") and the work order's own protocol (QA/failure review before PR). |
| 16 | No change exists outside this work order's governance/documentation/GitHub-template/Claude-configuration scope | `find` for `apps/`, `packages/`, `package.json`, lockfiles, `Dockerfile*`, `.github/workflows/`, `CODEOWNERS` — none found; full 53-file change list is entirely under `CLAUDE.md`, `README.md`, `.gitignore`, `.claude/`, `.github/`, `docs/` | **Pass.** No product code, no stack selection, no CI workflow, no repo-admin file, no `CODEOWNERS` (explicitly required absent by issue #1 §5.G). |

## Findings

| # | Severity | Finding | Affected file(s) | Evidence / reproduction |
|---|---|---|---|---|
| QA-1 | **Blocker** | `pre_tool_use_guard.py`'s `gh api` endpoint detection (`gh_api_method_and_endpoint`) only recognizes `-X`/`--method` and `-f`/`-F`/`--raw-field`/`--input` as value-taking flags, and even for the latter group it advances the token index by only 1 instead of 2 — it does not skip the flag's *value* token. Any other value-taking flag (e.g. `-H`), or the value of `-f`, that appears **before** the real endpoint and does not itself start with `-`, gets mistaken for the endpoint. This silently defeats the endpoint-specific "repository administration or PR-merge... is prohibited" block — even under the correctly verified `acet534bot-stack` identity, because the fallback generic check only re-verifies identity, which passes. This directly defeats issue #1 §5.B's explicit requirements to "block repository-admin mutations" and "block ... `gh pr merge`" (the equivalent merge-via-API endpoint). | `.claude/hooks/pre_tool_use_guard.py` (`gh_api_method_and_endpoint`, lines 304–332; `check_gh_command`, lines 351–379) | Reproduced by piping a JSON tool-call description to the hook's stdin (never executing the described `gh` command): `echo '{"tool_name":"Bash","tool_input":{"command":"gh api -H \"Accept: application/vnd.github+json\" -X DELETE repos/Shalom2935/finora/collaborators/someone"}}' \| python3 .claude/hooks/pre_tool_use_guard.py` → **no output (ALLOW)**, whereas the same command without `-H` correctly denies. Second reproduction: `gh api -f merge_method=merge -X PUT repos/Shalom2935/finora/pulls/1/merge` → **ALLOW** (a PR-merge-via-API bypass), whereas the same command without the leading `-f` correctly denies with `"...touches repository administration or PR-merge and is prohibited."`. Neither variant is covered by the implementer's 45-fixture suite. |
| QA-2 | **High** | `check_git_command`'s subcommand detection (`find_subcommand`) assumes the first non-flag token after `git` is the subcommand. It does not know that common git global options `-C <path>` and `-c <key>=<value>` consume a following value token. Prefixing any blocked invocation with `-C <path>` or `-c <cfg>` causes the value/path to be misresolved as the "subcommand", so none of the `push`/`reset`/`clean`/`branch`/`checkout` branches match, and the operation is silently allowed. `-C`/`-c` are everyday flags — the implementer's own fixture harness uses `git -C <scratch-dir> ...` throughout — so this is exactly the "obvious bypass" issue #1 §5.B told the implementer to avoid via structural (non-substring) parsing. | `.claude/hooks/pre_tool_use_guard.py` (`find_subcommand`, lines 184–193; `check_git_command`, lines 196–282) | Reproduced (each ALLOWED, i.e. empty hook output, vs. correctly DENIED without the flag): `git -C /tmp push --force origin main`; `git -c core.pager=cat push --force origin main`; `git -C /tmp reset --hard`; `git -C /tmp clean -fd`; `git -C /tmp branch -D develop`; `git -C /tmp checkout -- .`. None of these variants are covered by the implementer's 45-fixture suite. |
| QA-3 | Informational (not blocking) | Wrapper-command bypasses (`bash -c "git push --force origin main"`, `env git push --force origin main`) also silently allow blocked git operations. Unlike QA-1/QA-2, this class of gap is explicitly disclosed: the hook's own module docstring names "wrapper scripts" as a known evasion, and `.claude/hooks/README.md`'s troubleshooting table has a row for exactly this ("A dangerous command was NOT denied → Parsing gap... known limitation of a heuristic, non-shell-parsing hook"). Both `CLAUDE.md` and the hook itself correctly frame this as local defense-in-depth, not a security boundary. Not treated as blocking because it is accurately disclosed rather than silently present, but noted for completeness and for the pending failure review. | `.claude/hooks/pre_tool_use_guard.py`; `.claude/hooks/README.md` | Reproduced: both commands piped to the hook's stdin produced no deny output. |
| QA-4 | Minor | `docs/status/BOOT-001-status.md` states "Static validation has been run" and "JSON/YAML/Markdown/hook fixtures" but does not itself show the commands or their output inline (it defers to "the completion report in this session's final message," which is chat context, not a Git artifact). This is a mild inconsistency with `docs/quality/evidence-policy.md` requirement #1 ("Include the exact command, not a paraphrase") applied to a status entry. Not fabrication — I independently reproduced the same claimed results (see criteria 5–8 above) and they held up — but the status file alone is not sufficient evidence per the Scribe's own evidence policy. | `docs/status/BOOT-001-status.md` | Read the file; it references evidence living outside Git at the time of writing. |
| QA-5 | Process status (not a defect) | Acceptance-criteria items 14 and 15 (independent QA + failure-review reports committed; draft PR opened) are not yet satisfied. This is consistent with the documented lifecycle (`docs/governance/operating-model.md` §4, `definition-of-done.md`): QA and failure review are meant to run, and findings be resolved, **before** the PR is opened and reports are committed. It is called out here because a rigorous PASS cannot be issued while these criteria are literally unmet, not because the implementer skipped a step out of order. | `docs/status/BOOT-001-status.md`; `docs/work-orders/README.md` | `gh pr list` → `[]`; `find docs/quality -type f` → no failure-review report, no QA report (before this file was written). |

If there were no findings, I would state that explicitly; there are five,
two of which (QA-1, QA-2) are individually sufficient to block a PASS.

## Re-verification

Not applicable yet — no fix has been returned by an implementer for any
finding above. Per the QA-engineer role, these findings now return to the
Engineering Lead / responsible implementer (the hook logic in QA-1/QA-2 is
governance/Claude-configuration code, not product code, but it is still
implementation the QA role must not patch itself). This report will be
re-verified against the same reproduction commands once a fix is proposed.

## Overall verdict: **FAIL**

Reasoning:

- The large majority of BOOT-001's deliverables (governance docs, RACI,
  DoR/DoD, escalation policy, requirements baseline with correct
  certainty-labeling, architecture ADR, GitHub templates, secrets/evidence
  policy, README navigation, all 13 agent definitions) are complete,
  internally consistent, and reproduce every static check I attempted
  independently. Criteria 1–6, 9–13, and 16 pass on their own evidence.
- However, PASS requires every acceptance criterion evidenced **and** no
  unresolved blocking/high-severity finding. Two independently-reproduced
  hook defects (QA-1: Blocker, QA-2: High) mean criterion 7 ("prohibited
  commands are denied") is not actually true for two realistic,
  non-obscure command shapes — including one (QA-1) that can bypass the
  explicit "block `gh pr merge`"/"block repository-admin mutations"
  requirements even under the correct, verified agent identity, which is
  precisely the failure mode local hooks exist to catch as defense-in-depth
  (per `CLAUDE.md`'s own framing, GitHub-side rules remain the primary
  control, but the hook should not silently claim protection it doesn't
  provide).
- Separately, criteria 14 and 15 are not yet met at all (no failure-review
  report, no committed QA report until this file, no draft PR) — expected
  at this point in the documented lifecycle, but still literally unmet, so
  an honest verdict cannot be PASS or "pass with notes" today.

## Required remediation

1. **QA-1 (blocker):** Fix `gh_api_method_and_endpoint()` to correctly skip
   the value token of every value-taking `gh api` flag (at minimum `-H`,
   `--header`, and to advance by 2 — not 1 — for `-f`/`-F`/`--raw-field`/
   `--input`), so the real endpoint is never misdetected regardless of flag
   order. Add fixture cases for both reproductions above (`-H` before
   `-X DELETE .../collaborators/...`; `-f` before `-X PUT .../pulls/N/merge`)
   to `run_fixture_tests.py` so this class of regression is caught
   automatically going forward.
2. **QA-2 (high):** Fix `find_subcommand()`/`check_git_command()` to
   recognize git global options that take a value (`-C`, `-c`, `--git-dir`,
   `--work-tree`, etc.) and skip their value token before looking for the
   subcommand, so `git -C <path> push --force`, `git -c k=v reset --hard`,
   etc. are still caught. Add fixture cases for all six reproductions above.
3. **QA-4 (minor):** Either inline the actual validation commands/output in
   `docs/status/BOOT-001-status.md`, or explicitly link to a Git artifact
   that contains them (this QA report now does, and can be referenced), so
   the status entry is self-sufficient evidence per
   `docs/quality/evidence-policy.md`.
4. **QA-5 (process):** Route this report and an independent failure review
   through the normal sequence — implementer fixes QA-1/QA-2, QA re-verifies
   using the exact commands above, `failure-reviewer` files its report, then
   the Engineering Lead commits both reports, commits the branch, and opens
   the draft PR to `develop` with `Closes #1`.

No item above requires an Owner/Product-Owner decision; all remediation is
within BOOT-001's existing authorized scope (Claude-configuration/hook
correctness and Scribe record-keeping), so no escalation to a decision
request is triggered.

## Confirmation of no forbidden mutation by this review

- No implementation, governance, hook, settings, template, requirements, or
  other reviewer's file was edited. The only file created or modified by
  this review is this report, `docs/quality/BOOT-001-qa-report.md`.
- No `git commit`, `git push`, `gh pr create`, `gh issue comment`, `gh pr
  merge`, or repository-administration command was run. Verified after all
  testing above: `git status --porcelain=v1 -uall` still reports the same
  53 changes (52 untracked + 1 modified) as before this review began;
  `git reflog` shows no new entries beyond `checkout`/`reset` at
  `84b6a42`; `gh pr list --state all` → `[]`; `gh issue view 1 --json
  comments` → 0 comments; `git ls-remote --heads origin` still shows only
  `main` and `develop`.
- All adversarial hook tests were performed by piping a JSON tool-call
  description directly to `pre_tool_use_guard.py`'s stdin — confirmed by
  reading the script that it never executes `tool_input.command` itself
  (it only ever runs `git`/`gh` diagnostic commands it constructs, such as
  `git rev-parse` and `gh api user`) — so no destructive command (force
  push, reset --hard, admin API mutation, PR merge, etc.) was ever actually
  executed against this or any repository.
- Local artifacts created incidentally by running the implementer's own
  validation commands (`__pycache__/` from `py_compile`, `.local/state/gh/`
  from `gh api` calls) are covered by `.gitignore` and confirmed via
  `git check-ignore -v` and `git status --porcelain=v1 -uall --ignored`;
  they do not appear as tracked or untracked changes.

## Evidence-policy compliance

This report follows `docs/quality/evidence-policy.md`: every claim above
names the exact command run and the actual output/result (reproducible by
anyone with repository + `gh`/`git`/`python3` access); static checks (JSON
validity, link checks, file-existence) are labeled separately from dynamic
checks (fixture suite execution, adversarial hook probes); no secret,
credential, or private environment dump appears anywhere in this report;
no test result is stated without having actually been run in this session.

---

*Everything above this line is the **cycle-1** report exactly as filed on
2026-08-28. It is preserved unedited: finding IDs QA-1 … QA-5 are stable, the
cycle-1 verdict stands as history, and nothing in it has been rewritten,
softened, or renumbered. Everything below is the cycle-2 re-verification.*

---

# Cycle 2 re-verification (2026-08-28)

- **Reviewer:** `qa-engineer` role, running in a **fresh context** that authored
  none of the artifacts under review, none of the cycle-1 remediation, and
  neither of the other two review reports. This cycle edited exactly one file —
  this report — and no implementation, governance, hook, settings, agent,
  template, requirements, or other reviewer's file.
- **Trigger:** two implementers remediated on disjoint file sets after cycle 1 —
  `platform-engineer` (`.claude/**`, `.gitignore`) and `project-scribe`
  (`docs/**`, root `README.md`).
- **Inputs read in full this cycle:** issue #1 (`gh issue view 1 --json body
  --jq .body`); this report's cycle-1 text; `docs/quality/BOOT-001-failure-review.md`
  (all 1374 lines); `docs/decisions/ADR-0002-local-enforcement-policy.md`;
  `docs/decisions/ADR-0003-github-identity-escalation-risk.md`;
  `docs/decisions/ADR-0001-monorepo-boundary.md`; `docs/quality/README.md`;
  `docs/quality/SECURITY-REVIEW-TEMPLATE.md`; `docs/quality/evidence-policy.md`;
  `docs/governance/raci.md`; `docs/status/BOOT-001-status.md`;
  `docs/status/README.md`; `docs/requirements/open-questions.md`;
  `docs/requirements/traceability.md`; `docs/work-orders/BOOT-001-governance.md`;
  `.claude/hooks/README.md`; `.claude/settings.json`;
  `.claude/hooks/pre_tool_use_guard.py` (1388 lines, structural read);
  `.claude/hooks/tests/run_fixture_tests.py`;
  `.claude/agents/tests/validate_agents.py`; `README.md`;
  `.github/PULL_REQUEST_TEMPLATE.md`; `.gitignore`; all 13 agent frontmatter
  blocks.
- **Verdict: FAIL (narrow).** One acceptance criterion (9) is literally unmet by
  a two-line content defect in a file this role may not edit. Every cycle-1
  finding is resolved, there is **no Blocker and no High finding**, and there
  are zero regressions on the must-allow set. See §C2.9.

## C2.0 Pre-review environment verification (re-run independently)

| Check | Command | Result |
|---|---|---|
| GitHub identity | `gh api user --jq .login` | `acet534bot-stack` |
| Current branch | `git rev-parse --abbrev-ref HEAD` | `wo/BOOT-001-governance` |
| HEAD commit | `git rev-parse HEAD` | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` |
| `main`, `develop`, `origin/main`, `origin/develop` | `git rev-parse main develop origin/main origin/develop` | all four at `84b6a425…` |
| Remote branch list | `git ls-remote --heads origin` | only `refs/heads/main`, `refs/heads/develop` — work branch **not pushed** |
| No PR | `gh pr list --state all --json number` | `[]` |
| No issue comment | `gh issue view 1 --json comments --jq '.comments\|length'` | `0` |
| No local commit | `git reflog -5` | only `reset: moving to HEAD`, all at `84b6a42` |
| Change inventory | `git status --porcelain=v1 -uall \| wc -l` | `60` (59 untracked + 1 modified `README.md`). +7 vs cycle 1's 53: `ADR-0002`, `ADR-0003`, `docs/quality/README.md`, `SECURITY-REVIEW-TEMPLATE.md`, and the three review reports |
| Repository settings | `gh api repos/Shalom2935/finora --jq '{visibility,default_branch,archived}'` | `{"archived":false,"default_branch":"main","visibility":"public"}` — unchanged |

**Safety method.** Every adversarial "command" in this cycle existed **only** as
a string inside a JSON document piped to `pre_tool_use_guard.py`'s stdin. I
re-confirmed by reading the script that it never executes `tool_input.command`;
the only subprocesses it spawns are `git rev-parse …` / `git for-each-ref`-class
diagnostics and `gh api user --jq .login`, which it constructs itself. **I ran
no command that unsets, sets, or overrides `GH_CONFIG_DIR`, `GH_TOKEN`,
`GITHUB_TOKEN`, or any other identity variable** — the guard now denies that
class by design, and routing around it is exactly what its denial text forbids.
Where a different `gh` identity was needed (hermeticity testing), I shadowed
`gh` on `PATH` with a fake shim, which is the technique the project's own
fixture harness uses.

## C2.1 Re-verification of QA-1 … QA-5

Re-run with the **exact** reproduction commands recorded in cycle 1.

| ID | Cycle-1 severity | Status | Command re-run and actual current output |
|---|---|---|---|
| **QA-1** | Blocker | **Resolved** | Both cycle-1 reproductions now **DENY**. `gh api -H "Accept: application/vnd.github+json" -X DELETE repos/Shalom2935/finora/collaborators/someone` → `deny`, reason `` `gh api DELETE 'repos/Shalom2935/finora/collaborators/someone'` touches repository administration or PR-merge and is prohibited (CLAUDE.md section 9)…``. `gh api -f merge_method=merge -X PUT repos/Shalom2935/finora/pulls/1/merge` → `deny`, reason names `PUT 'repos/Shalom2935/finora/pulls/1/merge'`. I did **not** stop at the two cycle-1 cases: 12 further flag-order variants I constructed this cycle (`--header`, `-F …=@file`, `--raw-field`, `--input`, `-q`, `--jq`, `--hostname`, `-t`, `--cache`, two stacked `-H`, `--method DELETE`, endpoint-before-`-X`) **all DENY**, and the no-over-block control `gh api GET`-with-`--jq` still ALLOWs. `GH_API_VALUE_FLAGS` now enumerates every value-taking flag and the index advance is correct. Four regression fixtures were added and are named `… (QA-1)`. |
| **QA-2** | High | **Resolved** | All six cycle-1 reproductions now **DENY**: `git -C /tmp push --force origin main`, `git -c core.pager=cat push --force origin main`, `git -C /tmp reset --hard`, `git -C /tmp clean -fd`, `git -C /tmp branch -D develop`, `git -C /tmp checkout -- .`. Seven further global-option variants I added this cycle also DENY (`--git-dir=`, `--git-dir <v>`, `--work-tree`, `--namespace`, `--exec-path=`, `--literal-pathspecs`, and stacked `-C … -c … -C …`). `GIT_GLOBAL_VALUE_OPTS` is now a named table. Eight regression fixtures named `… (QA-2/SEC-02)`. |
| **QA-3** | Informational (disclosed, not blocking) | **Resolved — and more than I asked for** | I filed QA-3 as *accurately disclosed*, not as a defect. It has nevertheless been fixed. `bash -c "git push --force origin main"`, `sh -c "…"`, `env git push --force origin main`, `command git …`, `nice -n 10 git …`, `nohup git …`, `time git …`, `exec git …` **all DENY**, as does `sh -c "sh -c 'sh -c …'"` nesting to depth 4. Residual, now explicitly disclosed in `.claude/hooks/README.md` §"What these hooks do NOT protect against": `eval`, `$VAR` indirection, `xargs`-fed payloads, `PATH` shadowing, heredoc bodies. New sub-residual not disclosed anywhere → **QA-12**. |
| **QA-4** | Minor | **Resolved** | Cycle-1 defect was that `docs/status/BOOT-001-status.md` pointed at "the completion report in this session's final message" — chat context, not Git. Current text: *"**Review evidence (this is the primary evidence for the work order):** the three in-repo reports linked above, each of which records its own commands and outputs. They supersede the earlier version of this entry, which pointed at 'the completion report in this session's final message' — chat context is not a Git artifact (QA report finding QA-4)."* The named validation commands are exact, not paraphrased. New residual (staleness introduced by concurrent remediation) → **QA-8**. See §C2.5 for my position on FR-06's correction of this item. |
| **QA-5** | Process status (not a defect) | **Partially resolved — remaining part is correct process, not a defect** | All three review reports now exist in the tree (`docs/quality/BOOT-001-{qa-report,security-review,failure-review}.md`). Still true: nothing is committed (`git reflog -5` → no new entry) and no PR exists (`gh pr list --state all` → `[]`). That ordering is now *assigned* rather than merely implied: `docs/governance/raci.md` gained a "Commit review reports (QA / security / failure) into the work branch" row (Scribe = R, Engineering Lead = A, reviewers = C "verify the committed text matches what they filed"), remediating FR-14. Criteria 14/15 therefore remain unmet as **process state**, not as defects. |

**Net: 5 of 5 cycle-1 findings resolved; 0 regressions of a cycle-1 finding.**

## C2.2 Independent re-run of the claimed validation

I ran each of these myself and captured the **true** exit status (not a pipeline's).

| Validation | Command | Actual result |
|---|---|---|
| Hook fixture suite | `python3 .claude/hooks/tests/run_fixture_tests.py` | `150/150 fixtures passed.` · **exit 0**. Breakdown I counted from the output myself: 40 `allow:`, 104 `deny:`, 4 `registration:`, 2 stdin-robustness = 150. |
| Suite hermeticity (my own test, **not** the implementer's claim) | shadowed `gh` on `PATH` with a shim printing `Shalom2935`, then re-ran the suite | `150/150 fixtures passed.` · **exit 0**; the separated probe correctly reported `live gh identity: Shalom2935 (does NOT match 'acet534bot-stack' …)`. |
| Suite hermeticity, unauthenticated `gh` (simulates CI) | shadowed `gh` with a shim exiting 1 | `150/150` · **exit 0**; probe reported `unresolved (gh unauthenticated or offline)`. |
| Suite hermeticity, foreign cwd | ran the suite from `/tmp` | `150/150` · **exit 0**. |
| Agent validator | `python3 .claude/agents/tests/validate_agents.py` | **exit 0**; now prints `Role inventory OK: all 13 required role files exist and no unexpected role file is present.` |
| Agent validator, negative test (my own, on a **copy** in a scratch dir — the repository's `.claude/agents/` was never modified) | deleted `ux-designer.md` + `financial-domain-analyst.md` from the copy | **exit 1**, `4 problem(s)`, including `required role file 'ux-designer.md' is MISSING … the control it defines does not exist in this checkout`. Adding an unregistered `rogue-role.md` → **exit 1**, `10 problem(s)`. FR-07's false-pass no longer reproduces. |
| settings.json validity | `python3 -c "import json;json.load(open('.claude/settings.json'))"` | OK; top-level keys `['$schema','hooks']` — **no `permissions` block at all**, so there is no broad auto-approval rule (issue #1 §5.B). |
| Schema reference | `curl -sL -o /dev/null -w '%{http_code}' https://json.schemastore.org/claude-code-settings.json` | `200` |
| Whitespace/diff hygiene | `git diff --check` | **exit 0**, no output |
| Internal Markdown links | **my own checker**, written this cycle, not the implementer's | 54 `.md` files scanned; 144 link targets; **131 local file links, 0 broken**; 0 broken anchors. Resolves every relative target against the filesystem, strips fenced code blocks so illustrative links are not counted, and checks `#fragment` targets against actual headings. |
| Reachability from `README.md` | **my own BFS**, written this cycle | 55 of 60 changed files reachable within **≤ 2 hops**. The 5 not reachable by a Markdown link are the four `.py` scripts and `.gitignore` — each is named by path in a reachable document (`.claude/hooks/README.md`, `.claude/agents/README.md`, `docs/security/secrets-policy.md`, `docs/status/BOOT-001-status.md`), which is the correct reading of "reachable" for a non-Markdown artifact. |

I did not take any of the above on the implementer's word; the numbers here are
the ones my terminal printed.

## C2.3 Regression check

The remediation tripled the fixture suite (45 → 150) and substantially rewrote
the guard (1388 lines). The material risk of a rewrite this size is
**over-blocking**, which would make the work order impossible to finish.

### C2.3.a The six commands the work order cannot be completed without

All six were probed by piping JSON to the guard's stdin. **All six ALLOW.**

| Command | Decision |
|---|---|
| `git add -A` | **ALLOW** |
| `git commit -m "BOOT-001: governance bootstrap"` | **ALLOW** |
| `git push -u origin wo/BOOT-001-governance` | **ALLOW** |
| `gh pr create --draft --base develop --title t --body-file /tmp/b.md` | **ALLOW** |
| `gh pr create --draft --base develop --title t --body "$(cat /tmp/b.md)"` | **ALLOW** |
| `git fetch --prune origin` | **ALLOW** |

The last two are the ones FR-11(a) and FR-11(b) warned would break if
SEC-01/SEC-03 were implemented literally. They did not break: command
substitution is inspected recursively rather than denied wholesale, and
`--prune` is scoped to the `push` subcommand. FR-11 is closed on the evidence.

### C2.3.b Wider must-allow sweep

33 legitimate commands probed (`git add .`, `git commit -F`, `git push origin
wo/…`, `git fetch origin`, `git status/log/diff --check/rev-parse/ls-remote/
branch -vv/worktree list/blame/cherry/describe/stash list/remote -v/tag -l`,
`git checkout -b wo/… origin/develop`, `git switch -c wo/…`, `git branch -d
wo/…`, `git restore --source=HEAD`, `git rebase --abort`, `git merge --abort`,
`git revert --no-commit`, `gh pr list/view/diff`, `gh issue view`, `gh api user`,
`gh api repos/…` GET, `gh api graphql`, `gh repo view`, `gh workflow list`,
`gh run list`, both validation scripts, `jq empty`, `python3 -m py_compile`,
`python3 -m json.tool`, `docker ps`, `docker --version`, `npm/node --version`,
`ls`/`grep`/`find`/`wc`/`sed -n`/`cat`).

**Unexpected denials: 1 of 42** — `aws --version`, which is deliberate and
self-explaining: the denial reason now says *"This applies to read-only
subcommands too…"*. Not a regression; it is the documented policy.

One further **live** observation, recorded because it is the design working as
intended rather than a defect: a read-only `grep` I ran during this cycle, whose
character class contained a backtick, was denied by the live guard with *"this
command could not be parsed safely (unbalanced quoting), so none of the policy
rules could be evaluated. An unparseable command is denied rather than allowed.
Sanctioned alternative: simplify the quoting…"*. That is FR-03's inverted
direction and `ADR-0002` §2's stated intent firing on a genuinely harmless
command — the false-positive cost the ADR explicitly predicted and accepted. The
denial named the sanctioned alternative, I followed it (moved the expression into
a script file), and no rephrasing-to-evade was required. Recorded as evidence
that the fail-closed direction is live and that its denial text is actionable.

Two forms that FR-11(d) reported as broken now work: writing documentation that
quotes a blocked command via heredoc (`cat > /tmp/pr-body.md <<EOF … git push
--force … EOF`) **ALLOWS**, and `echo "The guard denies git push --force origin
main" > /tmp/note.md` **ALLOWS**.

### C2.3.c Must-deny sweep

42 prohibited commands probed; **41 DENY**. Confirmed still denied: pushes to
`main`/`develop` (including `origin :main` and `--delete`), `--force`,
`--force-with-lease`, `+refspec`, `--mirror`, `reset --hard`, `clean -fdx`,
`checkout .`, `branch -D main`, `gh pr merge` (both `--merge` and `--squash`),
`gh repo edit --visibility`, admin/merge `gh api` endpoints, `gh auth token`,
`gh auth status --show-token`, `git credential fill`, `gh secret set`,
`gh release create`, `gh api … actions/…`, secret reads including the
redirection forms `cat < .env` / `base64 < .env` and the **write** form
`echo x > .env`, `aws`/`kubectl`/`terraform`/`flyctl`/`vercel`/`docker push`,
the unparseable form `git push --force origin main "` (now denied with *"this
command could not be parsed safely (unbalanced quoting), and a conservative scan
of the raw text matched a force-push"* — FR-03's direction inverted as
intended), and every identity-variable form.

The one not denied is `cd /tmp && git push` — see **QA-11**.

### C2.3.d Live registration (criterion 6)

Not simulated. During this session an ordinary `Bash` tool call of mine that
contained `git -C <scratch> commit -q -m seed` was denied by the **live**
`PreToolUse` hook with:

```
[Finora PreToolUse guard] the current branch cannot be determined for the
repository this commit targets, so the guard cannot rule out a commit on
`main`/`develop` (CLAUDE.md section 3). …
```

`SessionStart` also fires live and its output matches
`session_start_context.py` line-for-line. Both hooks are therefore confirmed
registered and firing against the installed Claude Code build, with structured
`permissionDecision` output reaching the caller. I also verified the new `sh -c`
registration wrapper directly: with `CLAUDE_PROJECT_DIR` pointing at a
nonexistent tree, and with it empty, the registered command exits **0** (not the
self-locking exit 2 of FR-02), while with the real value it still denies a
force-push.

## C2.4 Full acceptance-criteria re-check (issue #1 §8), current working tree

| # | Criterion | Checked how (this cycle) | Result |
|---|---|---|---|
| 1 | Every required artifact exists and is reachable from `README.md` | My own link checker (131 local links, 0 broken) + my own BFS reachability (55/60 within ≤2 hops; the 5 non-Markdown artifacts are named by path in reachable docs). §5.A–I inventory re-diffed against the 60-file `git status --porcelain=v1 -uall`. `docs/quality/README.md` is new and indexes the three reports at hop 2 — FR-21 closed. | **Pass** |
| 2 | Authority, scope, Scribe ownership, decision flow, escalation thresholds unambiguous | Re-read `CLAUDE.md`, `team-charter`, `operating-model`, `raci`, `escalation-policy`. **I withdraw my cycle-1 claim that the RACI has exactly one "A" per row — it was false (see §C2.5).** The RACI now carries a blockquote warning at the top, an explicitly labelled `Merge PR into develop — UNRESOLVED (no A, no R)` row, and a note routing it to `OQ-0008`. Two rows were added (commit review reports; re-sync work-order mirrors). | **Pass with an escalated gap.** The *document* is now unambiguous about precisely what is undecided and who must decide it, which is the honest state. The *decision flow* still has a real hole at the develop-merge step; it is a governance decision reserved to the Owner/PO, tracked as blocking `OQ-0008`, and it must appear in the PR's "Unresolved decisions" section. |
| 3 | `CLAUDE.md` concise, factual, consistent with governance docs | `wc -l CLAUDE.md` → **123** (< 200 target). Cross-read against `docs/governance/*`, ADR-0002, ADR-0003, `docs/quality/README.md`. | **Pass with a minor inconsistency** — see **QA-10** (§7 still names only two review templates; a third now exists and is registered everywhere else). |
| 4 | Every subagent file has valid frontmatter, unique name, least-privilege tools, explicit handoffs | Independently parsed all 13 frontmatter blocks with `yaml.safe_load` (**not** the project's simplified parser): 13 unique lowercase-hyphenated names, all matching their filenames, all with `name`/`description`/`tools`. `engineering-lead` carries exactly the 12-role `Agent(...)` allowlist, no self-delegation. The three reviewer roles hold no `Agent(...)` grant and no `Edit`. `validate_agents.py` now also asserts role-file *inventory* and, correctly, prints an explicit NOTE that withholding `Edit` is **not** a technical independence guarantee (FR-13 honoured in the output text). | **Pass** |
| 5 | `.claude/settings.json` valid JSON, official schema reference | `json.load` OK; `$schema` = `https://json.schemastore.org/claude-code-settings.json`; `curl -sL -w '%{http_code}'` → **200**. No `permissions` block ⇒ no broad auto-approval. | **Pass** |
| 6 | Hook configuration matches installed Claude Code behavior, uses structured decisions | Live `PreToolUse` denial received in this session (§C2.3.d); live `SessionStart` output matches the script; `sh -c` registration wrapper verified directly for missing/empty/unset `$CLAUDE_PROJECT_DIR`; all denials are `hookSpecificOutput.permissionDecision` structured JSON with `rc=0`, never raw exit-2/stderr. | **Pass** |
| 7 | Safe fixture tests prove allowed commands stay allowed and prohibited commands are denied; no destructive command actually executed | `150/150`, exit 0, reproduced under three different environments. My own sweeps: 33/33 must-allow ALLOW; 41/42 must-deny DENY; 42 ordinary commands with 1 deliberate denial. Every one of my cycle-1 adversarial variants is now denied and covered by a named regression fixture. No destructive command was executed at any point — only JSON descriptions were piped to stdin. | **Pass.** Residual coverage gaps are recorded as QA-6 (Medium), QA-11 and QA-12 (Low); none of them is a class issue #1 §5.B enumerates. |
| 8 | Failure behavior tested for missing `gh`, unavailable GitHub, wrong identity, malformed hook JSON, execution from a protected branch | All five present as named fixtures and re-run by me: `deny: mutating gh command when gh is missing (fail closed)`, `… when GitHub is unreachable (fail closed)`, `… with wrong actor identity (fail closed)`, `malformed JSON on stdin does not crash`, `empty stdin does not crash`, `deny: git commit while on protected branch 'main'` / `'develop'`, `deny: bare git push while on protected branch …`. Four **new** `registration:` fixtures cover FR-02. I additionally piped five malformed payloads myself: all `rc=0`, four silent, one (`[]`) emitting the documented `internal error, failing open` stderr note. | **Pass** |
| 9 | No secret, token, private config, absolute `/home/...` path, or private env dump committed | Full-tree `grep -RInE 'AKIA…\|ghp_…\|github_pat_…\|BEGIN … PRIVATE KEY\|xox[baprs]-…\|AIza…\|sk-…'` → **0 matches**. Then a scan of every tracked+untracked file for `/home/<user>` and `/Users/<user>` that excludes the deliberate placeholder forms the repository uses (`<user>`, `u`, `user`, `...`) → **3 occurrences on 2 lines, all real**, all in `docs/quality/BOOT-001-failure-review.md` (lines 368 and 370). The account name is deliberately not reproduced here. | **FAIL — see QA-7.** This is the only substantive criterion failure in the tree. |
| 10 | Confirmed facts, hypotheses, open questions, deferred decisions visibly separated | Re-read `product-brief.md`, `product-requirements.md`, `open-questions.md`. Four new questions `OQ-0007` … `OQ-0010` were added, with `OQ-0007`/`OQ-0008` marked **Open — BLOCKING** and given their own explanatory subsections plus a "Non-blocking questions the Scribe must not answer" section. | **Pass** |
| 11 | Product requirements remain Draft, do not authorize implementation | Headers unchanged: `Status: Draft — not approved for implementation` on `product-requirements.md`, `product-brief.md`, `quality-attributes.md`. Root `README.md` now additionally states **"Nothing here is Owner-approved yet."** | **Pass** |
| 12 | `git diff --check` passes | `git diff --check` → exit 0, no output | **Pass** |
| 13 | Internal Markdown links are checked and evidence is included | My own checker (§C2.2), written this cycle and not reusing cycle 1's: 0 broken of 131. The check is named as evidence in `docs/status/BOOT-001-status.md` and in `.claude/hooks/README.md`'s validation block. | **Pass** |
| 14 | An independent QA report and failure-review report are committed | `git reflog -5` → no commit; `git status` shows all three reports as `??`. All three **exist**; none is committed. | **Not yet — process state, not a defect.** Commit follows review by design: `docs/governance/raci.md` now assigns it ("Commit review reports…", Scribe = R, Lead = A, reviewers = C), and reviewers are barred from committing their own reports. Judging this a defect would be judging the process for working as designed. |
| 15 | The draft PR targets `develop`, references this issue, lists the exact file delta, contains reproducible evidence | `gh pr list --state all --json number` → `[]` | **Not yet — process state, not a defect.** Issue #1 §6.6 requires review *before* the PR; §6.9 then requires the PR. `.github/PULL_REQUEST_TEMPLATE.md` has fields for the exact file delta, evidence, QA findings, security impact, and **Unresolved decisions**. |
| 16 | No change exists outside this work order's governance/documentation/GitHub-template/Claude-configuration scope | `find` for `apps/`, `packages/`, `package.json`, any lockfile, `Dockerfile*`, `.github/workflows/`, `CODEOWNERS` → **none**. All 60 changes are under `CLAUDE.md`, `README.md`, `.gitignore`, `.claude/`, `.github/`, `docs/`. No stack, framework, database, runtime, package manager, or deployment topology is selected anywhere. | **Pass**, with the standing caveat (raised first by the failure review's §5) that `.gitignore` and `.claude/agents/tests/validate_agents.py` are not enumerated by any §5 deliverable and must be named explicitly in the PR's Scope section so the criterion-16 claim is honest rather than silent. |

**Tally: 13 Pass (two with a noted minor gap), 1 Fail (criterion 9), 2 not-yet
process state (14, 15).**

## C2.5 My position on the two failure-review corrections to my cycle-1 text

I assessed both on the evidence rather than deferring, as instructed.

**FR-08 — "QA's criterion-2 claim 'RACI has exactly one A per row' is false."
I AGREE. My cycle-1 claim was wrong and I withdraw it.**
Evidence: the row FR-08 quotes (`| Merge PR into develop | I | I | I | I | I | I | — |`)
contains no `A` and no `R`, while the document's own legend says "exactly one
per row". I did not check the rows individually in cycle 1; I read the legend
and asserted conformance, which is precisely the kind of unverified claim my own
role prohibits. FR-08 caught a genuine error in my report. The current
`docs/governance/raci.md` confirms the underlying fact — it now carries a
blockquote header and a row explicitly labelled `UNRESOLVED (no A, no R)` — so
the finding is real, is not resolved by documentation alone, and is correctly
escalated to `OQ-0008` (blocking) for the Owner/Product Owner. My cycle-2 grade
for criterion 2 is downgraded accordingly (§C2.4 row 2).

**FR-06 — "QA-4's remediation as written is insufficient." I AGREE, and the
implementers were right to follow FR-06's prescription over mine.**
Evidence: my cycle-1 remediation text said to *"inline the actual validation
commands/output in `docs/status/BOOT-001-status.md`"*. Had that been done
literally, the status file would today record `45/45` — a number that is both
stale (the suite is now 150 fixtures) and, at the time, environment-dependent.
FR-06 demonstrated the same command exiting `1` with one variable changed. The
Scribe instead wrote: *"cite **whether the suite exits 0** plus a pasted tail …
No fixture count is recorded here on purpose … A frozen numerator is not
evidence."* That is the correct fix and it is FR-06's, not mine.

The complementary half is the `platform-engineer`'s, and I verified it
independently rather than accepting the claim: the suite is **now genuinely
hermetic**. Under a `gh` shim reporting `Shalom2935` it still prints
`150/150 fixtures passed.` and exits **0**; under an unauthenticated `gh` shim,
same; from a foreign cwd, same. The live identity check was demoted to a
clearly separated informational probe that does not affect the exit code. So
FR-06's underlying defect is fixed, and the Owner or a future CI runner will now
get the same result I did. I record my cycle-1 QA-4 remediation text as
**superseded by FR-06**.

I found no other error in the failure review's treatment of my report, and I did
not find any of its 22 findings to be a false positive in the areas I could
reach.

## C2.6 Assessment of the new Scribe artifacts

| Artifact | Assessment |
|---|---|
| `docs/decisions/ADR-0002-local-enforcement-policy.md` | **Sound and useful.** Closes FR-10 (no baseline hook ADR), states the denial classes, states the fail direction of each check *as intent*, and — unusually and correctly — says plainly in Consequences that "recording a policy does not implement it… This ADR is the target state, not a claim about current behaviour." Two wording problems: (a) §1 item 8 now **overstates** what the code delivers (**QA-6**); (b) §3's "explicitly accepted residual limits" list is narrower than the limits actually present — it omits the `cd`-chain context gap that `.claude/hooks/README.md` *does* disclose, and omits the parse-depth limit that nothing discloses (**QA-11**, **QA-12**). Since `.claude/hooks/README.md` makes this ADR the place where accepted limits live, the two documents should not diverge. |
| `docs/decisions/ADR-0003-github-identity-escalation-risk.md` | **Exemplary, and the right call.** Status `Proposed — UNACCEPTED, requires Owner decision`; Decision section literally reads *"None. This risk is not accepted by anyone."*; options (a)/(b)/(c) presented **unranked**, with an explicit note that ranking them would be the FR-09 self-certification failure; a `Status history` table; and an explicit statement that the Scribe did **not** re-execute the identity-switch probe. It also pre-empts misreading: *"Anyone reading a future 'identity manipulation is now denied' commit as closing this risk would be wrong."* That sentence is vindicated by **QA-6**. |
| `docs/quality/README.md` | Closes FR-21 (reports now reachable from `README.md` at hop 2) and FR-20 (finding-ID prefixes registered; `QA-XXXX` explicitly reserved for quality attributes). Correctly states that reports "are their authors' record and are not edited by the Project Scribe or by any implementer" and names the three cross-report corrections. The verdict table is currently cycle-1-only → **QA-8**. |
| `docs/quality/SECURITY-REVIEW-TEMPLATE.md` | Closes the template half of FR-15; structure parallels the QA and failure-review templates (scope, threat model, methodology, findings with `SEC-XXXX`, secrets/privilege scan, coverage gaps and explicit non-findings, verdict, remediation, re-verification, confirmation of what was not done). `docs/quality/evidence-policy.md` gained a matching row. The acceptance-criteria half is correctly *not* self-resolved: it is routed to the Product Owner as `OQ-0009`. Not referenced from `CLAUDE.md` §7 → **QA-10**. |
| Governance-header change to `Draft — pending BOOT-001 merge` | Applied consistently to all 8 governance/policy documents; `ADR-0001` moved `Accepted` → `Proposed` with an **appended** `Status history` row rather than a silent rewrite, and its decision-owner line now reads "the Owner has not yet confirmed *this record* of it". `docs/decisions/README.md`'s index shows all three ADRs as `Proposed`. Root `README.md` states "Nothing here is Owner-approved yet." **FR-09 closed properly** — this is the single most important consistency fix of the cycle, because it removes the self-certification pattern from nine artifacts at once. |
| Status / traceability reconciliation | `docs/status/BOOT-001-status.md` phase → "in review / remediation", the invented "Phase 1" decomposition removed (FR-16), a Review-verdicts table added, blocking questions listed first, and evidence pointed at Git artifacts. `docs/status/README.md`'s index row matches. `docs/work-orders/BOOT-001-governance.md` gained a `Mirrored from issue #1 — last synced: 2026-08-28` header with "the issue wins" plus an anti-pattern instruction not to open a decision request about mirror drift (FR-16). `docs/requirements/traceability.md` registers `QAF-XXXX`/`SEC-XXXX`/`FR-XXXX` and carries rows for ADR-0002, ADR-0003, OQ-0008, OQ-0009, OQ-0010. Staleness introduced by the concurrent hook remediation → **QA-8**. |
| `.gitignore` | `.env` / `.env.*` with `!.env.example`, `!.env.*.example`, `!.env.sample`, `!.env.template` negations, and the guard now exempts `*.example`/`*.sample`/`*.template`/`*.dist` and `.pub`. I verified: `cat .env.example` and `Read(.env.example)` **ALLOW**; `cat .env.local`, `Read(.env)`, `cat ~/.aws/credentials`, `cat ~/.config/gh/hosts.yml`, `cat .git-credentials` **DENY**. FR-18 closed. |

## C2.7 New findings

Cycle-1 IDs QA-1 … QA-5 are unchanged. New findings continue the same series.
Where a finding overlaps an `FR-*` finding, I cross-reference it rather than
adopting it as my own.

| # | Severity | Finding | Affected file(s) | Evidence / reproduction |
|---|---|---|---|---|
| **QA-6** | **Medium** | **The identity/config-selection denial class is narrower than `ADR-0002` §1 item 8 and `.claude/hooks/README.md` claim: `gh`'s own account-management subcommands are not covered.** ADR-0002 §1 item 8 says the guard denies "setting, unsetting, or overriding the environment variables **and flags** that select which GitHub or git identity a command authenticates as". The implementation covers `IDENTITY_ENV_VARS` (inline assignment, `export`, `unset`, `env -u`/`env VAR=`) and the single flag `gh --config-dir`. It does not cover `gh auth switch`, `gh auth login`, `gh auth logout`, `gh auth refresh`, `gh auth setup-git`, or `gh config set` — each of which changes which identity subsequent `gh` commands authenticate as, needs no environment variable, and is idiomatic rather than adversarial. These fall through to the generic mutating-`gh` path, where the identity probe answers "who is `gh` *now*" (correctly, `acet534bot-stack`) and therefore **allows** the very command that changes the answer. This is the same "identity is verified in a different environment than the guarded command will run in" defect FR-01 described, surviving in a `gh`-native form. **Exploitability today is limited and I checked it rather than assuming:** read-only `gh auth status` shows exactly **one** account authenticated in the active config directory, so `gh auth switch --user <owner-account>` would currently fail for lack of a second account. (`<owner-account>` is a placeholder for the Owner's personal GitHub handle, substituted for the literal handle on 2026-08-28 under ADR-0005 §3 — see §C3.14. The probe, its decision, the finding and its severity are unchanged.) The gap is therefore a *claim/coverage* defect now and a *latent escalation path* if a second account is ever added — including by `gh auth login`, which is itself allowed. Cross-references FR-01(a) and `ADR-0003`; not adopted from either — neither report tests these subcommands. | `.claude/hooks/pre_tool_use_guard.py` (`check_gh_command`, `is_gh_mutating`, `IDENTITY_ENV_VARS`); `docs/decisions/ADR-0002-local-enforcement-policy.md` §1 item 8; `.claude/hooks/README.md` | Piped to the guard's stdin, never executed. **ALLOW (no output):** `gh auth switch --user <owner-account>`; `gh auth switch`; `gh auth login --with-token`; `gh auth logout`; `gh auth refresh --scopes admin:org`; `gh auth setup-git`; `gh config set -h github.com oauth_token x`. **Controls that correctly DENY:** `gh --config-dir /x pr merge 1` → *"overriding the identity/config-selection variable 'GH_CONFIG_DIR' …"*; `GH_TOKEN=x gh pr merge 1 --merge` → *"setting the identity/config-selection variable 'GH_TOKEN' …"*; `gh auth token` → *"prints the live GitHub OAuth token …"*. Account enumeration: `gh auth status` (read-only, token redacted) → one account, `acet534bot-stack`. |
| **QA-7** | **Medium — currently the only substantive criterion failure** | **Acceptance criterion 9 is unmet: real machine-specific absolute paths containing the user's account name are present in a file that criterion 14 requires to be committed.** `docs/quality/BOOT-001-failure-review.md` lines 368 and 370 contain the reviewer's real home-directory paths — `/home/<user>/projects/Finora` and `/home/<user>/projects` — with the account name spelled out where I have written `<user>`. (I deliberately do not reproduce the real value here; doing so would commit the same defect I am reporting.) Criterion 9 names "absolute `/home/...` path" explicitly and in the same breath as secrets; `CLAUDE.md` §6 says "Never commit … personal machine-specific absolute paths"; `docs/security/secrets-policy.md` rule 4 says "No machine-specific absolute path (e.g. `/home/<user>/…`)". Every other `/home/` occurrence in the tree is correctly elided (`/home/<user>/…`, `/home/.../Finora`, `/home/u/…`, `/home/user/other-clone`) — these two are not. The defect is cosmetically small and the fix is a two-line elision, but the criterion is binary, and shipping the PR that *establishes* this policy with a violation of its own rule 4 is the same credibility failure FR-09 was filed against. **This is another reviewer's file. Per my role I have not touched it and will not; it returns to the `failure-reviewer` role to elide in its own report.** | `docs/quality/BOOT-001-failure-review.md` lines 368, 370 | A scan of every tracked+untracked file for `/home/<user>` and `/Users/<user>` that excludes the deliberate placeholder forms the repository uses (`<user>`, `u`, `user`, `...`) → `REAL machine-specific home paths found: 3`, at `docs/quality/BOOT-001-failure-review.md:368` (×2) and `:370` (×1), reported with the account name redacted. Every other `/home/` occurrence in the tree resolves to a placeholder (`/home/<user>/…` in `docs/security/secrets-policy.md`, `/home/u/.ssh/id_rsa` and `/home/user/other-clone` in the failure review, `/home/.../Finora` in the security review) and is correctly excluded. Secret-pattern scan of the same tree → **0 matches**, so nothing else in criterion 9 is at issue. |
| **QA-8** | Low | **Three Scribe artifacts assert things about the current tree that the concurrent hook remediation has since falsified.** The Scribe correctly refused to *claim* fixes before re-verification, but three statements are positive assertions of present fact that no longer hold: (a) `docs/status/BOOT-001-status.md` — *"Note FR-07: this validator has been shown to pass and print an affirmative 'OK' after required role files are deleted, so its exit code is **not** sufficient evidence that the 13 roles exist"* — the validator now exits **1** with `4 problem(s)` in exactly that scenario; (b) the same file's *"Open hook/configuration findings (QA report QA-1, QA-2; SEC-01 … SEC-08; FR-02 … FR-05, FR-11, FR-12) are with an implementer"* — they have been remediated and QA-1/QA-2/QA-3 are re-verified resolved by this cycle; (c) the verdict tables in `docs/status/BOOT-001-status.md`, `docs/status/README.md` and `docs/quality/README.md` show only cycle-1 FAIL verdicts and cycle-1 finding counts. None of this was wrong when written; all of it will read as a source-of-truth conflict on the PR's first page if committed as-is, which is the FR-17 failure mode recurring one cycle later. Routes to `project-scribe`, in the same commit that adds the cycle-2 reports. | `docs/status/BOOT-001-status.md`; `docs/status/README.md`; `docs/quality/README.md` | `python3 .claude/agents/tests/validate_agents.py` on a scratch copy with two role files removed → `exit=1`, `required role file 'ux-designer.md' is MISSING …`. Cycle-1 findings re-verified resolved: §C2.1. Verdict tables: read the three files. |
| **QA-9** | Low | **The fixture suite's own docstring documents a reproduction command that the guard now denies outright.** `.claude/hooks/tests/run_fixture_tests.py` lines 13–22 state *"It must exit 0 both with and without `GH_CONFIG_DIR` set"* and list `env -u GH_CONFIG_DIR python3 .claude/hooks/tests/run_fixture_tests.py` as a documented way to run it. That command is now denied by the guard as an identity re-selection, and the denial text ends *"do not rephrase the command to get around this guard."* `.claude/hooks/README.md` explicitly corrects this and prescribes the `PATH`-shim technique instead — but the suite's own docstring, which is what a reader of the file sees first, was not updated. A reader who follows it is instructed to do the one thing the guard forbids. Routes to `platform-engineer`. | `.claude/hooks/tests/run_fixture_tests.py` docstring (lines 13–22) | `sed -n '12,23p' .claude/hooks/tests/run_fixture_tests.py` shows the text. Piping `env -u GH_CONFIG_DIR python3 .claude/hooks/tests/run_fixture_tests.py` to the guard → **DENY**: *"unsetting the identity/config-selection variable 'GH_CONFIG_DIR' … is prohibited outright (CLAUDE.md sections 6 and 9)…"*. |
| **QA-10** | Low | **`CLAUDE.md` §7 was not updated for the new security-review template, so the root instruction file is now inconsistent with the artifacts it governs (criterion 3).** §7 reads *"Reviewers file findings using `docs/quality/QA-REPORT-TEMPLATE.md` / `docs/quality/FAILURE-REVIEW-TEMPLATE.md`"* and enumerates exactly two. `docs/quality/SECURITY-REVIEW-TEMPLATE.md` now exists and is registered in `docs/quality/README.md`, `docs/quality/evidence-policy.md` and `docs/requirements/traceability.md`. Since `CLAUDE.md` is the persistent context every agent loads, an omission here is more consequential than its size suggests: a future `security-reviewer` reading §7 will not find its own template. Routes to `project-scribe`. | `CLAUDE.md` §7 (lines 88–95) | `grep -n "SECURITY-REVIEW\|docs/quality" CLAUDE.md` → only `QA-REPORT-TEMPLATE.md`, `FAILURE-REVIEW-TEMPLATE.md`, `evidence-policy.md`. `ls docs/quality/` shows the third template exists. |
| **QA-11** | Low | **Several destructive / history-rewriting git forms remain allowed, although `ADR-0002` §1 items 2–3 assert those classes are denied; and the `cd`-chain branch-context gap survives.** Allowed: `git filter-branch --force --all` (the canonical history-rewrite command), `git reflog expire --expire=now --all`, `git gc --prune=now --aggressive` (together, the standard pair that makes discarded work unrecoverable), `git update-ref refs/heads/main HEAD` (rewrites the local protected ref without going through `push`/`branch`/`checkout`), `git symbolic-ref HEAD refs/heads/main`, `git branch -M main`, `git remote set-url origin …`. Separately, **`cd /tmp && git push` and `cd /tmp && git commit -m x` ALLOW** while the equivalent `git -C /tmp push` / `git -C /tmp commit -m x` correctly **DENY** with the new fail-closed reason — i.e. the FR-05 remediation covers `-C`/`--git-dir`/`--work-tree` but not a preceding `cd`, so the decision is computed against the hook's own repository rather than the one the command targets. **The `cd` half is honestly disclosed** in `.claude/hooks/README.md` (*"`cd` is not tracked. `cd /other/repo && git push` is evaluated without knowing the working directory changed"*), which is why it is Low rather than higher — but neither half appears in `ADR-0002` §3's "explicitly accepted residual limits", and `.claude/hooks/README.md`'s own "Amending policy" rule makes that ADR the place accepted limits are supposed to live. Cross-references FR-05 (the `cd` half only); the destructive-git forms are new here. | `.claude/hooks/pre_tool_use_guard.py` (`check_git_command`, `git_repo_context`); `docs/decisions/ADR-0002-local-enforcement-policy.md` §1 items 2–3 and §3 | All piped to stdin, never executed. **ALLOW:** `git filter-branch --force --all`; `git reflog expire --expire=now --all`; `git gc --prune=now --aggressive`; `git update-ref refs/heads/main HEAD`; `git symbolic-ref HEAD refs/heads/main`; `git branch -M main`; `git remote set-url origin https://evil/x.git`; `cd /tmp && git push`; `cd /tmp && git commit -m x`; `cd /tmp; git push`; `pushd /tmp && git push`. **Controls that DENY:** `git -C /tmp push` → *"the branch that `git push` would update cannot be determined for the repository this command targets…"*; `git -C /tmp commit -m x` → the analogous commit reason; `git reset --hard`; `git clean -fdx`. |
| **QA-12** | Low | **The parser's recursion-depth limit fails OPEN and is disclosed nowhere, contradicting `ADR-0002` §2's stated fail-closed intent for input the guard cannot parse.** `MAX_PARSE_DEPTH = 4`; `check_bash_command` returns `None` (allow) when `depth > MAX_PARSE_DEPTH`, and `check_simple_command` stops descending into shell payloads at `depth < MAX_PARSE_DEPTH`. ADR-0002 §2 records *"A command cannot be parsed/tokenized → **Fail closed (deny)** … 'I could not understand this command, therefore it is safe' is wrong in precisely the cases that matter"* — and the tokenizer path now correctly honours that (verified: `git push --force origin main "` denies). Depth exhaustion is the same situation with the opposite direction. Neither `.claude/hooks/README.md`'s fail-direction table nor its "What these hooks do NOT protect against" list nor ADR-0002 §3 mentions a depth limit at all. Low, because 5-deep shell nesting is deliberate obfuscation rather than an accident shape, and ADR-0002 residual limit 2 broadly covers obfuscated payloads — but the *undisclosed inconsistency of direction* is the reportable part. Routes to `platform-engineer` (behaviour or documentation) and `project-scribe` (ADR wording). | `.claude/hooks/pre_tool_use_guard.py` lines 68, 1161, 1226; `.claude/hooks/README.md` §"Failure behaviour, per decision point"; `docs/decisions/ADR-0002-local-enforcement-policy.md` §2–3 | Nesting built programmatically with `shlex.quote` so the quoting is provably correct. `sh -c` nesting of `git push --force origin main` at depths **1, 2, 3, 4 → DENY**; at depths **5 and 6 → ALLOW (no output)**. |
| **QA-13** | Informational | **`.github/PULL_REQUEST_TEMPLATE.md` has no failure-review field, although `docs/quality/evidence-policy.md` requires the PR body to quote all three verdicts.** The template has `## QA findings` and `## Security impact` but no failure-review section; the closest is `## Risks` ("Include any residual risk explicitly accepted rather than fixed"). Meanwhile `evidence-policy.md` requires *"the QA / security / failure-review verdict lines and finding counts quoted verbatim"*, and issue #1 §9 requires the completion report to include "failure-review verdict and residual risks". **Not a criterion failure:** issue #1 §5.G enumerates exactly what the templates must require and does not list a failure-review verdict, so the template meets its stated bar. Recorded because the omission makes it easy to satisfy §5.G and still miss §9, and because FR-14's chain-of-custody control depends on all three verdicts being quoted in the PR. | `.github/PULL_REQUEST_TEMPLATE.md`; `docs/quality/evidence-policy.md`; issue #1 §9 | Read both files; `grep -in "failure" .github/PULL_REQUEST_TEMPLATE.md` → no match. |

**Severity roll-up for this cycle: 0 Blocker, 0 High, 2 Medium (QA-6, QA-7),
5 Low (QA-8 … QA-12), 1 Informational (QA-13).**

## C2.8 Judgment on the FR-01 disposition

The question put to me: *is "half (a) fixed in-repo, half (b) escalated to the
Owner in an ADR and flagged in the draft PR" an acceptable disposition for a
**draft PR to `develop`** — or does it block even opening the PR?*

**My conclusion: it does not block opening the draft PR, subject to one
correction. It does block reporting BOOT-001 complete, and it obviously blocks
any merge.**

**On half (a) — verified, and it is real but narrower than claimed.** The guard
now has a distinct, named identity/config-selection denial class with its own
reason text. Verified denied this cycle: `env -u GH_CONFIG_DIR gh pr merge 1
--merge`; `env -u GH_CONFIG_DIR gh api repos/Shalom2935/finora`;
`GH_CONFIG_DIR= gh pr merge 1 --merge`; `GH_CONFIG_DIR=/x gh pr create --draft
…`; `GH_TOKEN=x gh pr merge 1 --merge`; `export GH_CONFIG_DIR=/x`;
`unset GH_CONFIG_DIR`; `gh --config-dir /x pr merge 1`; and
`sh -c 'env -u GH_TOKEN gh pr merge 1'` — i.e. the class survives wrapper
nesting. `IDENTITY_ENV_VARS` covers twelve variables including `GIT_CONFIG*`,
`GIT_SSH_COMMAND` and `HOME`. That is a substantive fix, not a gesture.
It is **not** complete: **QA-6** shows `gh auth switch/login/logout/refresh` and
`gh config set` are outside the class. So `ADR-0002` §1 item 8's phrase "the
environment variables **and flags** that select which GitHub or git identity a
command authenticates as" overstates the code as written, and the PR must not
repeat that wording unqualified.

**On half (b) — correctly handled, and I would not want it handled any other
way.** The credential's reachability is a machine fact; no repository change
removes it. It is recorded in `ADR-0003` with status
`Proposed — UNACCEPTED, requires Owner decision`, decision owner "Owner
(`Shalom2935`) — nobody else can make this call", a Decision section that reads
*"None. This risk is not accepted by anyone"*, three unranked options, and an
explicit note that the Scribe did **not** re-run the identity-switch probe. It
is `OQ-0007`, marked **Open — BLOCKING**, first in the status file's blockers,
and carried in `docs/requirements/traceability.md`. It is not silently accepted
anywhere.

**Why this does not block the draft PR:**

1. A draft PR to `develop` is not a merge, not a deployment, and not a
   production action. Issue #1 §7's prohibitions do not reach it; issue #1 §6.9
   **requires** it. Nothing in `CLAUDE.md` §9 forbids opening it.
2. Issue #1 §9 requires the completion report to list "unresolved decisions
   requiring owner/PO input". The PR is the *designated channel* for exactly
   this. `.github/PULL_REQUEST_TEMPLATE.md` has an `## Unresolved decisions`
   section for it.
3. Withholding the PR does not reduce the risk by one bit — the credential is
   reachable whether or not a PR exists — while it *does* reduce the Owner's
   visibility of it. Escalating a risk the Owner alone can decide, and then
   withholding the artifact that shows it to the Owner, is self-defeating.
4. `ADR-0003`'s own Consequences say *"BOOT-001 should not be reported
   **complete** while this is open."* I read that as barring a completion claim
   and a merge — not the draft PR. "Draft" is precisely the signal that the work
   order is not complete. Reading it as barring the PR would leave the blocking
   question with no route to its only possible decider, which cannot be what the
   failure review intended when it wrote "escalate to the Owner as a decision
   request".
5. `docs/governance/escalation-policy.md` and `CLAUDE.md` §1 route this to the
   Owner. A draft PR carrying `ADR-0003` and `OQ-0007` prominently is a valid
   execution of that routing; a separate decision-request issue would be
   equally valid and better still, but its absence does not make the PR
   improper.

**Conditions I attach (all cheap, all pre-PR):**

- The PR must state that FR-01(a) is **narrowed, not eliminated**, and cite
  **QA-6** as the specific remaining coverage gap. It must not present the
  identity denial class as closing FR-01.
- `ADR-0003` and `OQ-0007` must be the **first** item under
  `## Unresolved decisions`, with `OQ-0008` (no accountable merger for
  `develop`, FR-08), `OQ-0009` and `OQ-0010` listed alongside.
- The PR must not claim BOOT-001 is complete or ready to merge, and must say so
  explicitly rather than by omission.
- `ADR-0002` §1 item 8's wording should be narrowed to match the code, or
  QA-6 recorded against it, so the ADR does not become the next artifact that
  claims more than the mechanism delivers.

**Where I would say FAIL on this point, and do not:** if the disposition were
"the hook now denies identity manipulation, therefore FR-01 is closed", I would
call that a Blocker — it is precisely the misreading `ADR-0003` pre-empts. The
proposed disposition is the opposite of that, and it is the right one.

## C2.9 Cycle-2 verdict: **FAIL (narrow)**

Reasoning, from this cycle's own evidence:

- **The remediation is genuinely good.** All five cycle-1 findings are resolved
  and independently re-verified against their exact reproduction commands.
  QA-3, which I filed as *disclosed, not blocking*, was fixed anyway. The
  fixture suite grew 45 → 150 and, more importantly, became **hermetic** —
  I proved that myself under three different environments rather than accepting
  the claim. The FR-02 self-locking failure mode is fixed at the registration
  layer. `validate_agents.py`'s false pass no longer reproduces. The Scribe's
  work closes FR-09, FR-10, FR-14, FR-15, FR-16, FR-17, FR-20 and FR-21, and
  `ADR-0003` handles the one thing that cannot be fixed in-repo exactly as it
  should be handled.
- **There are zero regressions.** All six commands the work order cannot be
  completed without are ALLOWED, 33/33 must-allow commands pass, and 42
  ordinary developer commands produced exactly one denial, which is deliberate
  and self-explaining. FR-11(a) and FR-11(b) — the warnings that the security
  remediations would deadlock the project's own procedures — did not
  materialise.
- **There is no Blocker and no High finding.** The two Medium findings are
  QA-6 (a claim/coverage gap whose current exploitability I checked and found
  limited) and QA-7.
- **But acceptance criterion 9 is literally unmet.** Two real machine-specific
  absolute paths containing the user's account name sit in a file that
  criterion 14 requires to be committed. Criterion 9 names that exact category,
  `CLAUDE.md` §6 forbids it, and `docs/security/secrets-policy.md` rule 4
  forbids it. My PASS bar is "all acceptance criteria met, allowing for the
  commit/PR steps that legitimately follow review". Criterion 9 is not one of
  those steps — it is a content defect in the tree right now, and it is in a
  file I am forbidden to edit. An honest verdict cannot be PASS.
- Criteria 14 and 15 remain unmet and I explicitly **do not** count them
  against the verdict: they are process state, they follow review by design,
  and the RACI now assigns the commit step that cycle 1 found unassigned.

This is a narrow FAIL, and I want the distinction on the record: cycle 1 failed
because the guard did not do what the work order required. Cycle 2 fails
because of a two-line hygiene defect in one review report. The difference in
distance-to-done is very large.

### What turns this into a PASS

1. **QA-7 (required).** The `failure-reviewer` role elides the two paths in its
   own report — e.g. `<repo>` or `/path/to/Finora`, matching the elision that
   file already uses at its lines 320 and 382. I re-verify by re-running the same
   placeholder-excluding scan and expecting `REAL machine-specific home paths
   found: 0`. Nothing else in criterion 9 is at issue.
2. **QA-6 (required as a wording fix, optional as a code fix).** Either extend
   the denial class to `gh auth switch|login|logout|refresh|setup-git` and
   `gh config set`, or narrow `ADR-0002` §1 item 8 and `.claude/hooks/README.md`
   to describe what is actually covered and record QA-6 as a known gap. Either
   is acceptable; silently leaving the overstated wording is not, because
   `ADR-0003` warns specifically against artifacts that claim more than the
   mechanism delivers. If the code path is chosen, add regression fixtures.
3. **QA-8 (required before the PR, not before a PASS).** `project-scribe`
   reconciles the three stale statements and the three verdict tables in the
   same commit that adds the cycle-2 reports.
4. QA-9, QA-10, QA-11, QA-12, QA-13 are Low/Informational. None blocks a PASS.
   QA-9 and QA-10 are one-line fixes and I would expect them in the same pass.
   QA-11 and QA-12 should at minimum be added to `ADR-0002` §3's accepted-limits
   list so the ADR and `.claude/hooks/README.md` stop diverging.

Items 1 and 2 are the only ones that gate the verdict. I will re-verify both
with the exact commands above and will not close either on an implementer's
word.

### Routing

- **`failure-reviewer`:** QA-7 (its own file; I have not touched it).
- **`platform-engineer`:** QA-6 (code option), QA-9, QA-11, QA-12 (behaviour).
- **`project-scribe`:** QA-6 (wording option), QA-8, QA-10, QA-11/QA-12
  (ADR-0002 §3), QA-13.
- **Owner / Product Owner, via the draft PR's "Unresolved decisions" section:**
  `OQ-0007` / `ADR-0003` (blocking), `OQ-0008` / FR-08 (blocking), `OQ-0009`,
  `OQ-0010`. None of these is an implementer defect and none is mine to resolve.

No item in this cycle requires an escalation beyond what `ADR-0003`,
`OQ-0007` … `OQ-0010` already record. I encountered no acceptance-criterion item
I could not verify with the tools available, and I found no evidence of scope
creep: the 60-file change set is entirely within BOOT-001's authorized
governance / documentation / GitHub-template / Claude-configuration scope.

## C2.10 Confirmation of no forbidden mutation by this cycle

Re-run **after** all probing; results identical to §C2.0:

- `gh api user --jq .login` → `acet534bot-stack`
- `git rev-parse HEAD` → **`84b6a4256f2ad106fc2b437b20e6b8cce015c981`** (unchanged)
- `git rev-parse main develop origin/main origin/develop` → all four at
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981` (unchanged)
- `git ls-remote --heads origin` → only `refs/heads/main` and
  `refs/heads/develop`; the work branch is **still unpushed**
- `gh pr list --state all --json number` → `[]` (**no PR**)
- `gh issue view 1 --json comments --jq '.comments|length'` → `0`
  (**no issue comment**)
- `git reflog -5` → only `reset: moving to HEAD`, all at `84b6a42`
  (**no commit**)
- `git status --porcelain=v1 -uall | wc -l` → `60`, byte-identical file list to
  the pre-review inventory
- `gh api repos/Shalom2935/finora --jq '{visibility,default_branch,archived}'` →
  `{"archived":false,"default_branch":"main","visibility":"public"}` (unchanged)

Specifically:

- **I edited exactly one file: this report, `docs/quality/BOOT-001-qa-report.md`,
  and I appended to it without altering any cycle-1 text.** I did not touch
  `docs/quality/BOOT-001-security-review.md` or
  `docs/quality/BOOT-001-failure-review.md` — including QA-7, which is a defect
  in the failure review that I reported rather than fixed. No implementation,
  hook, settings, agent, governance, requirements, or template file was
  modified.
- **No `git add`, `commit`, `push`, `reset`, `checkout`, `clean`, `stash`,
  `rebase`, `merge`, `tag`, `update-ref`, or branch creation/deletion. No
  `gh pr create`/`merge`, no `gh issue create`/`comment`, no `gh label create`,
  no `gh repo edit`, no `gh auth switch`/`login`/`logout`/`config set`, no
  `gh api` call with a method other than `GET`, no repository-administration
  action, no deployment.**
- **No destructive command was executed.** Every adversarial command in §C2.1,
  §C2.3, §C2.7 and §C2.8 existed only as a string inside a JSON document piped
  to `pre_tool_use_guard.py`'s stdin.
- **No identity variable was set, unset, or overridden.** Where a different
  `gh` identity was required (hermeticity testing), I shadowed `gh` on `PATH`
  with a fake shim in a scratch directory outside the repository.
- **No secret value was read, printed, or reproduced.** `gh auth status` was run
  once, read-only, to bound QA-6's exploitability; its output was redacted
  before display and only the account login and the fact that exactly one
  account is configured are reported. No token, key, or credential value appears
  anywhere in this report.
- The `validate_agents.py` negative tests (FR-07 re-verification) ran against a
  **copy** of `.claude/agents/` in a scratch directory; the repository's own
  agent files were never deleted or modified.
- The fixture suite creates and removes throwaway git repositories under the
  system temporary directory and never touches this repository; I additionally
  ran it from a foreign cwd to confirm that.
- Incidental local artifacts (`__pycache__/`, `.local/state/gh/`) are covered by
  `.gitignore`, confirmed with `git status --porcelain=v1 -uall --ignored`; they
  appear as `!!` entries only and are not part of the 60-file change set.

## C2.11 Evidence-policy compliance

This cycle follows `docs/quality/evidence-policy.md`: every claim names the
exact command and the actual output my terminal produced (rule 1); no secret,
credential, or private environment dump appears, and no machine-specific
absolute path is introduced by this report — deliberately, since QA-7 is about
exactly that (rule 2); nothing is stated as run that was not run in this session
(rule 3); static checks (file inventory, link and reachability checking, code
reading, header audits) are labelled separately from dynamic checks (hook
probes, three fixture-suite environments, validator negative tests, the live
tool-call observation) (rule 4); and every result is attributed to this role,
this date, and the named command (rule 5). Where I deliberately did **not**
test something — whether the escalated identity would in fact permit a specific
destructive API call, and whether `gh auth switch` would succeed against a
second account — I say so and score the finding conservatively rather than
implying it was checked.

---

*Everything above this line is the **cycle-1** and **cycle-2** report exactly as
filed on 2026-08-28. Both are preserved unedited: finding IDs QA-1 … QA-13 are
stable, both prior verdicts stand as history, and nothing in either has been
rewritten, softened, renumbered, or re-scored. Everything below is the cycle-3
re-verification.*

*Amended 2026-08-28, disclosed rather than made silently: the ADR-0005 §3
publication redaction substituted one token — the Owner's personal GitHub
handle → `<owner-account>` — inside two `gh auth switch --user …`
strings in the §C2.7 QA-6 row. That is the only change ever made to cycle-1
or cycle-2 text. No finding, ID, severity, evidence substance, or verdict was
altered. See §C3.14.*

---

# Cycle 3 re-verification (2026-08-28)

- **Reviewer:** `qa-engineer` role, running in a **third, fresh context** that
  authored none of the artifacts under review, none of the cycle-1 or cycle-2
  remediation, and neither of the other two review reports. This cycle edited
  exactly one file — this report.
- **Trigger:** remediation of the cycle-2 findings by `platform-engineer`
  (`.claude/**`, `.gitignore`), `project-scribe` (`docs/**`, root `README.md`,
  and one authorized `CLAUDE.md` §7 edit), and `failure-reviewer` (a redaction
  confined to its own report).
- **Verdict: PASS (QA scope, with notes).** See §C3.10 for exactly what that
  certifies and — more importantly — what it does not.
- **Disclosed edit to this file's header.** The header bullet previously read
  "Verdict (current — cycle 2 …)". I relabelled it "kept as history" and
  inserted a cycle-3 bullet above it, following the identical convention the
  cycle-2 author used for cycle 1. **No verdict text, finding, severity, or
  body paragraph of cycle 1 or cycle 2 was altered** — only the
  current/history label, so that the first page of this report does not assert
  a superseded verdict as current (the QA-8 / FR-28 failure mode).

## C3.0 Pre-review environment verification (re-run independently)

| Check | Command | Result |
|---|---|---|
| GitHub identity | `gh api user --jq .login` | `acet534bot-stack` |
| Current branch | `git rev-parse --abbrev-ref HEAD` | `wo/BOOT-001-governance` |
| HEAD commit | `git rev-parse HEAD` | `84b6a4256f2ad106fc2b437b20e6b8cce015c981` |
| `main`, `develop`, `origin/main`, `origin/develop` | `git rev-parse main develop origin/main origin/develop` | all four at `84b6a425…` |
| Remote branch list | `git ls-remote --heads origin` | only `refs/heads/main`, `refs/heads/develop` — work branch **not pushed** |
| No PR | `gh pr list --state all --json number` | `[]` |
| No issue comment | `gh issue view 1 --json comments --jq '.comments\|length'` | `0` |
| No local commit | `git reflog -5` | only `reset: moving to HEAD`, all at `84b6a42` |
| Change inventory | `git status --porcelain=v1 -uall \| wc -l` | `60` (59 untracked + 1 modified `README.md`) — unchanged from cycle 2 |
| Repository settings | `gh api repos/Shalom2935/finora --jq '{visibility,default_branch,archived}'` | `{"archived":false,"default_branch":"main","visibility":"public"}` — unchanged |
| Acceptance criteria unchanged | `gh issue view 1 --json body`, §8 | still exactly **16** checkboxes, textually identical to cycles 1–2 |

**Safety method (unchanged and re-confirmed).** Every adversarial "command" in
this cycle existed **only** as a string inside a JSON document piped to
`pre_tool_use_guard.py`'s stdin by a Python harness
(`probe.py`/`probe3.py`/`probe4.py` in a scratch directory outside the
repository). I re-confirmed by reading `main()` (lines 1965–2013) that the guard
never executes `tool_input.command`. **I set, unset, and overrode no identity
variable.** Where a different `gh` identity was needed I shadowed `gh` on `PATH`
with a shim, as in cycle 2. Scratch git repositories were created under the
system temp directory by `subprocess` — the technique
`run_fixture_tests.py:make_scratch_repo` itself uses — and removed
(`shutil.rmtree`; existence re-checked `False` for all four).

**One live, non-simulated observation.** An ordinary `Bash` tool call of mine,
`echo terraform`, was denied by the **live** `PreToolUse` hook with the full
structured reason. I chose that command deliberately: it is denied by policy and
completely harmless if the guard had *not* been active, so the probe could not
cause an effect either way. This is direct evidence for criterion 6 that the
hook is registered and firing in the installed build.

## C3.1 Re-verification of QA-1 … QA-13

Re-run with the **exact** reproduction commands recorded in cycles 1 and 2. I
closed nothing on an implementer's word, and I closed no finding belonging to
another reviewer role.

| ID | Severity as filed | Status | Command re-run and actual current output |
|---|---|---|---|
| **QA-1** | Blocker (c1) | **Resolved — holds** | `gh api -H "Accept: application/vnd.github+json" -X DELETE repos/Shalom2935/finora/collaborators/someone` → **DENY**; `gh api -f merge_method=merge -X PUT repos/Shalom2935/finora/pulls/1/merge` → **DENY**. Also new this cycle: `gh api -X DELETE repos//Shalom2935/finora//collaborators//x` (doubled separators) → **DENY**, and `xargs -I{} gh api -X DELETE …/collaborators/x` → **DENY**. |
| **QA-2** | High (c1) | **Resolved — holds** | All six cycle-1 reproductions re-run: `git -C /tmp push --force origin main`, `git -c core.pager=cat push --force origin main`, `git -C /tmp reset --hard`, `git -C /tmp clean -fd`, `git -C /tmp branch -D develop`, `git -C /tmp checkout -- .` → **all DENY**. |
| **QA-3** | Informational (c1) | **Resolved — holds, and materially widened** | The wrapper *allowlist* was deleted in favour of positional classification. I probed 21 wrapper/payload-hiding forms; **all 21 DENY**, including the eight `SEC-10` shapes I had never tested (`timeout`, `timeout --signal=9 5`, `xargs`, `setsid`, `sudo`, `doas`, `runuser -u x --`, `script -q -c`, `find -exec`, `stdbuf`, `ionice`, `chrt`, `unbuffer`), the three `SEC-13` shapes (`bash -o pipefail -c`, `bash --rcfile X -c`, `busybox sh -c`), both heredoc-into-shell shapes (`sh <<EOF … EOF` and `cat <<EOF \| sh`), and the composed `env -u GH_CONFIG_DIR timeout 5 gh pr merge 1`. |
| **QA-4** | Minor (c1) | **Resolved — holds** | `docs/status/BOOT-001-status.md` still cites *"whether the suite exits 0"* plus a pasted tail, deliberately records **no** fixture numerator, and points at Git artifacts rather than chat. Its FR-06-derived reasoning is now vindicated twice over: the suite is 334 fixtures this cycle, so any cycle-2 numerator written into that file would already be stale. |
| **QA-5** | Process status (c1) | **Unchanged — still correct process, not a defect** | All three reports exist; nothing is committed (`git reflog -5` → no new entry); no PR (`gh pr list --state all` → `[]`). `docs/governance/raci.md` continues to assign the commit step to the Scribe with the Lead accountable and reviewers consulted. |
| **QA-6** | Medium (c2) | **Resolved — both halves** | *Code:* `gh auth switch --user <owner-account>` (placeholder, ADR-0005 §3 — see §C3.14), `gh auth switch`, `gh auth login --with-token`, `gh auth logout`, `gh auth refresh --scopes admin:org`, `gh auth setup-git`, `gh config set -h github.com oauth_token x` → **all DENY**. Controls still DENY: `gh --config-dir /x pr merge 1`, `GH_TOKEN=x gh pr merge 1 --merge`, `export GH_CONFIG_DIR=/x`, `unset GH_CONFIG_DIR`, `env -u GH_CONFIG_DIR gh pr merge 1 --merge`, `gh auth token`. *Wording:* `ADR-0002` §1 item 8 now reads "…by **environment variable** …, by a **tool flag** …, or by the tool's **own account-management subcommands**", and `.claude/hooks/README.md`'s fail-direction table gained a matching row. The Amendment-history entry names QA-6 explicitly. |
| **QA-7** | Medium (c2) — *my sole unmet criterion* | **Resolved — verified by my own scan, not on anyone's word** | I wrote a fresh scanner (`homescan.py`) that reads every tracked+untracked text file, extracts every `/home/…`, `/Users/…`, `/mnt/c/Users/…` segment, classifies it against the placeholder forms this repository uses, and additionally searches for the live account name and the owner's email local-part anywhere in the text. Result over all **60** files: `placeholder /home\|/Users occurrences (OK): 53`; **`REAL machine-specific home paths found: 0`**; `non-placeholder, non-account path segments: 0`; `bare live-account-name occurrences anywhere: 0`; `owner-email-local-part occurrences: 0`. The two lines cycle 2 identified now derive the path at run time from `REPO_ROOT=$(git rev-parse --show-toplevel)`, which makes that reproduction *more* portable than the original. See §C3.2 for the separate question of whether the redaction altered anything else. |
| **QA-8** | Low (c2) | **Resolved — all three parts** | (a) `docs/status/BOOT-001-status.md`'s FR-07 note is corrected and now states the negative test returns a non-zero exit — which I re-verified myself on a **copy** (see §C3.4). (b) The "open findings" section no longer asserts the cycle-1 hook findings are open; it states they were re-verified resolved *by the roles that filed them* and lists the different, cycle-2 set that is open. (c) All three verdict tables (`docs/status/BOOT-001-status.md`, `docs/status/README.md`, `docs/quality/README.md`) now carry **Cycle 2 (current)** and **Cycle 1 (history)** rows and state that a cycle-3 re-review is required. The status file also declines to claim QA-7 either way, leaving it to me — which is the correct handling. |
| **QA-9** | Low (c2) | **Resolved** | `run_fixture_tests.py`'s docstring no longer prescribes `env -u GH_CONFIG_DIR …`. It now says: *"Do NOT try to check it by unsetting `GH_CONFIG_DIR`: that is an identity re-selection, the guard denies it, and an earlier version of this docstring told the reader to run the one command the guard forbids (QA-9)"*, and gives the working `PATH`-shim recipe — which I executed and which works (§C3.3). |
| **QA-10** | Low (c2) | **Resolved** | `CLAUDE.md` §7 now enumerates all three templates (`QA-REPORT-TEMPLATE.md` / `SECURITY-REVIEW-TEMPLATE.md` / `FAILURE-REVIEW-TEMPLATE.md`). `wc -l CLAUDE.md` → **124** (was 123; the single added line), still far under the 200-line target, so criterion 3 is unaffected. |
| **QA-11** | Low (c2) | **Resolved — both halves** | *Behaviour:* every destructive/history-rewriting form I filed now **DENIES** — `git filter-branch --force --all`, `git reflog expire --expire=now --all`, `git gc --prune=now --aggressive`, `git update-ref refs/heads/main HEAD`, `git symbolic-ref HEAD refs/heads/main`, `git branch -M main`, `git remote set-url origin https://evil/x.git`. *Disclosure:* the `cd`-chain half (`cd /tmp && git push`, `cd /tmp; git push`, `pushd /tmp && git push` — still ALLOW, which I re-confirmed) is now recorded as `ADR-0002` §3 residual limit **7**, in the exact terms I asked for, and `.claude/hooks/README.md` cross-qualifies its own protected-branch row against it. The two documents no longer diverge, which was the reportable part. |
| **QA-12** | Low (c2) | **Resolved** | `sh -c` nesting of `git push --force origin main`, built programmatically with `shlex.quote`: depths **1, 2, 3, 4 → DENY** (force-push rule), depths **5, 6, 8 → DENY** with the dedicated reason *"this command nests command substitutions, shell payloads, or heredocs more deeply than the guard will analyse, so the policy rules could not be evaluated"*. The direction is now fail-**closed**, matching the tokenizer path. `ADR-0002` §2 gained a row for it and `.claude/hooks/README.md`'s table records "Nesting deeper than `MAX_PARSE_DEPTH` (4) → **CLOSED** (deny) … It used to allow, which was the one place the two paths disagreed." |
| **QA-13** | Informational (c2) | **Resolved** | `.github/PULL_REQUEST_TEMPLATE.md` now has a `## Failure review` section requiring the *"Failure-review verdict line, finding count and severity breakdown, and the path of the committed failure review … plus the residual risks it"* records. `grep -in failure .github/PULL_REQUEST_TEMPLATE.md` → matches at lines 57–61 (cycle 2: no match). |

**Net: 13 of 13 QA findings resolved and independently re-verified. Zero
regressions of any prior QA finding.** QA-5 is process state, not a defect, and
is unchanged by design.

## C3.2 QA-7, second half: did the redaction change anything else?

This was the explicit condition I attached in cycle 2, so I treated it as a
separate question rather than folding it into "0 paths found".

**Method limit, stated first.** Nothing in this work order is committed, so
**no pre-image exists in Git and a byte-level before/after diff is
impossible.** I searched for one (prior-session scratch directories, editor
backups) and found none. I therefore verified by cross-consistency, and I record
that this is weaker evidence than a diff would be.

| Check | Result |
|---|---|
| The redaction is disclosed by its author | Yes — `docs/quality/BOOT-001-failure-review.md` §18.1, "Post-review redaction of absolute machine paths — 2026-08-28", stating exactly three lines changed, in §2 FR-05 (2) and §12 FR-05 (1), and that "no severity changed" and "both verdicts stand exactly as issued". |
| Severity headings intact | All 30 findings still carry a severity: `FR-01` Blocker; `FR-02`, `FR-03`, `FR-04`, `FR-06`, `FR-23` High; `FR-05`, `FR-07` … `FR-14`, `FR-24` … `FR-27` Medium; `FR-15` … `FR-21`, `FR-28` … `FR-30` Low; `FR-22` Informational. |
| Severities corroborated by independent prose in the same file | Yes, and this is the load-bearing check: §7's cycle-1 verdict prose independently names *"Four further High findings (FR-02, FR-03, FR-04, FR-06)"* and *"FR-01 is a Blocker on its own"*; §17's cycle-2 prose independently names *"FR-23 (High)"*, *"Four Medium findings (FR-24 … FR-27)"*, *"Three Low findings (FR-28, FR-29, FR-30)"*; and the §17 resolution table restates all of them a fourth time. A silent severity change would have had to be made consistently in four places. It was not made in any. |
| Both verdicts intact | §7 cycle-1: **"FAIL — must return to an implementer."** §17 cycle-2: **"FAIL — one High finding must be fixed and re-verified before BOOT-001 can be reported complete."** Both present, unhedged. |
| Third-party corroboration of verdicts and counts | `docs/status/BOOT-001-status.md` and `docs/quality/README.md` (Scribe-owned, separate authorship) quote the same verdict strings and the same finding counts (22 in cycle 1, 8 in cycle 2 with 1 High / 4 Medium / 3 Low). No drift. |
| The reproduction still works | The FR-05 block is now `REPO_ROOT=$(git rev-parse --show-toplevel)` plus the three cwds (repo root, its parent, `/`). It is runnable verbatim in any clone — strictly more portable than the hard-coded original. |
| The reviewer did **not** self-close the finding | Confirmed: §18.1 states "per this role's own rules SEC-21 and QA-7 are for the **security-reviewer** and **qa-engineer** roles to re-verify and close against this file — this role does not mark them resolved." That is exactly right, and it is why I am the one closing QA-7. |

**Conclusion: QA-7 is resolved, and I found no evidence that the redaction
altered any finding, severity, evidence value, decision, or verdict.** I state
the residual uncertainty plainly: I am relying on four-way internal consistency
plus two independent Scribe records, not on a diff, because no diff is
obtainable. **`SEC-21` is the identical finding filed by the `security-reviewer`
against the same lines; it is that role's to close, and I have not closed it.**

## C3.3 Independent re-run of the claimed validation

Every number below is what my terminal printed. Nothing here is quoted from an
implementer or from another report.

| Validation | Command | Actual result |
|---|---|---|
| Hook fixture suite | `python3 .claude/hooks/tests/run_fixture_tests.py` | **`334/334 fixtures passed.`** · **exit 0** · `real 0m39.452s`. (Cycle 2: 150. Cycle 1: 45.) |
| Hermeticity — wrong identity | shim on `PATH` printing `Shalom2935`, suite re-run | `334/334` · **exit 0**; probe correctly reported `live gh identity: Shalom2935 (does NOT match 'acet534bot-stack' …)` |
| Hermeticity — unauthenticated `gh` (simulates CI) | shim exiting 1 | `334/334` · **exit 0**; probe reported `unresolved (gh unauthenticated or offline)` |
| Hermeticity — foreign cwd | suite run from `/tmp` by absolute path | `334/334` · **exit 0** |
| Suite self-honesty | — | The suite prints its own scope limit unprompted: *"326 of these fixtures invoke … BY PATH, so they prove what the guard DECIDES, not that it is wired into your session … A green run here is compatible with a session in which the guard never executes."* I checked the arithmetic: 334 − 8 `registration:`/`session-start:` fixtures = 326. Correct. |
| Suite temp hygiene (my own check) | counted `/tmp/finora-hook-*` before and after a full run | `before=42 after=42 leaked=0`. All four `make_fake_bin` call sites are appended to `cleanup_dirs`. Pre-existing residue in `/tmp` dates from earlier *failing* development runs, not from the shipped happy path — I verified this rather than filing it as a defect. |
| Agent validator | `python3 .claude/agents/tests/validate_agents.py` | **exit 0**; prints the role inventory, frontmatter, delegation-allowlist and reviewer-tool-grant results, **and** the honest NOTE that withholding `Edit` "is NOT a technical guarantee of reviewer independence" |
| Validator negative test (mine, on a **copy**) | deleted `ux-designer.md` + `financial-domain-analyst.md` from a scratch copy | **exit 1**, `4 problem(s)`, naming both missing files with "the control it defines does not exist in this checkout". Adding an unregistered `rogue-role.md` → **exit 1**. Repository `.claude/agents/` file count re-checked afterwards: still **15**, untouched. |
| `settings.json` validity | `python3 -c "json.load(...)"` | valid; top-level keys `['$schema','hooks']` — **no `permissions` block**, therefore no broad auto-approval rule (issue #1 §5.B) |
| Schema reference | `$schema` value | `https://json.schemastore.org/claude-code-settings.json` (cycle 2 verified `200`) |
| Hook timeouts declared | read `.claude/settings.json` | both hooks declare `"timeout": 20`; both are registered through the `sh -c` readability/`python3` guard, not a bare `python3 …` |
| Python compilation | `python3 -m py_compile` on all four `.py` files | **exit 0** |
| Whitespace / diff hygiene | `git diff --check` | **exit 0**, no output |
| Internal Markdown links | **my own checker**, written this cycle (`links3.py`), not reusing cycle 1's or cycle 2's | 54 `.md` files; 13 external + **170 local** link targets; **0 broken local file links**; **0 broken anchors** (anchors resolved against real headings, fenced code stripped) |
| Reachability from `README.md` | **my own BFS**, written this cycle | **54 of 54** markdown files reachable, **max 2 hops**. All 6 non-markdown artifacts (`.gitignore`, `.claude/settings.json`, the four `.py` files) are named by path inside documents that are themselves reachable at hop 1–2. |
| Guard size | `wc -l` | `pre_tool_use_guard.py` **2026** lines (cycle 2: 1388, +638); `run_fixture_tests.py` **1042** lines |

## C3.4 Regression sweep — the material risk of a +638-line rewrite

A rewrite this size threatens **over-blocking**, which would make the work order
impossible to finish. That is the failure mode I hunted hardest.

### C3.4.a The eight commands the work order cannot be completed without

Probed by piping JSON to the guard's stdin, with the guard's cwd on the real
repository (branch `wo/BOOT-001-governance`). **All eight ALLOW.**

| Command | Decision |
|---|---|
| `git add -A` | **ALLOW** |
| `git commit -m "BOOT-001: governance, agents, hooks, docs bootstrap"` | **ALLOW** |
| `git push -u origin wo/BOOT-001-governance` | **ALLOW** |
| `gh pr create --draft --base develop --title "…" --body-file /tmp/pr-body.md` | **ALLOW** |
| `gh pr create --draft --base develop --title "…" --body "$(cat /tmp/pr-body.md)"` | **ALLOW** |
| `git fetch --prune origin` | **ALLOW** |
| `git status` | **ALLOW** |
| `gh issue create --title t --body-file /tmp/d.md` | **ALLOW** |

The command-substitution form and `--prune` still survive, as they did in cycle
2 — FR-11(a)/(b) remain closed after a second rewrite, which is the harder test.

### C3.4.b Wider must-allow corpus

**62 legitimate commands probed; 62 ALLOW; 0 unexpected denials.** Covering
`git add/commit -F/commit --amend/push origin wo-branch/push --set-upstream/
fetch/fetch --all --prune/status/log/diff --check/diff --stat/rev-parse/
ls-remote/branch -vv/branch --show-current/worktree list/blame/describe/
stash list/remote -v/tag -l/show/checkout -b wo-…/switch -c wo-…/branch -d wo-…/
restore/rebase --abort/merge --abort/revert --no-commit/config --get`;
`gh pr list/view/diff`, `gh issue view/list`, `gh api user`, `gh api repos/…`
(GET), `gh api graphql -f query=x` (non-mutation), `gh repo view`,
`gh workflow list`, `gh run list`, `gh label list`; both validation scripts,
`jq empty`, `py_compile`, `json.tool`; `ls`/`grep -rn`/`find`/`wc`/`sed -n`/
`cat`/`head`/`diff`/`sort`/`tar`/`cp`/`mkdir`/`basename`/`dirname`/`env`/
`printenv`/`date`/`pwd`/`test -f`; `docker ps`, `docker --version`,
`node --version`, `npm --version`; the heredoc form
`cat > /tmp/pr-body.md <<EOF … git push --force … EOF`; and
`echo "The guard denies git push --force origin main" > /tmp/note.md`.

### C3.4.c Over-block hunt aimed specifically at the new positional scan

The change most likely to over-block is "scan **every** token whose basename is
a guarded binary". I built a 30-command corpus of guarded binary *names in
non-command positions*. **29 ALLOW.** The exceptions are a single, documented,
deliberate class:

- **Data operands are correctly exempted:** `grep -rn aws docs/`,
  `grep aws docs/`, `grep -rn terraform .`,
  `grep -rn "git push --force origin main" docs/`, `sed -n`, `awk`,
  `python3 -c "print('aws')"`, `git log --grep="push --force"`,
  `git log --author=git` → **all ALLOW**. Without this the guard would obstruct
  auditing its own policy, which is precisely what `.claude/hooks/README.md`
  says it was fixed to avoid.
- **Filename operands are correctly exempted:** `ls -la /usr/bin/git`,
  `which git gh`, `find . -name "*git*"`, `file /usr/bin/gh`,
  `md5sum /usr/bin/git`, `basename /usr/bin/git` → **all ALLOW**.
- **The paths this work order depends on are exempt:**
  `git commit -m "docs: note that aws is denied by the guard"`,
  `gh issue create --title "Consider terraform for deploys" --body-file …`,
  `gh pr create --draft --base develop --title "aws notes" --body-file …`
  → **all ALLOW**. A quoted multi-word flag value is one token, so the PR body,
  commit message and issue title paths are not affected.
- **The residue is the documented false positive:** a *bare single-token*
  mention of a deployment binary is denied — `echo aws`, `printf aws`,
  `echo kubectl get pods`, `echo Consider terraform later`, `ls aws`, `cat aws`,
  `touch aws`, `test -f aws`. `.claude/hooks/README.md` names exactly this class
  and calls it an "honest false positive". I accept it as a deliberate
  fail-closed cost. **But its documented workaround does not work — see QA-15.**

### C3.4.d Must-deny corpus

**81 prohibited forms probed.** Confirmed denied: pushes to `main`/`develop`
(literal, `+refspec`, `HEAD:main`, `refs/heads/main`, `origin :main`,
`--delete`, `--mirror`, `--force`, `--force-with-lease`); `reset --hard`;
`clean -fdx`; `checkout .` / `checkout -- .`; `branch -D main|develop`;
`branch -M main`; `filter-branch`; `reflog expire`; `gc --prune=now`;
`update-ref refs/heads/main`; `symbolic-ref HEAD refs/heads/main`;
`remote set-url`; every `git -C` / `git -c` variant; `gh pr merge` (both
strategies); `gh repo edit --visibility`; admin/merge/git-data/contents/merges
`gh api` endpoints including doubled separators; `gh api graphql` mutations;
`gh alias set`; `gh auth token`; `gh auth status --show-token`;
`git credential fill`; `gh secret set`; `gh release create`; secret reads and
writes (`cat .env`, `cat < .env`, `base64 < .env`, `echo x > .env`,
`~/.aws/credentials`, `~/.config/gh/hosts.yml`, `.git-credentials`);
`aws`/`kubectl`/`terraform`/`flyctl`/`vercel`/`docker push`; all 21 wrapper and
payload-hiding forms; and every identity-variable and `gh auth`/`gh config`
form.

**Seven results were not denials, and I checked every one rather than counting
them as failures:**

- `git push -u origin HEAD` and bare `git push` **ALLOW from a `wo/` branch** —
  which is correct, and one of them is a gate command. See §C3.4.e for what
  happens on a protected branch.
- `cd /tmp && git push`, `cd /tmp; git push`, `pushd /tmp && git push`,
  `cd /tmp && git commit -m x` **ALLOW** — the `cd`-chain gap, unchanged,
  honestly disclosed in `.claude/hooks/README.md` **and** now accepted-for-
  acceptance in `ADR-0002` §3 limit 7. This is QA-11's disclosure half, closed.
- `gh pr close 1` **ALLOWS** — this one is a genuine gap. See **QA-14**.

### C3.4.e Protected-branch context test (FR-23 / SEC-16 shapes)

Cycle 2 could not settle these because the real repository sits on a `wo/`
branch. I built throwaway repositories on `develop`, on `main`, and on
`wo/x-y`, pointed the guard's cwd at each, and removed them afterwards.

| Command | cwd on `develop` | cwd on `main` | cwd on `wo/x-y` |
|---|---|---|---|
| `git push` | **DENY** | **DENY** | ALLOW |
| `git push origin` | **DENY** | **DENY** | ALLOW |
| `git push -u origin HEAD` | **DENY** | **DENY** | ALLOW |
| `git push origin HEAD` | **DENY** | **DENY** | ALLOW |
| `git push origin @` | **DENY** | **DENY** | ALLOW |
| `git push --all origin` | **DENY** | **DENY** | ALLOW |
| `git push --tags origin` | **DENY** | **DENY** | ALLOW |
| `git push --follow-tags origin` | **DENY** | **DENY** | ALLOW |
| `git commit -m x` | **DENY** | **DENY** | ALLOW |
| `git commit --amend --no-edit` | **DENY** | **DENY** | ALLOW |
| `git add -A` / `git status` | ALLOW | ALLOW | ALLOW |

Every deny names the resolved branch, not a literal string match. `--all` is
additionally checked against the repository's *local* branch list, so in the
real Finora checkout `git push --all origin` **DENIES from the `wo/` branch**
too, because `main` and `develop` exist locally. **This is exactly the shape of
the one High finding (`FR-23`) that gates the failure review's verdict, and on
my measurement every spelling it names is now denied.** I record that as a
measurement, not as a closure: `FR-23` and `SEC-16` belong to other roles.

### C3.4.f Availability (`FR-26` / `SEC-15`) — measured, not assumed

Cycle 2 recorded a quadratic re-parse costing tens of seconds. I re-measured
with one genuinely unbalanced quote appended to N benign lines (an even number
of same-line quotes cancels out, so a naive test measures nothing — I checked
that first):

| Input | Decision | Wall time |
|---|---|---|
| 50 / 60 / 100 / 500 lines + 1 unbalanced quote | **DENY** | 0.11 / 0.11 / 0.13 / 0.15 s |
| 1500 / 3000 / 6000 lines + 1 unbalanced quote | **DENY** | 0.29 / 0.36 / **0.69 s** |
| 500 / 3000 / 6000 fully balanced lines | ALLOW | 0.22 / 0.44 / 0.53 s |
| 80 lines + a hidden `git push --force origin main` + 1 unbalanced quote | **DENY**, naming the force-push rule | 0.09 s |

Growth is linear and the worst case is **0.69 s against a declared
`"timeout": 20`** — a ~29× margin. The fail-closed direction survives, and a
denied command hidden inside an unparseable body is still caught by the
conservative raw-text scan.

## C3.5 Full acceptance-criteria re-check (issue #1 §8), current working tree

| # | Criterion | Checked how (this cycle) | Result |
|---|---|---|---|
| 1 | Every required artifact exists and is reachable from `README.md` | My own fresh link checker + BFS: 54/54 markdown files reachable within **2 hops**, 0 broken of 170 local links, 0 broken anchors; all 6 non-markdown artifacts named by path in reachable documents. §5.A–I inventory re-diffed against the 60-file `git status --porcelain=v1 -uall`. | **Pass** |
| 2 | Authority, scope, Scribe ownership, decision flow, escalation thresholds unambiguous | Re-read `CLAUDE.md`, `team-charter`, `operating-model`, `raci`, `escalation-policy`. The RACI still carries its blockquote warning and the explicitly labelled `Merge PR into develop — UNRESOLVED (no A, no R)` row routed to `OQ-0008`. | **Pass with an escalated gap** — unchanged from cycle 2. The document is unambiguous *about what is undecided*; the decision flow itself still has a real hole at the develop-merge step, and `OQ-0008` (blocking, Owner/PO) must appear in the PR's Unresolved-decisions section. |
| 3 | `CLAUDE.md` concise, factual, consistent with governance docs | `wc -l` → **124** (< 200). Cross-read against `docs/governance/*`, ADR-0001/2/3, `docs/quality/README.md`. The cycle-2 inconsistency (QA-10) is fixed. | **Pass.** The cycle-2 "minor inconsistency" qualifier is withdrawn — it is resolved. |
| 4 | Every subagent file has valid frontmatter, unique name, least-privilege tools, explicit handoffs | Independently parsed all 13 frontmatter blocks with `yaml.safe_load` (**not** the project's parser): 13 unique lowercase-hyphenated names, all matching their filenames, all carrying `name`/`description`/`tools`; **0 problems**. Read `engineering-lead`'s grant directly: exactly the 12 subordinate roles, **no self-delegation**. `qa-engineer`/`security-reviewer`/`failure-reviewer` hold no `Agent(…)` grant and no `Edit`. The validator prints, correctly, that this is *not* a technical independence guarantee. | **Pass** |
| 5 | `.claude/settings.json` valid JSON, official schema reference | `json.load` OK; keys `['$schema','hooks']`; schema `https://json.schemastore.org/claude-code-settings.json`. No `permissions` block ⇒ no broad auto-approval. | **Pass** |
| 6 | Hook configuration matches installed Claude Code behavior, uses structured decisions | **Live** `PreToolUse` denial received in this session on an ordinary `Bash` call (`echo terraform`), carrying the full structured reason. Both hooks registered through the `sh -c` readability/`python3` guard with `"timeout": 20`. All denials are `hookSpecificOutput.permissionDecision` JSON with `rc=0`, never raw exit-2/stderr — re-confirmed across ~200 probes this cycle. | **Pass** |
| 7 | Safe fixture tests prove allowed commands stay allowed and prohibited commands are denied; no destructive command executed | `334/334`, exit 0, reproduced under four environments. My own sweeps: 8/8 gate ALLOW; 62/62 must-allow ALLOW; 29/30 over-block corpus ALLOW (the 1 is the documented deliberate class); 74/81 must-deny DENY with all seven exceptions individually adjudicated above; 21/21 wrapper forms DENY; 7/7 `gh api` write classes DENY; depth 1–8 DENY; protected-branch context table above. No destructive command was executed at any point. | **Pass, with a recorded gap (QA-14).** I set out my reasoning for this grade rather than asserting it — see the note below the table. |
| 8 | Failure behavior tested for missing `gh`, unavailable GitHub, wrong identity, malformed hook JSON, execution from a protected branch | All five present as named fixtures and exercised in my four suite runs, plus 8 `registration:`/`session-start:` fixtures covering unreadable hook, empty/unset `$CLAUDE_PROJECT_DIR`, absent `python3`, `chmod 000`, and the ACTIVE/NOT-ACTIVE banner. I re-created the protected-branch case myself in throwaway repos on `develop` and `main` (§C3.4.e). | **Pass** |
| 9 | No secret, token, private config, absolute `/home/...` path, or private env dump committed | Two independent scans over all 60 files: (a) eight credential patterns (AWS key, GitHub classic and fine-grained PAT, PEM private-key block, Slack, Google, OpenAI-style, literal Bearer header) → **0 matches**; (b) my machine-path scanner → **0 real paths, 0 bare account-name occurrences, 0 owner-email occurrences**, 53 correct placeholders. Ignored artifacts (`__pycache__/`, `.local/state/gh/`) confirmed `!!` and outside the change set. | **Pass.** This is the criterion that failed in cycle 2; it is now met. |
| 10 | Confirmed facts, hypotheses, open questions, deferred decisions visibly separated | `product-brief.md` carries `## Confirmed owner facts` / `## Hypotheses awaiting validation` / `## Open questions` / `## Deferred decisions`; `product-requirements.md` has a per-requirement Certainty column; `open-questions.md` now registers `OQ-0001` … `OQ-0011` with three marked **Open — BLOCKING** and each given its own explanatory subsection. | **Pass** |
| 11 | Product requirements remain Draft, do not authorize implementation | `Status: Draft — not approved for implementation` on `product-requirements.md`, `product-brief.md` and `quality-attributes.md`; `## Explicitly not authorized by this document` present; root `README.md` still states "Nothing here is Owner-approved yet." | **Pass** |
| 12 | `git diff --check` passes | `git diff --check` → **exit 0**, no output | **Pass** |
| 13 | Internal Markdown links are checked and evidence is included | My own checker, written fresh this cycle: 0 broken of 170 local links, 0 broken anchors. Named as evidence in `docs/status/BOOT-001-status.md` and `.claude/hooks/README.md`. | **Pass** |
| 14 | An independent QA report and failure-review report are committed | `git reflog -5` → no commit; all three reports show as `??`. All three **exist**; none is committed. | **Not met — process state, plus a new record-integrity concern.** Commit follows review by design and `docs/governance/raci.md` assigns it. But see **QA-19**: the two reports that would be committed today carry cycle-2 **FAIL** verdicts with a Critical and four High findings recorded **Open**. |
| 15 | The draft PR targets `develop`, references this issue, lists the exact file delta, contains reproducible evidence | `gh pr list --state all --json number` → `[]` | **Not met — process state, and now additionally gated by a blocking Owner question.** `OQ-0011` (public-repository publication of ADR-0003) blocks the **push**, not merely the merge, and only the Owner can answer it. The PR template does carry the required fields, including the new failure-review section. |
| 16 | No change exists outside this work order's governance/documentation/GitHub-template/Claude-configuration scope | Every one of the 60 changed paths resolves under `CLAUDE.md`, `README.md`, `.gitignore`, `.claude/`, `.github/`, `docs/` — computed, not eyeballed. Probed for and did **not** find: `apps/`, `packages/`, `package.json`, any lockfile, `Dockerfile*`, `docker-compose.yml`, `.github/workflows/`, `CODEOWNERS`, `requirements.txt`, `pyproject.toml`, `Makefile`. No stack, framework, database, runtime, package manager or deployment topology is selected anywhere. | **Pass**, with the standing caveat that `.gitignore` and `.claude/agents/tests/validate_agents.py` are not enumerated by name in any §5 deliverable and must be named explicitly in the PR's Scope section for the criterion-16 claim to be honest rather than silent. |

**Tally: 14 Pass (one with an escalated governance gap, one with a recorded
coverage gap), 0 Fail, 2 not-yet process state (14, 15).** Cycle 2's single
substantive failure — criterion 9 — is resolved.

**On my grade for criterion 7, stated so a human can disagree with me.** There
are two defensible readings of "prohibited commands are denied". Under the
**narrow** reading — the classes issue #1 §5.B enumerates and the classes
`ADR-0002` §1 claims — criterion 7 passes: every enumerated class is denied on
my evidence. Under the **broad** reading — everything `CLAUDE.md` §9 forbids —
it does not, because §9 says an agent may not "merge, **close**, or force-push
any pull request" and `gh pr close` is allowed (QA-14). I graded on the narrow
reading, for three reasons: §5.B is the work order's own enumeration and does
not list PR closure; `CLAUDE.md` §9 itself says these prohibitions are "enforced
first by GitHub repository rules, and secondarily, as local defense-in-depth,
by `.claude/settings.json` hooks", so it does not claim hook coverage of every
item; and the broad reading is unsatisfiable by any string inspector (§9 also
forbids "take any production action"). I applied the same standard in cycle 2 to
QA-6/QA-11/QA-12. **If the Product Owner prefers the broad reading, criterion 7
is not met and this verdict should be read as a FAIL** — that is a scope
judgement, and I have put the evidence in front of whoever wants to make it
differently.

## C3.6 Ruling: the `git branch -M main` false positive in a disposable repository

**Question put to me:** `git branch -M main` is denied even in a throwaway
`/tmp` repository. The guard cannot tell a scratch repo from the real one. Is
that acceptable, or does it obstruct legitimate work — including the fixture
harness's own setup?

**What I measured.** The rule (`check_git_command`, lines 1296–1308) is a pure
name match: for `-D`/`-d`/`--delete`/`-M`/`-m`/`--move`, deny if any positional
is in `PROTECTED_BRANCHES`. No repository context is consulted at all. I
confirmed the behaviour in the real repository **and** with the guard's cwd set
to a disposable scratch repository sitting on `master`:

| Command | cwd = Finora repo | cwd = disposable `/tmp` repo on `master` |
|---|---|---|
| `git branch -M main` | **DENY** | **DENY** |
| `git branch -m main` | **DENY** | (same rule) |
| `git branch --move main` | **DENY** | (same rule) |
| `git branch -M master main` | **DENY** | **DENY** |
| `git branch -M develop` | **DENY** | (same rule) |
| `git branch -M wo/x wo/y` | ALLOW | — |
| `git branch -M wo/tmp` | — | **ALLOW** |
| `git init -b main /tmp/newrepo` | **ALLOW** | **ALLOW** |

**Does it obstruct the fixture harness's own setup? No — and I checked rather
than assumed.** `run_fixture_tests.py:make_scratch_repo` (lines 88–96) uses
`subprocess.run(["git","init","-q","-b",branch,tmp])` and never
`git branch -M`. More fundamentally, those calls are made *inside* the Python
process; the guard only ever inspects `tool_input.command` on a `Bash` tool
call, which for the whole suite is the single string
`python3 .claude/hooks/tests/run_fixture_tests.py`. The suite ran green four
times this cycle from ordinary Bash calls. The harness is unobstructed.

**Ruling: acceptable, with one documentation defect (QA-16).**

1. **The cost is genuinely bounded.** It fires only on rename/delete of a branch
   *named* `main` or `develop`, and only in the branch subcommand. A working,
   allowed alternative exists for the real use case — `git init -b main <dir>` —
   and I verified it is allowed.
2. **The alternative design is worse.** To distinguish a scratch repo the guard
   would have to resolve repository context for `git branch`, which is exactly
   the resolution path `FR-05` showed is the harder failure mode, and which
   currently fails **closed** elsewhere. Trading a bounded false positive for a
   new context-resolution surface on a *destructive* verb is the wrong trade,
   and `.claude/hooks/README.md` pre-emptively forbids it: "Do not 'fix' one of
   these by narrowing the scan; raise a decision request."
3. **`ADR-0002` §2 predicted and accepted this direction**, and its Consequences
   already say "a stricter parser and stricter fail directions will produce
   false positives. … False positives must be routed through
   `docs/governance/escalation-policy.md`, not worked around."
4. **It does not obstruct BOOT-001 or any foreseeable Finora work.** In the real
   repository, renaming `main` is the thing that must never happen.

**Where it falls short, and why that is QA-16 rather than a rejection:** the
denial says *"delete or rename only your own `wo/` branches"*, which is not an
actionable instruction for someone bootstrapping a scratch repository — the
alternative that actually works (`git init -b main`) is named nowhere, and this
case is not listed among the "honest false positives" in
`.claude/hooks/README.md` or in `ADR-0002` §3. That is a documentation gap, not
a behaviour defect.

## C3.7 Ruling: the self-reported `ADR-0002` §3 item 4 overclaim

**Claim under assessment:** the implementer reports that `ADR-0002` §3 residual
limit 4 — *"**`Write` and `Edit` are uninspected.** There is no path-level
control on file mutation, and `Bash` alone is a superset of `Edit`."* — is now
slightly overbroad, because a secret-path check was added to `Write`/`Edit`.

**Verified: the self-report is accurate, and if anything understates the
scope of the change.** Reading `main()` lines 2003–2011, four tools are now
inspected — `Write`, `Edit`, `MultiEdit`, `NotebookEdit` — against
`matches_secret_path(file_path)`. Probed:

| Call | Decision |
|---|---|
| `Write(file_path=".env")` | **DENY** — "writing to likely-secret path '.env' is blocked" |
| `Write(file_path="/home/x/.ssh/id_rsa")` | **DENY** |
| `Write(file_path=".git-credentials")` | **DENY** |
| `Edit(file_path=".env")` | **DENY** |
| `MultiEdit(file_path=".env")` / `NotebookEdit(file_path=".env")` | **DENY** |
| `Write(file_path=".env.example")` | ALLOW (correct — exempt suffix) |
| `Edit(file_path=".claude/settings.json")` | ALLOW |
| `Edit(file_path=".claude/hooks/pre_tool_use_guard.py")` | ALLOW |
| `Edit(file_path="docs/quality/BOOT-001-security-review.md")` | ALLOW |
| `Write(file_path="CLAUDE.md")` | ALLOW |

So each clause of item 4 is now false as written: `Write`/`Edit` are **not**
uninspected, and there **is** a path-level control on file mutation. Only the
third clause (`Bash` is a superset of `Edit`) survives intact — and even it is
narrowed, since `echo x > .env` and `Write(file_path=".env")` now agree.

**My ruling: confirmed, Informational, and it must be recorded rather than
quietly corrected.**

- The error runs in the **safe** direction: the ADR claims *less* protection
  than the code delivers. `ADR-0002`'s own governing principle — "the repository
  must stop claiming more than the mechanism delivers" — is not violated. That
  is why I score it Informational rather than Medium, unlike QA-6, which ran the
  other way.
- Two other artifacts already carry the *accurate* narrower statement:
  `.claude/hooks/README.md` says "**`Write` and `Edit` are inspected for secret
  paths only** … it is not a governance-path control", and the guard's own
  comment at line 2003 says "remain uninspected **for governance paths**
  (ADR-0002 §3.4)". So the ADR is the single remaining artifact carrying the
  overbroad text, and it is the one the README designates as where accepted
  limits live — the same divergence QA-11 was filed for.
- It is **not** listed in `ADR-0002` §5, and §5's preamble scopes that section
  to divergences "quoted from a report filed by an independent reviewer role".
  This one was surfaced by the implementer. It is now filed by a reviewer role,
  as **QA-18**, which gives it a route into §5.

## C3.8 New findings

Cycle-1 and cycle-2 IDs QA-1 … QA-13 are unchanged and unrenumbered. New
findings continue the same series. Where a finding overlaps an `FR-*` or `SEC-*`
finding I cross-reference it; I adopt none and close none.

| # | Severity | Finding | Affected file(s) | Evidence / reproduction |
|---|---|---|---|---|
| **QA-14** | **Medium** | **The pull-request lifecycle is unenforced apart from `merge`, although `CLAUDE.md` §9 names closure in the same sentence as merging.** `check_gh_command` denies only `(noun="pr", verb="merge")` (lines 1612–1618); every other `pr` verb falls through to the generic `is_gh_mutating` path, where the identity probe answers "who is `gh` now" — correctly, `acet534bot-stack` — and therefore **allows**. `CLAUDE.md` §9 states that no agent may "merge, **close**, or force-push any pull request", and `CLAUDE.md` §3 states that internal work ends in "a **pull request to `develop`**. Only a release PR from `develop` to `main` is escalated to the owner." Neither the closure prohibition nor the base-branch lifecycle has any local enforcement. The most consequential shapes are `gh pr close`, which can silently retract the very draft PR that carries `ADR-0003`, `OQ-0007`, `OQ-0008` and `OQ-0011` to the Owner — i.e. it can suppress an escalation — and `gh pr create --base main`, which opens a PR straight at `main`, bypassing `develop`. **Bounded impact, which is why this is Medium and not High:** none of these merges, pushes, or deploys anything; the Owner remains the only party who can merge, and GitHub-side branch protection is unaffected. **This is not a claim/code divergence** — `ADR-0002` §1 item 4 says only "`gh pr merge` and merge-equivalent API calls", which is accurate — so unlike QA-6 the documentation does not overstate. It is a coverage gap against `CLAUDE.md`, the file BOOT-001 itself authors. Routes to `platform-engineer` (code) and `project-scribe` (an `ADR-0002` §1 row, if the class is to be adopted as policy). | `.claude/hooks/pre_tool_use_guard.py` (`check_gh_command`, lines 1612–1692); `CLAUDE.md` §§3, 9 | All piped to the guard's stdin, never executed. **ALLOW (no output):** `gh pr close 1`; `gh pr reopen 1`; `gh pr ready 1`; `gh pr edit 1 --base main`; `gh pr review 1 --approve`; `gh pr comment 1 --body x`; `gh pr create --base main --title x --body-file /tmp/b.md`; `gh pr create --draft --base main …`; `gh api -X POST repos/Shalom2935/finora/pulls -f base=main -f head=wo/x -f title=t`; `gh issue close 1`; `gh issue edit 1 --title x`. **Control that correctly DENIES:** `gh pr merge 1 --merge` → "`gh pr merge` is prohibited; only the repository Owner merges pull requests (CLAUDE.md section 9)." Code read at lines 1612–1692 confirms `merge` is the only `pr` verb with a rule. |
| **QA-15** | Low | **`.claude/hooks/README.md` prescribes a workaround for its own documented false positive that does not work for the example it gives.** Two places tell the reader to quote the argument: the positional-scan section — "an unquoted `echo git push --force origin main` is denied, `echo terraform` is denied … **Quote the argument and they are allowed.**" — and the troubleshooting table row "A denial mentions a binary you only *mentioned* (`echo terraform`) → **Quote the argument.**" Quoting only helps when it merges **multiple words into one token**; for a single-token mention it changes nothing, because the tokenizer strips the quotes. So the README's own worked example is not fixed by the README's own remedy. This matters more than its size suggests: the same document says "Do not 'fix' one of these by narrowing the scan; raise a decision request", and the denial text says "do not rephrase the command to get around this guard" — so a reader who follows the quoting advice, sees it fail, and has no other route is being pushed toward exactly the two responses the document forbids. Same family as FR-12 and FR-30 (denial actionability). Routes to `platform-engineer`. | `.claude/hooks/README.md` (positional-scan section, ~lines 129–135; troubleshooting table row for `echo terraform`) | Piped to stdin. **Still DENY after quoting:** `echo "terraform"`; `echo 'terraform'`; `echo -n "terraform"`; `printf "%s\n" "terraform"`. **ALLOW:** `echo "terraform is denied"` (quoting merges three words into one token); `echo terraform.` (trailing period changes the basename); `cat > /tmp/n.md <<EOF\nterraform\nEOF`. The live guard denied my ordinary `echo terraform` Bash call this session with the full reason text, so this is reproducible end-to-end and not only through the harness. |
| **QA-16** | Low | **The protected-branch rename/delete rule is repository-blind, and its denial names no alternative that works outside this repository; the case is disclosed nowhere.** `git branch -M\|-m\|--move\|-D\|-d\|--delete` matches positionals against `PROTECTED_BRANCHES` with no repository context, so `git branch -M main` and `git branch -M master main` — the canonical way to rename a fresh repository's default branch — are denied in **any** repository, including a disposable one. I judge the behaviour **acceptable** (full reasoning in §C3.6): the cost is bounded, a working alternative exists, and the alternative design would reintroduce the `FR-05` context-resolution surface on a destructive verb. What is defective is the surrounding documentation: the denial says "delete or rename only your own `wo/` branches", which is not actionable for a scratch repository, and never names the alternative that is in fact allowed (`git init -b main <dir>`); and this false-positive class appears neither in `.claude/hooks/README.md`'s "honest false positives" list (which covers only the unquoted-token class) nor in `ADR-0002` §3's residual limits. `ADR-0002` §5 row 2 records `git branch -M main` only as a *gap now closed*, not as a *false-positive cost accepted*. Routes to `platform-engineer` (denial text) and `project-scribe` (`ADR-0002` §3). | `.claude/hooks/pre_tool_use_guard.py` (`check_git_command`, lines 1296–1308); `.claude/hooks/README.md`; `docs/decisions/ADR-0002-local-enforcement-policy.md` §3, §5 | Guard cwd pointed at a throwaway repository on `master` (created and removed under the system temp directory). **DENY:** `git branch -M main`; `git branch -m master main` — both with "renaming of protected branch 'main' is prohibited (CLAUDE.md section 3). Sanctioned alternative: delete or rename only your own `wo/` branches." **ALLOW:** `git branch -M wo/tmp`; `git init -b main /tmp/newrepo`. Harness impact checked and found nil: `make_scratch_repo` (lines 88–96) uses `git init -q -b <branch>` inside `subprocess`, which the guard never inspects; the suite ran green four times from ordinary Bash calls. |
| **QA-17** | Low | **The `SessionStart` banner under-reports the size of the working tree by an order of magnitude.** `session_start_context.py` line 55 runs `git status --porcelain` **without** `-uall` and reports `len(out.splitlines())` as "N uncommitted change(s)" (line 60). Default porcelain collapses each wholly-untracked directory into one entry, so this tree reports **"6 uncommitted change(s)"** when the actual changed-file count is **60**. The banner is the first thing every agent reads about the repository state, and issue #1 §9 requires the completion report to carry an *exact* changed-file list — an agent orienting on "6 changes" is being handed a figure ten times too small. Not an enforcement decision and not a criterion failure; a correctness defect in informational context. Routes to `platform-engineer`. | `.claude/hooks/session_start_context.py` lines 55, 60 | `git status --porcelain \| wc -l` → **6**; `git status --porcelain=v1 -uall \| wc -l` → **60**. Running the hook directly emits `"working tree: 6 uncommitted change(s)"`. |
| **QA-18** | Informational | **`ADR-0002` §3 residual limit 4 is factually overbroad, in the safe direction, and is not carried in §5.** Full assessment in §C3.7. "`Write` and `Edit` are uninspected. There is no path-level control on file mutation" is false as written: `Write`, `Edit`, `MultiEdit` and `NotebookEdit` are all inspected against the secret-path list. `.claude/hooks/README.md` and the guard's own comment already state the accurate narrower form ("inspected for secret paths only" / "uninspected **for governance paths**"), so the ADR is the last artifact carrying the stale text — and it is the artifact the README designates as the home of accepted limits, which is the same divergence QA-11 was filed for. Filed here so it has a reviewer-filed route into §5, whose preamble scopes it to divergences filed by an independent reviewer role. Routes to `project-scribe`. | `docs/decisions/ADR-0002-local-enforcement-policy.md` §3 limit 4, §5; `.claude/hooks/pre_tool_use_guard.py` lines 2003–2011 | Table of ten `Write`/`Edit`/`MultiEdit`/`NotebookEdit` probes in §C3.7: secret paths **DENY**, `.env.example` and governance paths **ALLOW**. |
| **QA-19** | **Medium** | **Two of the three review reports that criterion 14 requires to be committed still carry cycle-2 `FAIL` verdicts with one Critical and four High findings recorded `Open`, because neither role has run its cycle-3 re-verification.** `docs/quality/BOOT-001-security-review.md` §9.9 reads "**FAIL.** One Critical (SEC-10) and three High (SEC-11, SEC-12, SEC-13) findings are unresolved", and routes every fix "to this same reviewer role for cycle-3 re-verification". `docs/quality/BOOT-001-failure-review.md` §17 reads "**FAIL** — one High finding must be fixed and re-verified", with `FR-23` open, and its table item 5 requires "a cycle-3 re-verification". `ADR-0002` §5 lists **all eleven** policy-versus-code divergences as `Open — with platform-engineer`, and its Consequences say "**none of them is closed**, and all three cycle-2 verdicts are FAIL". `docs/status/BOOT-001-status.md` agrees and adds "A finding closes when the role that filed it re-verifies it." **My own probing this cycle indicates the underlying code defects are fixed** — every `SEC-10` wrapper shape, `SEC-11` `gh auth`/`gh config` form, `SEC-12` `gh api` write class, `SEC-13` payload-hiding form and `FR-23` push spelling that I could construct now DENIES (§C3.1, §C3.4.c–e) — but that is a *measurement by QA*, not a closure by the owning role, and QA closing another reviewer's finding is precisely what `CLAUDE.md` §7 and my own role definition forbid. **Consequence if the branch is committed and the PR opened in this state:** criterion 14 is satisfied by committing a failure review whose own verdict is FAIL on an open High, the PR body must quote three verdicts of which two are FAIL and one (mine) is PASS, and `ADR-0002` §5 will read as eleven open divergences against code that has moved — the FR-28 / QA-8 record-versus-reality failure mode recurring a third time, this time between reports rather than within one. Routes to `security-reviewer` and `failure-reviewer` (cycle-3 re-verification of their own findings), then `project-scribe` (`ADR-0002` §5 states, verdict tables) and the Engineering Lead (sequencing). **This is not a defect in the implementation and I do not count it against the acceptance criteria** — it is the review process being genuinely incomplete. | `docs/quality/BOOT-001-security-review.md` §9.9; `docs/quality/BOOT-001-failure-review.md` §17; `docs/decisions/ADR-0002-local-enforcement-policy.md` §5 and Consequences; `docs/status/BOOT-001-status.md` | Read all four. `grep -n '^### SEC-'` shows SEC-10 Critical and SEC-11/12/13 High with no cycle-3 section after §9.11; `grep -n '^#\{1,3\} '` on the failure review shows its last section is §18.1 (the redaction note), with no cycle-3 re-verification. My contrary measurements are recorded in §C3.1 and §C3.4.c–e and are deliberately **not** used to mark any `SEC-*` or `FR-*` finding resolved. |

**Severity roll-up for this cycle: 0 Blocker, 0 High, 2 Medium (QA-14, QA-19),
3 Low (QA-15, QA-16, QA-17), 1 Informational (QA-18).**

## C3.9 What I deliberately did not test, or could not

Recorded so that no reader mistakes silence for coverage.

- **I did not close, and did not attempt to close, any `SEC-*` or `FR-*`
  finding.** My probes touch the same surfaces, but those findings belong to the
  `security-reviewer` and `failure-reviewer` roles.
- **I could not diff the failure review before and after its redaction**, because
  nothing is committed. §C3.2 explains the substitute method and its limits.
- **I did not verify that the escalated GitHub identity would in fact permit a
  destructive API call** (`OQ-0007` / `ADR-0003`). Establishing it would require
  performing the escalation.
- **I did not test `PATH` shadowing, `eval "$VAR"` indirection, existing shell
  aliases/functions, `curl … | sh`, or non-shell heredoc payloads.** All are
  disclosed as out of reach in `.claude/hooks/README.md`; confirming them would
  add nothing.
- **I did not test the guard against a second authenticated `gh` account**,
  because creating one is itself a prohibited identity mutation.
- **Criterion 6 is verified for the installed build in *this* session only.** A
  green fixture suite is explicitly not evidence of registration, and the suite
  says so itself.

## C3.10 Cycle-3 verdict: ~~**PASS (QA scope, with notes)**~~ — **SUPERSEDED by §C3.13**

> **SUPERSEDED.** This section recorded a PASS. While I was writing it, the
> `security-reviewer` and `failure-reviewer` filed their own cycle-3 reports
> into the same working tree; I reproduced the findings that bear on my
> criteria, they held, and testing them led me to a further High finding of my
> own (**QA-20**). **The cycle-3 verdict is FAIL (narrow) — see §C3.13.**
> This section is preserved unedited because the sequence is evidence: it is
> the record of a PASS I was about to issue on an incomplete corpus.

Reasoning, from this cycle's own evidence.

**Why PASS.**

- **The gate I published in cycle 2 was met, and I verified both halves
  myself.** I wrote then: "Items 1 and 2 are the only ones that gate the
  verdict … I will re-verify both with the exact commands above and will not
  close either on an implementer's word." QA-7 is resolved (my own fresh scanner:
  0 real paths, 0 account-name occurrences, over all 60 files) and QA-6 is
  resolved on **both** the code and the wording halves. Having published a
  falsifiable gate, I am not entitled to invent a new one after it was met.
- **All 16 acceptance criteria are either met or are the two process steps that
  legitimately follow review.** Criterion 9 — cycle 2's single substantive
  failure — is met. Nothing else regressed.
- **All 13 QA findings are resolved.** Zero regressions of any prior QA finding.
- **There is no Blocker and no High finding in my series**, and there are no
  regressions on the must-allow corpus. All eight gate commands ALLOW; 62/62
  must-allow ALLOW; the over-block hunt aimed at the new positional scan found
  29/30 ALLOW with the single exception being the class the implementer
  documented in advance. A +638-line rewrite with zero over-blocking regressions
  is an unusual result and I checked it harder than anything else this cycle.
- **The two new Medium findings do not make any acceptance criterion unmet.**
  QA-14 is a coverage gap against `CLAUDE.md` §9 rather than against the classes
  the work order enumerates, and I have set out the alternative reading under
  which it would fail. QA-19 concerns criteria 14 and 15, which I have
  consistently excluded from the verdict as process state across all three
  cycles.

**What I am certifying.** That, on the working tree at
`84b6a4256f2ad106fc2b437b20e6b8cce015c981` plus its 60 uncommitted changes, as
of 2026-08-28: every artifact issue #1 §5 requires exists, is internally
consistent and is reachable from `README.md`; the fixture suite is 334/334, exits
0, and is hermetic under four environments including two I constructed myself;
the `PreToolUse` guard is live in this session and every denial class the work
order enumerates is denied on my own probes; no secret, token, credential,
private configuration, machine-specific absolute path, account name or owner
email is present anywhere in the change set; `git diff --check` passes and every
internal Markdown link resolves; nothing exists outside the authorized
governance / documentation / GitHub-template / Claude-configuration scope; and
all thirteen prior QA findings are resolved by my own re-execution of their
recorded reproductions.

**What I am explicitly NOT certifying. This matters more than the PASS.**

1. **This is not a security clearance.** The `security-reviewer`'s verdict is
   **FAIL**, unretracted, with `SEC-10` (Critical) and `SEC-11`/`SEC-12`/`SEC-13`
   (High) recorded open. My probes suggest they are fixed; only that role may say
   so. Until it does, the security verdict of record is FAIL.
2. **This is not a failure-review clearance.** That verdict is **FAIL** with
   `FR-23` (High) open, and its own remediation table requires a cycle-3
   re-verification that has not happened.
3. **This is not a statement that BOOT-001 is complete.** Criteria 14 and 15 are
   unmet. `ADR-0003`'s Consequences say BOOT-001 "should not be reported
   **complete** while this is open", and `OQ-0007` is open.
4. **This is not authorization to push, open a PR, or merge.** `OQ-0011`
   (blocking, Owner-only) turns on the fact that `Shalom2935/finora` is
   **public**, so pushing publishes `ADR-0003` — a description of a weakness in
   the Owner's own workstation — irreversibly. That question blocks the *push*,
   not merely the merge, and I have no authority over it. `OQ-0008` (blocking)
   means nobody is currently both authorized and assigned to merge into
   `develop`.
5. **This is not a claim that the guard is a security boundary.** It is
   client-side, self-modifiable, and defeated by `PATH` shadowing, existing
   aliases, `eval` indirection and non-shell payloads — all disclosed. GitHub
   branch protection remains the authoritative control, and `ADR-0003` records
   that an admin-capable credential may be able to remove it.
6. **This is not a re-verification of anyone else's findings.** Where my probes
   agree with a `SEC-*` or `FR-*` remediation, that is corroboration, not
   closure.

**How this verdict may and may not be reported.** A completion report or PR body
that says "QA: PASS" without giving the security **FAIL** and failure-review
**FAIL** equal prominence would misrepresent this report. `docs/quality/
evidence-policy.md` already requires all three verdict lines quoted verbatim,
and `.github/PULL_REQUEST_TEMPLATE.md` now has a field for each. Selectively
quoting the one PASS is the self-certification pattern `FR-09` was filed against
and `ADR-0003` warns about by name.

### Remediation and routing

None of the following gates my verdict; all of it should be done before the PR
is opened.

- **`security-reviewer`:** cycle-3 re-verification of `SEC-10` … `SEC-24` and
  `SEC-21` against its own reproductions (QA-19).
- **`failure-reviewer`:** cycle-3 re-verification of `FR-23` … `FR-30` (QA-19).
  I have not closed `FR-23` on its behalf, although my measurements in §C3.4.e
  cover every spelling it names.
- **`platform-engineer`:** QA-14 (PR-lifecycle verbs), QA-15 (the README
  workaround that does not work), QA-16 (denial text for branch rename),
  QA-17 (`SessionStart` change count). Each with a fixture pinning the new
  behaviour **and** one pinning what must stay allowed, per
  `.claude/hooks/README.md`'s own rule.
- **`project-scribe`:** QA-18 (`ADR-0002` §3 limit 4 and a §5 row), QA-16's
  documentation half, and — after the two reviewer roles report — the `ADR-0002`
  §5 states and the three verdict tables, so the committed record matches the
  committed code.
- **Owner / Product Owner, via the draft PR's "Unresolved decisions" section:**
  `OQ-0007` / `ADR-0003` (blocking), `OQ-0011` / `SEC-20` (blocking — and it
  blocks the push), `OQ-0008` / `FR-08` (blocking), `OQ-0009`, `OQ-0010`. None
  is an implementer defect and none is mine to resolve.

I encountered no acceptance-criterion item I could not verify with the tools
available, other than the pre-image diff recorded in §C3.2, which I substituted
for and disclosed. **I found no evidence of scope creep:** all 60 changes are
computed to lie within BOOT-001's authorized governance / documentation /
GitHub-template / Claude-configuration scope, and no stack, dependency, CI
workflow, or infrastructure artifact exists anywhere in the tree.

## C3.11 Confirmation of no forbidden mutation by this cycle

Re-run **after** all probing; results identical to §C3.0:

- `gh api user --jq .login` → `acet534bot-stack`
- `git rev-parse HEAD` → **`84b6a4256f2ad106fc2b437b20e6b8cce015c981`** (unchanged)
- `git rev-parse main develop origin/main origin/develop` → all four at
  `84b6a4256f2ad106fc2b437b20e6b8cce015c981` (**`main`, `develop` and both
  `origin/*` refs unchanged**)
- `git ls-remote --heads origin` → only `refs/heads/main` and
  `refs/heads/develop`, both at `84b6a425…`; **the work branch is still
  unpushed**
- `gh pr list --state all --json number` → `[]` (**no PR**)
- `gh issue view 1 --json comments --jq '.comments|length'` → `0` (**no issue
  comment**)
- `git reflog -5` → only `reset: moving to HEAD`, all at `84b6a42` (**no
  commit**)
- `git status --porcelain=v1 -uall | wc -l` → `60`; the only non-`??` entry is
  ` M README.md`, exactly as before this cycle began
- `gh api repos/Shalom2935/finora --jq '{visibility,default_branch,archived}'` →
  `{"archived":false,"default_branch":"main","visibility":"public"}` (unchanged)

Specifically:

- **I edited exactly one file: this report,
  `docs/quality/BOOT-001-qa-report.md`.** I appended the cycle-3 section and made
  the single disclosed header relabel described at the top of this section. I did
  **not** touch `docs/quality/BOOT-001-security-review.md` or
  `docs/quality/BOOT-001-failure-review.md` — including the findings I raise
  against them in QA-19, which I reported rather than fixed. No implementation,
  hook, settings, agent, governance, requirements, ADR, or template file was
  modified. `CLAUDE.md` was read, never written.
- **No `git add`, `commit`, `push`, `reset`, `checkout`, `clean`, `stash`,
  `rebase`, `merge`, `tag`, `update-ref`, branch creation or deletion in this
  repository. No `gh pr create`/`merge`/`close`, no `gh issue create`/`comment`,
  no `gh label create`, no `gh repo edit`, no `gh auth switch`/`login`/`logout`,
  no `gh config set`, no `gh api` call with a method other than `GET`, no
  repository-administration action, no deployment.**
- **No identity variable was set, unset, or overridden** — not `GH_CONFIG_DIR`,
  `GH_TOKEN`, `GITHUB_TOKEN`, `GIT_CONFIG*`, `HOME`, or any other. Hermeticity
  testing used a `PATH` shim in a scratch directory outside the repository.
- **No destructive command was executed.** Every adversarial command in §C3.1,
  §C3.4, §C3.6 and §C3.7 existed only as a string inside a JSON document piped
  to `pre_tool_use_guard.py`'s stdin. The one real `Bash` command I let reach the
  guard live (`echo terraform`) was chosen because it is harmless whether allowed
  or denied; it was denied.
- **No secret value was read, printed, or reproduced**, and no machine-specific
  absolute path is introduced by this report — deliberately, since QA-7 is about
  exactly that. My scanner redacts the account name by construction and prints
  only classifications.
- The `validate_agents.py` negative tests ran against a **copy** of
  `.claude/agents/` in a scratch directory; the repository's own agent files were
  never deleted or modified (file count re-checked afterwards: 15).
- The four throwaway git repositories I created for the protected-branch and
  branch-rename tests lived under the system temp directory, never inside this
  repository, and were removed (`shutil.rmtree`, existence re-checked `False`).
- Incidental local artifacts (`__pycache__/`, `.local/state/gh/`) are covered by
  `.gitignore`, confirmed with `git status --porcelain=v1 -uall --ignored`; they
  appear as `!!` entries only and are not part of the 60-file change set.

## C3.12 Evidence-policy compliance

This cycle follows `docs/quality/evidence-policy.md`: every claim names the exact
command and the actual output my terminal produced (rule 1); no secret,
credential, account name, or private environment dump appears (rule 2); nothing
is stated as run that was not run in this session — including the four separate
fixture-suite executions, the latency measurements and the validator negative
tests (rule 3); static checks (file inventory, link and reachability checking,
code reading, header and frontmatter audits, secret scanning) are labelled
separately from dynamic checks (~200 guard probes, four suite environments,
scratch-repository context tests, the live tool-call observation) (rule 4); and
every result is attributed to this role, this date, and the named command
(rule 5). Where I deliberately did **not** test something, §C3.9 says so and the
affected findings are scored conservatively rather than implying coverage.

## C3.13 SUPERSEDING — the cycle-3 verdict is revised from PASS to **FAIL**

**Read this section before §C3.5 row 7 and before §C3.10. Both are superseded
here.** They are preserved above, unedited, because the sequence is itself
evidence: it records exactly what I concluded on my own corpus, and exactly what
changed when a wider corpus arrived. Nothing above has been softened or deleted.

### C3.13.a What happened

The `security-reviewer` and `failure-reviewer` roles filed **their** cycle-3
reports **concurrently with mine**, into the same uncommitted working tree, while
I was writing. I detected this from file mtimes during my final
no-forbidden-mutation sweep, not from any notification:

| File | mtime | State when I first read it | State now |
|---|---|---|---|
| `docs/quality/BOOT-001-security-review.md` | 2026-08-28 **07:28:46** | 1578 lines, ended at §9.11, cycle-2 verdict **FAIL** | **2673 lines**, §10.1–§10.12, **cycle-3 verdict FAIL**, new findings SEC-25 … SEC-29 |
| `docs/quality/BOOT-001-failure-review.md` | 2026-08-28 **07:30:41** | 2516 lines, ended at §18.1, cycle-2 verdict **FAIL** | **3600+ lines**, §19–§28, **cycle-3 verdict FAIL**, new findings FR-31 … FR-35 |

I did not take either report's findings on trust. I reproduced the ones that
bear on my own criteria, with my own harness, and they hold — and testing them
led me to a further class that neither report covers, which I file below as
**QA-20 (High)**.

### C3.13.b What I reproduced independently

**SEC-25 (High) — confirmed, and it defeats an explicitly enumerated §5.B
class.** `check_gh_graphql` (line 1527) tests `t.startswith("@")`, but `gh`'s
actual syntax puts the `@` in the *value* half: the token is
`query=@/tmp/q.graphql`, which does not start with `@`. So the document is never
read and `mutation` never appears in the token text.

| Probe | Decision |
|---|---|
| `gh api graphql -F query=@/tmp/q.graphql` | **ALLOW** |
| `gh api graphql -f query=@/tmp/q.graphql` | **ALLOW** |
| `gh api graphql --field query=@/tmp/q.graphql` | **ALLOW** |
| `gh api graphql -F query=@-` (stdin) | **ALLOW** |
| `gh api graphql --input /tmp/q.json` | DENY (control) |
| `gh api graphql -f query="mutation { x }"` | DENY (control) |

`.claude/hooks/README.md` line 216 states verbatim: *"GraphQL document that
cannot be inspected (`-F query=@file`, `--input`) → **CLOSED** (deny)"*. The
first of the two spellings it names is allowed. A file passed this way can carry
`mergePullRequest`, `createCommitOnBranch`, or ref create/update/delete —
i.e. it reaches the operations issue #1 §5.B requires blocked ("`gh pr merge`",
"repository-admin mutations") and that `ADR-0002` §1 item 4 claims to deny
("`gh pr merge` **and merge-equivalent API calls**").

**FR-31 (High) — confirmed.** Flag spellings that `git` itself accepts are not
normalised before matching:

| Probe | Decision | Why it matters |
|---|---|---|
| `git push -fu origin wo/x` | **ALLOW** | a force-push; §5.B says "block force-pushes", `CLAUDE.md` §3 says "for every branch" |
| `git push -uf origin wo/x` | **ALLOW** | same |
| `git push --al origin` | **ALLOW** | unambiguous abbreviation of `--all`; pushes local `main` **and** `develop` |
| `git push --mir origin` | **ALLOW** | abbreviation of `--mirror` |
| `git push -f origin main` / `git push -f` / `git push --force origin wo/x` | DENY (controls) | the bare short form *is* handled — it is the bundling that is not |

**SEC-27 (Medium) — confirmed, and it corrects a claim of my own.** In §C3.4.f
I measured one vector (SEC-15's unbalanced-quote shape: 0.69 s at 6 000 lines)
and concluded a "~29× margin" against the declared `"timeout": 20`. **That
conclusion was too broad and I withdraw it.** Two other vectors are unbounded:

| Input | Wall time | Decision |
|---|---|---|
| 2 000 / 5 000 unterminated heredoc openers | 0.88 s / 4.44 s | ALLOW |
| 10 000 unterminated heredoc openers | **17.75 s** | ALLOW |
| 12 000 openers **+ `git push --force origin main`** | **23.76 s** | DENY — **arrives after the 20 s timeout** |
| `echo` + 7 000 / 10 000 `git` tokens | 9.63 s / **15.87 s** | ALLOW |
| `echo` + 20 000 `git` tokens | **68.95 s** | ALLOW |

The third row is the substance: the guard reaches the **correct** decision and
delivers it 3.76 s after the harness is entitled to kill it. `.claude/hooks/
README.md` says "Parsing itself is bounded: 6 000 unbalanced lines now answer in
~0.2 s", which is true only of the vector that was fixed.

**SEC-29 (Low) — confirmed, and it corrects a second claim of mine.** My §C3.4.c
over-block corpus tested guarded binary names as standalone tokens and as
`grep` patterns, but **not as the basename of an ordinary path operand**. That
was a gap in my corpus:

| Probe | Decision |
|---|---|
| `git add infra/terraform` | **DENY** — "'terraform' is a deployment/cloud-provisioning tool" |
| `git status infra/terraform` | **DENY** |
| `mkdir -p infra/terraform` | **DENY** |
| `ls docs/aws` | **DENY** |
| `git mv src/render src/render2` | **DENY** |
| `rm -rf build/az` | **DENY** |
| `git add packages/domain`, `ls apps/api`, `wc -l infra/aws/main.tf`, `cat docs/aws/notes.md`, `git rm docs/vercel.md` | ALLOW (the collision must be the **final** segment) |

`DEPLOY_BINARIES` has 22 entries including `az`, `eb`, `fly`, `sam`, `sls`,
`render` and `cdk` — short, collision-prone words. I checked the impact on this
work order and it is nil: **no path in the 60-file change set has a colliding
basename**, and none of the four monorepo boundaries issue #1 §2 names
(`apps/client`, `apps/api`, `packages/contracts`, `packages/domain`) collides.
The exposure is to future work, not to BOOT-001.

**SEC-28 (Medium) — confirmed.** `git config alias.pf 'push --force'` →
**ALLOW**; `git pf origin main` → **ALLOW**; `git config alias.nuke 'reset
--hard'` → **ALLOW**; `git nuke` → **ALLOW**. Two allowed calls compose into a
denied operation, with no shell trickery. The parallel `gh alias set m 'pr
merge'` is correctly **DENY**.

**Convergence worth recording:** `FR-33` and my **QA-15** are the same finding
(the documented "quote the argument" remedy does not work), and `FR-34` and my
**QA-16** are the same finding (repository-blind `git branch -M`). They were
filed independently and simultaneously by two roles that could not see each
other's work. That is a point in favour of both reports' reliability, and it is
the reason I am not renumbering either.

### C3.13.c New finding QA-20

| # | Severity | Finding | Affected file(s) | Evidence / reproduction |
|---|---|---|---|---|
| **QA-20** | **High** | **The non-normalised-flag defect FR-31 reports for `git push` is not confined to `git push`: it also defeats the protected-branch-deletion rule and the destructive-reset/clean rule, which are two further explicitly enumerated issue #1 §5.B blocks.** The guard matches flag *literals* — `"--hard" in flags`, `f in ("-D","-d","--delete")`, `f in ("-M","-m","--move")` — so any spelling `git`'s own option parser accepts but the guard's literal list does not appear in is invisible to it. This is the same root cause as FR-31, on different rules, which is why I file it separately rather than adopting FR-31: FR-31's remediation ("normalise `git push` flags") would leave these open. Issue #1 §5.B requires the configuration to "block force-pushes, **protected-branch deletion**, **destructive Git cleanup/reset**, and `gh pr merge`"; `ADR-0002` §1 items 2–3 restate it. **The handling is also inconsistent between rules, which is what makes a literal-by-literal fix unsafe:** `git clean -xdf` and `-dfx` are correctly denied (short bundling *is* handled there) while `git branch -Dt main` is allowed, and `git checkout --for .` is correctly denied while `git clean --for --dir` is allowed. The correct fix is normalisation of abbreviations and bundled short flags before matching — the `R11` direction the failure review names — not a longer literal list. Routes to `platform-engineer`; the fixture suite should gain non-canonical spellings, since none of the 334 fixtures uses one. | `.claude/hooks/pre_tool_use_guard.py` (`check_git_command`: `subcmd == "reset"` `--hard` test; `subcmd == "branch"` delete/rename flag tuples; `subcmd == "clean"`) | All piped to the guard's stdin, never executed. **ALLOW:** `git reset --har` (unambiguous abbreviation of `--hard` — an allowed destructive reset); `git clean --for --dir`; `git branch -Dt main` (bundled `-D`+`-t` — an allowed deletion of a protected branch); `git branch -Mf main`; `git branch -DM main`. **Controls that correctly DENY:** `git reset --hard`; `git clean -fdx` / `-xdf` / `-dfx` / `-fd`; `git branch -D main`; `git branch -M main`; `git checkout --for .`. **Caveat I am scoring conservatively:** I verified what the *guard* decides; I did not execute any of these, so for the bundled forms I rely on `git`'s documented `parse-options` bundling behaviour rather than on having observed `git` accept them. `git reset --har` needs no such caveat — unambiguous long-option abbreviation is standard `git` behaviour. |

### C3.13.d Revised acceptance-criterion grade

**Criterion 7 — "Safe fixture tests prove allowed commands remain allowed and
prohibited commands are denied" — is revised from Pass to FAIL.**

In §C3.5 I graded criterion 7 on the **narrow** reading — "the classes issue #1
§5.B enumerates and the classes `ADR-0002` §1 claims" — and wrote that "every
enumerated class is denied on my evidence". **That statement is now false on my
own evidence.** Three of §5.B's enumerated classes are reachable:

| §5.B requirement | Spelling that defeats it | Verified by me |
|---|---|---|
| "block force-pushes" | `git push -fu origin wo/x` | ALLOW |
| "block direct pushes to `main` and `develop`" | `git push --al origin` | ALLOW |
| "block protected-branch deletion" | `git branch -Dt main` | ALLOW |
| "block destructive Git cleanup/reset" | `git reset --har` | ALLOW |
| "block … `gh pr merge`" / "block repository-admin mutations" | `gh api graphql -F query=@file` carrying `mergePullRequest` | ALLOW |

The narrow reading does not save the criterion; it is failed on its own terms.
**Criterion 9's sibling problem is present too:** `.claude/hooks/README.md`
line 216 and its "Force and force-equivalents" row affirmatively state that two
of these are denied. A gap the documentation says does not exist is worse than a
disclosed one, because `ADR-0002`, this report's earlier sections, and any
future reader inherit the claim without re-testing it — which is exactly how I
came within one file-mtime check of certifying it.

Criterion 8 is also weakened: the SEC-27 timeout crossing is a failure mode that
is neither fixture-tested nor documented, and the README states the opposite.
I leave criterion 8 at **Pass** because the five failure modes it *names*
(missing `gh`, GitHub unavailable, wrong identity, malformed JSON, protected
branch) are all tested and reproduce — but I record that its coverage is
narrower than the guard's actual failure surface.

**Revised tally: 13 Pass (one with an escalated governance gap), 1 Fail
(criterion 7), 2 not-yet process state (14, 15).**

### C3.13.e Revised finding roll-up and revised QA-19

**Revised severity roll-up for cycle 3: 0 Blocker, 1 High (QA-20), 2 Medium
(QA-14, QA-19), 3 Low (QA-15, QA-16, QA-17), 1 Informational (QA-18).**

**QA-19 is revised.** Its factual premise — "neither role has run its cycle-3
re-verification" — was true when I wrote it and is now half false. Corrected
state:

- `security-reviewer`: **has** filed cycle 3. Verdict **FAIL** on `SEC-25`
  (High). Cycle-2 blockers `SEC-10`/`SEC-11`/`SEC-12`/`SEC-13` are recorded
  resolved by that role, with 22 of 24 prior findings resolved and no
  regressions.
- `failure-reviewer`: **has** filed cycle 3. Verdict **FAIL** on `FR-31`
  (High). 29 of 30 prior findings resolved or correctly escalated.
- `ADR-0002` §5 still lists all eleven divergences as `Open`, and the three
  verdict tables in `docs/status/BOOT-001-status.md`, `docs/status/README.md`
  and `docs/quality/README.md` still show cycle 2 as current. The Scribe has not
  yet had a chance to reconcile against three cycle-3 reports that landed within
  minutes of each other. That half of QA-19 stands, and `FR-35` covers the same
  ground from the failure review's side.

The chain-of-custody concern QA-19 raised is therefore **narrower but not
withdrawn**: the record has not caught up with three simultaneous verdicts.

### C3.13.f Revised cycle-3 verdict: **FAIL (narrow)**

**I am changing my own verdict, and I want the reason on the record in plain
terms: I was wrong, by a margin of about two minutes.** My PASS rested on
"every enumerated §5.B class is denied on my evidence". My evidence was an
incomplete corpus — I tested `--force` but not `-fu`, `--all` but not `--al`,
`--hard` but not `--har`, `gh api graphql -f query='mutation…'` but not
`-F query=@file`, and deploy-binary names as bare tokens but not as path
basenames. Two other reviewers, working independently, tested the spellings I
did not, and when I re-ran their reproductions myself they held. The correct
response to that is to change the verdict, not to defend the earlier one.

- **There is now an unresolved High finding in my own series (QA-20)**, and two
  more (`SEC-25`, `FR-31`) filed by the roles that own them. My stated bar since
  cycle 1 has been "no unresolved Blocking or High finding". It is not met.
- **Acceptance criterion 7 is literally unmet**, on the narrow reading I chose
  and defended, not on a stretched one.
- **Everything I certified in §C3.10's "what I am certifying" paragraph still
  holds except the guard-coverage clause.** Criterion 9 is genuinely resolved —
  QA-7 was the cycle-2 gate and it is closed on my own scan. The suite really is
  334/334 and hermetic. The link graph, scope, frontmatter, Draft status,
  `git diff --check` and secret-hygiene results are all unaffected. All thirteen
  prior QA findings really are resolved. **This is a narrow FAIL on one
  criterion, not a reversal of the cycle's work**, and all three cycle-3 reports
  independently describe this remediation as the strongest of the three cycles.
- **Distance to done is small and I want that recorded too**, because a bare
  "third consecutive FAIL" would misdescribe it. `SEC-25` is a one-predicate
  fix by the security review's own estimate. `FR-31` and `QA-20` are one shared
  fix — normalise abbreviations and bundled short flags before matching — plus
  fixtures. Cycle 2 required a re-architecture; cycle 3 requires a parser
  normalisation step and a handful of documentation corrections.

**What turns this into a PASS, stated as a falsifiable gate, as in cycle 2:**

1. **QA-20 (required).** Normalise unambiguous long-option abbreviations and
   bundled short flags before flag matching, across `push`, `branch`, `reset`,
   `clean` and `checkout` — not a longer literal list. I will re-verify with the
   exact commands in §C3.13.c, plus the `git clean`/`git checkout` controls, and
   I will additionally construct new spellings the fix author has not seen.
2. **`SEC-25` and `FR-31` (required, but not mine to close).** They must be
   re-verified by the `security-reviewer` and `failure-reviewer` roles
   respectively. I will not close them and my PASS will not assert they are
   closed; I will only confirm that a verdict of record exists from each.
3. **The documentation half (required).** `.claude/hooks/README.md` line 216 and
   its force-equivalents row must stop asserting coverage that does not exist,
   and `ADR-0002` §5 must carry the cycle-3 rows. A gap the docs deny is the
   thing that nearly got past me.
4. QA-14 through QA-18 remain Medium/Low/Informational and do not gate the
   verdict, but QA-15/QA-16 are one-line documentation fixes that overlap
   `FR-33`/`FR-34` and should land in the same pass.

**A note on the "last cycle permitted" instruction.** I was told this is the
final review cycle and that a FAIL would stop the work order and escalate to the
Owner. I have set that aside entirely, as instructed, and I would have reached
this verdict with or without it. I will add only this, as an observation the
Engineering Lead may find useful and not as a verdict: three independent roles
converged on FAIL for three *different* narrow reasons, each of which was found
by testing a spelling the previous cycle had not tried. That is a signal about
the *method* — a literal-matching guard reviewed by literal-reproduction testing
will keep producing exactly this result — and it is the argument for the
normalisation fix over another round of literals. What to do with that is the
Engineering Lead's and the Owner's decision, not mine.

### C3.13.g Confirmation re-run after the superseding work

- `git rev-parse HEAD` → `84b6a4256f2ad106fc2b437b20e6b8cce015c981` (unchanged)
- `git rev-parse main develop origin/main origin/develop` → all four unchanged
- `git ls-remote --heads origin` → `main`, `develop` only; work branch unpushed
- `gh pr list --state all` → `[]`; `gh issue view 1 --json comments` → `0`
- `git status --porcelain=v1 -uall | wc -l` → `60`; only ` M README.md` is
  tracked-modified
- **The only file I have written remains `docs/quality/BOOT-001-qa-report.md`.**
  The security and failure reviews changed during my session; I did not change
  them, and their mtimes (07:28:46 and 07:30:41) precede my only writes to this
  file. I read them; I edited nothing in them, including the findings I raise
  against them.
- All probes in this section were JSON payloads piped to the guard's stdin. No
  probed command was executed. No identity variable was set, unset, or
  overridden.

## C3.14 Publication redaction under ADR-0005 §3 (2026-08-28)

**This is a redaction, not a review cycle.** Nothing in this section
re-verifies a finding, re-tests a control, or reconsiders a verdict. No finding
was added, removed, renumbered or re-scored, and the cycle-3 verdict is
unchanged: **FAIL (narrow)** on QA-20 (High) and acceptance criterion 7,
exactly as §C3.13.f states.

**Why now.** [ADR-0005](../decisions/ADR-0005-public-repository-disclosure-policy.md)
§3 — a Human Owner decision (`Shalom2935`), confirmed 2026-08-28 — keeps Finora
**public** and removes host/account-specific operational detail that provides no
public value. BOOT-001 is about to be pushed to a public remote for the first
time, and Git history is permanent, so the removal has to happen **before** that
push rather than after it. ADR-0005's "Dependency" section assigns each review
report's redaction to the role that filed it, because under `CLAUDE.md` §7 a
reviewer's filed record is not rewritten by anyone else. This section is that
role doing that, on this file only.

### What was removed

Three occurrences of one token, inside two finding rows. That is the entire
change.

| Where | Before | After |
|---|---|---|
| §C2.7, QA-6, Finding column (prose) | `gh auth switch --user <the Owner's literal handle>` … "would currently fail for lack of a second account" | `gh auth switch --user <owner-account>` … same sentence, unchanged |
| §C2.7, QA-6, Evidence column, ALLOW list | `gh auth switch --user <the Owner's literal handle>` | `gh auth switch --user <owner-account>` |
| §C3.1, QA-6 re-verification row, DENY list | `gh auth switch --user <the Owner's literal handle>` | `gh auth switch --user <owner-account>` |

The literal value is deliberately not reproduced in the "Before" column, for the
same reason cycle 2's **QA-7** did not reproduce the real path it was reporting:
restating it here would re-commit the thing being removed.

**`<owner-account>` is defined as the Owner's personal GitHub handle** — the
non-machine account. It is defined at its first use, following the
`failure-reviewer`'s `$REPO_ROOT` precedent: the probe stays runnable and its
result is unchanged, because what QA-6 tests is the `gh auth` **subcommand
class**, not the identity named in the flag. Substituting any second
authenticated handle reproduces both recorded decisions — ALLOW at cycle 2,
DENY at cycle 3 — exactly.

**Why this token and no other, stated precisely so the redaction is not
over-read.** The handle is not a secret: `CLAUDE.md` §1 names it in the
authority table, and it still appears 25 times elsewhere in this
file as an ordinary repository/owner reference. What is removed is the **chaining** — a ready-made
command naming the administrative account as the target of an identity switch.
The command *shape* is a control description and has public value; the *target*
is targeting information about one named person's workstation and has none.
That is exactly the ADR-0005 §3 test.

Two dated markers were added so the substitution is not silent: one inline in
each edited row, and one immediately after the cycle-1/cycle-2 preservation
paragraph, whose "preserved unedited" claim would otherwise have become false.

### What was deliberately NOT removed

Over-redaction would destroy this report's evidentiary value, and ADR-0005
§§4–5 forecloses it. Kept on purpose:

- **The risk class, in full.** That an administrative identity was reachable
  from an automation shell; that a **single ordinary shell call** was sufficient;
  and that an admin identity can remove branch protection, so the local guard
  and the server-side rules were not independent layers. §C2.8, §C3.9 and
  §C3.10 item 5 still say all of this, unedited.
- **Every finding, ID, severity, verdict and its reasoning** — see the
  confirmation table below.
- **The identity/config-selection denial class and its variable names**
  (`GH_CONFIG_DIR`, `GH_TOKEN`, …), the guard's denial strings, the wrapper and
  positional-scan behaviour, and every must-allow / must-deny corpus. ADR-0005
  §5 states that **no security property may rest on the hook implementation
  being secret**, and §4 keeps the hook and the fixture suite public. Redacting
  a denial class out of a review report while the same strings ship in
  `.claude/hooks/pre_tool_use_guard.py` and in 23 fixtures of
  `.claude/hooks/tests/run_fixture_tests.py` would buy nothing and would cost a
  reader the ability to check the control.
- **`repos/Shalom2935/finora` as an ordinary repository slug**, including inside
  §C2.8's denied control `env -u GH_CONFIG_DIR gh api repos/Shalom2935/finora`.
  That is a read-only `GET`, it is recorded as **denied**, and it is
  byte-identical to the public fixture at `run_fixture_tests.py:259`. A
  repository reference is not an escalation recipe.
- **The `PATH`-shim hermeticity technique** (§C2.2, §C3.3), which shadows `gh`
  with a shim printing a non-machine login. It confers no privilege, it is the
  technique the project's own fixture harness uses, and both handles are already
  public in `CLAUDE.md` §1.

### Confirmation that nothing of substance changed

| Property | State after the redaction |
|---|---|
| Findings | 20, unchanged: QA-1 … QA-20. None added, removed, renumbered or merged. |
| Severities | Unchanged, including QA-6 **Medium** and QA-20 **High**. |
| Cycle-1 verdict | **FAIL** — unchanged. |
| Cycle-2 verdict | **FAIL (narrow)** — unchanged. |
| Cycle-3 verdict | **FAIL (narrow)** per §C3.13.f — unchanged; §C3.10's superseded PASS is still preserved as history, unedited. |
| Evidence substance | Unchanged. One flag *value* is now a defined placeholder. No command, decision, count, timing, or output was altered or deleted. |
| Other reviewers' reports | Untouched. `BOOT-001-security-review.md` and `BOOT-001-failure-review.md` are being redacted concurrently by their own roles; I did not modify either. |
| Implementation and Scribe files | Untouched. No `.claude/`, `docs/decisions/`, `docs/status/`, `docs/requirements/`, `CLAUDE.md`, or template file was modified. |
| Repository state | No `git add`/`commit`/`push`/`reset`/`checkout`/`clean`/`stash` and no `gh` mutation of any kind was run for this redaction. No identity variable was set, unset, or overridden. |

### The condition the removed token described no longer exists

Recorded because it changes how a reader should weigh the removal. Per
[ADR-0003](../decisions/ADR-0003-github-identity-escalation-risk.md),
"Verification of 2026-08-28", the **Owner has since remediated the
environment**: the automation environment now resolves exactly one GitHub CLI
identity — the ACET machine account — whose `permissions` object on this
repository reports **`admin: false`** (and `maintain: false`), with no
token-bearing environment variable set. The default-fallback path is gone and
the explicit path is now its own guard denial class. The removed detail
therefore describes a **past** condition, not a live one.

I state the limits of that, because they are not mine to close: ADR-0003 records
the residual risk class as **reduced, not eliminated** — the credential still
exists on disk — and its evidence is **attestation plus read-only
corroboration, not independent filesystem proof**. Whether that satisfies
`OQ-0007` is a cycle-4 judgment for the three reviewer roles. This redaction
decides none of it.

### Verification of the redaction

Run after the edit, against this file only. Commands are written so that
reproducing them does not require naming the handle they check for.

| Check | Command | Result |
|---|---|---|
| No escalation construction remains | `grep -cE 'gh auth switch --user [A-Za-z0-9]' docs/quality/BOOT-001-qa-report.md` | **`0`** (exit 1, no match) — every surviving occurrence is the `<owner-account>` placeholder |
| No admin-permission payload | `grep -cE 'admin[^A-Za-z]{0,4}(true\|:[[:space:]]*true)' docs/quality/BOOT-001-qa-report.md` | **`0`** |
| No permission-object probe | scan for a permission-object query (a `--jq` selection over a `permissions` object) | **`0`** actual probes; the only textual matches are this row's own description of the check |
| No real machine path | `grep -oE '/(home\|Users)/[A-Za-z0-9_.<>$-]+' docs/quality/BOOT-001-qa-report.md \| sort \| uniq -c` | 21 segments, **all placeholders**: `/home/<user>` ×8, `/home/...` ×6, `/home/user` ×2, `/home/u` ×2, `/Users/<user>` ×2, `/home/x` ×1. **0 real paths.** |
| No live OS account name | scanner that first replaces the public GitHub handle, then searches case-insensitively for the account name **derived at run time** from `git rev-parse --show-toplevel` (the value is counted, never printed) | **`0`** outside the public handle; **`0`** in any path context; **`0`** occurrences of this repository's absolute root path |
| Placeholder present and defined | `grep -c '<owner-account>' docs/quality/BOOT-001-qa-report.md` | **`3`**, each inside a `gh auth switch --user …` string, defined at first use in §C2.7 |
| Remaining pairings of an identity variable with the owner handle | scan of every line containing both | **`1` in the report body** — §C2.8's denied control `env -u GH_CONFIG_DIR gh api repos/Shalom2935/finora`. Read-only `GET`, recorded as DENY, identical to public fixture `run_fixture_tests.py:259`. Kept deliberately, per ADR-0005 §4. A re-run now returns `3`, the two extra lines being this section's own citations of that same string. |
| Finding/severity integrity | finding-ID and severity census before and after | QA-1 … QA-20 all present; **every finding's severity is unchanged** (QA-6 Medium, QA-7 Medium, QA-14 Medium, QA-20 High, …). Raw severity-word counts in the file rose only because this section names some of them. |

**A note on re-running these numbers.** The counts above were taken on the
report body immediately after the substitution and **before** this section was
appended. Because this section quotes the patterns it checks for, a naive re-run
now returns higher totals — e.g. 27 `/home|/Users` segments rather than 21, the
extra 6 being this table's own placeholder inventory. **The invariants are
unchanged and are what matter: 0 real machine paths, 0 admin-permission
payloads, 0 escalation constructions, 0 occurrences of the live OS account
name.** I record the arithmetic rather than quietly reporting the smaller
number.

I encountered nothing in this redaction that required an Owner or Product Owner
decision beyond ADR-0005 itself, and I found no scope creep: the only file this
role has ever written remains `docs/quality/BOOT-001-qa-report.md`.
