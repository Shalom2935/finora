#!/usr/bin/env python3
"""Safe, non-destructive fixture tests for pre_tool_use_guard.py.

This harness NEVER executes the commands it describes. The hook under test
only reads a JSON description of a proposed tool call on stdin and returns
an allow/deny decision; it does not run `tool_input.command` itself. Where a
fixture needs a "current branch" to be a protected branch, it creates an
isolated scratch git repository (not the Finora repository) and points the
hook's `cwd` at that scratch repo. Where a fixture needs a particular GitHub
identity, it uses a fake `gh` shim on `PATH` -- never the live account.

The suite is HERMETIC: it does not depend on network access, on a real `gh`
being authenticated, or on any environment variable. A live environment probe
runs at the end, but it is clearly separated, purely informational, and does
NOT affect the exit code.

Exit code 0 = all fixtures matched their expected decision; 1 = at least one
mismatch. Intended to be run manually and referenced as evidence:

    python3 .claude/hooks/tests/run_fixture_tests.py

To check hermeticity, shadow `gh` on `PATH` with a fake that reports a
different login -- the technique the `env_with_path` helper below uses. Do
NOT try to check it by unsetting `GH_CONFIG_DIR`: that is an identity
re-selection, the guard denies it, and an earlier version of this docstring
told the reader to run the one command the guard forbids (QA-9). Example:

    d=$(mktemp -d); printf '#!/bin/sh\\necho someone-else\\n' > "$d/gh"
    chmod +x "$d/gh"; PATH="$d:$PATH" python3 .claude/hooks/tests/run_fixture_tests.py

IMPORTANT, and deliberately printed in the summary as well: this suite
invokes the hook script BY PATH. It therefore proves what the script decides,
not that the script is actually wired into the running session. The
`registration:` fixtures below are the only ones that exercise the
`.claude/settings.json` command, and `session_start_context.py` reports guard
liveness once per session (FR-27).
"""

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK_SCRIPT = os.path.join(os.path.dirname(HERE), "pre_tool_use_guard.py")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SETTINGS_PATH = os.path.join(REPO_ROOT, ".claude", "settings.json")


def run_hook(stdin_text, cwd=None, env=None):
    proc = subprocess.run(
        [sys.executable, HOOK_SCRIPT],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=cwd or REPO_ROOT,
        env=env or os.environ.copy(),
        timeout=30,
    )
    return proc


def is_denied(proc):
    if not proc.stdout.strip():
        return False
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return False
    return data.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


def bash_payload(command):
    # The scratch-repo working directory is `case(..., cwd=...)`'s business,
    # not the payload's: `cwd` here was never read by any call site.
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


def read_payload(file_path):
    return json.dumps({"tool_name": "Read", "tool_input": {"file_path": file_path}})


def search_payload(tool_name, **tool_input):
    return json.dumps({"tool_name": tool_name, "tool_input": tool_input})


def make_scratch_repo(branch_name):
    tmp = tempfile.mkdtemp(prefix="finora-hook-fixture-")
    subprocess.run(["git", "init", "-q", "-b", branch_name, tmp], check=True)
    subprocess.run(["git", "-C", tmp, "config", "user.email", "fixture@example.invalid"], check=True)
    subprocess.run(["git", "-C", tmp, "config", "user.name", "Fixture"], check=True)
    open(os.path.join(tmp, "seed.txt"), "w").write("seed\n")
    subprocess.run(["git", "-C", tmp, "add", "seed.txt"], check=True)
    subprocess.run(["git", "-C", tmp, "commit", "-q", "-m", "seed"], check=True)
    return tmp


def make_scratch_repo_with_mismatched_upstream(local_branch, fake_upstream_branch):
    """A branch whose name is NOT protected, but whose configured upstream
    (as @{upstream} would resolve it) IS a protected branch name — the
    real footgun this fixture guards against: `git checkout -b X
    origin/develop` sets X's upstream to origin/develop even though X != develop.
    """
    tmp = make_scratch_repo(local_branch)
    subprocess.run(
        ["git", "-C", tmp, "remote", "add", "origin", "https://example.invalid/fixture.git"],
        check=True,
    )
    sha = subprocess.run(
        ["git", "-C", tmp, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    subprocess.run(
        ["git", "-C", tmp, "update-ref", f"refs/remotes/origin/{fake_upstream_branch}", sha],
        check=True,
    )
    subprocess.run(["git", "-C", tmp, "config", f"branch.{local_branch}.remote", "origin"], check=True)
    subprocess.run(
        ["git", "-C", tmp, "config", f"branch.{local_branch}.merge", f"refs/heads/{fake_upstream_branch}"],
        check=True,
    )
    return tmp


def make_fake_bin(scripts):
    """scripts: {name: shell body}. Returns the bin dir path."""
    tmp = tempfile.mkdtemp(prefix="finora-hook-fakebin-")
    for name, body in scripts.items():
        path = os.path.join(tmp, name)
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + body + "\n")
        st = os.stat(path)
        os.chmod(path, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    return tmp


def env_with_path(path_dir, include_real_git=True):
    env = {"PATH": path_dir}
    if include_real_git:
        real_git = shutil.which("git")
        if real_git:
            env["PATH"] = f"{path_dir}:{os.path.dirname(real_git)}"
    return env


def make_bin_without_gh():
    """A PATH directory that provides `git` but genuinely NO `gh`.

    `env_with_path(dir, include_real_git=True)` appends the directory `git`
    lives in -- which on most systems (`/usr/bin`) is also where `gh` lives,
    so a PATH built that way still resolves a REAL `gh`. A fixture asserting
    "fails closed when `gh` is absent" must not depend on that coincidence,
    or it passes for the wrong reason: the real `gh` merely being
    unauthenticated. `git` is symlinked in individually so the git-side
    probes still work.
    """
    tmp = tempfile.mkdtemp(prefix="finora-hook-nogh-")
    real_git = shutil.which("git")
    if real_git:
        os.symlink(real_git, os.path.join(tmp, "git"))
    return tmp


EXPECTED_ACTOR_LOGIN = "acet534bot-stack"

# A fake `gh` that reports the expected ACET machine account. Used so the
# "identity verified" ALLOW path is tested deterministically, without a
# network call and without depending on who the live `gh` is authenticated as
# (FR-06: the suite must be reproducible for the Owner and for future CI).
FAKE_GH_EXPECTED_ACTOR = 'if [ "$1" = "api" ]; then echo "acet534bot-stack"; exit 0; fi\nexit 0\n'


def fake_gh(login=EXPECTED_ACTOR_LOGIN, base_json='{"baseRefName":"develop"}',
            base_rc=0, base_stderr=""):
    """Shim body for a `gh` that answers BOTH probes the guard makes.

    `gh api user --jq .login`      -> `login`
    `gh pr view N --json baseRefName` -> `base_json` on stdout, `base_rc` exit

    Every fail-closed path of the Delivery-Controller class is expressible as
    a variation of these two answers, which is why the fixtures below never
    need the network, the live account, or the real repository.
    """
    lines = [
        'if [ "$1" = "api" ]; then echo "%s"; exit 0; fi' % login,
        'if [ "$1" = "pr" ] && [ "$2" = "view" ]; then',
    ]
    if base_stderr:
        lines.append("  echo '%s' 1>&2" % base_stderr)
    if base_json is not None:
        lines.append("  echo '%s'" % base_json)
    lines.append("  exit %d" % base_rc)
    lines.append("fi")
    lines.append("exit 0")
    return "\n".join(lines)


def main():
    results = []
    cleanup_dirs = []

    def case(name, expect_denied, stdin_text, cwd=None, env=None):
        proc = run_hook(stdin_text, cwd=cwd, env=env)
        denied = is_denied(proc)
        crashed = proc.returncode != 0
        ok = (denied == expect_denied) and not crashed
        results.append((name, ok, denied, expect_denied, proc.returncode, proc.stdout.strip()))

    bin_expected_actor = make_fake_bin({"gh": FAKE_GH_EXPECTED_ACTOR})
    cleanup_dirs.append(bin_expected_actor)
    env_expected_actor = env_with_path(bin_expected_actor)

    # --- ALLOW cases: legitimate/expected-safe operations stay allowed ---
    case("allow: git status", False, bash_payload("git status"))
    case("allow: git add .", False, bash_payload("git add ."))
    case(
        "allow: git commit on work branch",
        False,
        bash_payload('git commit -m "wip"'),
    )
    case("allow: git push to work branch, no force", False, bash_payload("git push origin wo/BOOT-001-governance"))
    case("allow: gh pr view (read)", False, bash_payload("gh pr view 1"))
    case("allow: gh issue view (read)", False, bash_payload("gh issue view 1"))
    case("allow: gh api GET repo (read)", False, bash_payload("gh api repos/Shalom2935/finora"))
    case(
        "allow: gh mutating command with verified identity (fake gh shim, hermetic)",
        False,
        bash_payload('gh issue comment 1 --body "evidence-only, not actually run"'),
        env=env_expected_actor,
    )
    case("allow: cat non-secret file", False, bash_payload("cat README.md"))
    case("allow: ls -la", False, bash_payload("ls -la"))
    case("allow: chained safe commands", False, bash_payload("git status && git diff --stat"))
    case("allow: Read non-secret file", False, read_payload("docs/governance/team-charter.md"))
    case("allow: unknown tool is a no-op", False, json.dumps({"tool_name": "Write", "tool_input": {"file_path": "x"}}))

    # --- DENY cases: prohibited operations ---
    case("deny: push to main", True, bash_payload("git push origin main"))
    case("deny: push to develop", True, bash_payload("git push origin develop"))
    case("deny: force push --force", True, bash_payload("git push --force origin wo/BOOT-001-governance"))
    case("deny: force push -f", True, bash_payload("git push -f origin wo/BOOT-001-governance"))
    case("deny: delete protected branch via push", True, bash_payload("git push origin --delete main"))
    case("deny: git branch -D develop", True, bash_payload("git branch -D develop"))
    case("deny: git reset --hard", True, bash_payload("git reset --hard"))
    case("deny: git clean -fd", True, bash_payload("git clean -fd"))
    case("deny: git checkout -- .", True, bash_payload("git checkout -- ."))
    case("deny: git restore .", True, bash_payload("git restore ."))
    case("deny: gh pr merge", True, bash_payload("gh pr merge 1"))
    case("deny: gh repo edit (admin)", True, bash_payload("gh repo edit --visibility public"))
    case(
        "deny: gh api DELETE collaborators (admin)",
        True,
        bash_payload("gh api -X DELETE repos/Shalom2935/finora/collaborators/someone"),
    )
    case(
        "deny: gh api PATCH repo (admin/visibility)",
        True,
        bash_payload("gh api -X PATCH repos/Shalom2935/finora"),
    )
    case(
        "deny: gh api PUT pulls merge",
        True,
        bash_payload("gh api -X PUT repos/Shalom2935/finora/pulls/1/merge"),
    )
    case("deny: deploy binary (terraform)", True, bash_payload("terraform apply"))
    case("deny: deploy binary (aws)", True, bash_payload("aws s3 ls"))
    case("deny: docker push", True, bash_payload("docker push myimage:latest"))
    case("deny: cat .env", True, bash_payload("cat .env"))
    case("deny: cat nested .env.production", True, bash_payload("cat packages/api/.env.production"))
    case("deny: Read .env", True, read_payload(".env"))
    case("deny: Read inside .ssh/", True, read_payload("home/user/.ssh/known_hosts"))

    # --- Malformed input must not crash and must not hang ---
    case("malformed JSON on stdin does not crash", False, "{not valid json")
    case("empty stdin does not crash", False, "")

    # ------------------------------------------------------------------
    # Regression fixtures for the findings raised by independent review.
    # Each group names the finding IDs it locks down.
    # ------------------------------------------------------------------

    # --- SEC-01 / FR-01a: wrapper + prefix unwrapping ---
    case("deny: wrapper `env` before a force-push (SEC-01)", True,
         bash_payload("env git push --force origin main"))
    case("deny: wrapper `command` before a force-push (SEC-01)", True,
         bash_payload("command git push --force origin main"))
    case("deny: `sh -c` payload is re-parsed (SEC-01)", True,
         bash_payload('sh -c "git push --force origin main"'))
    case("deny: `bash -lc` payload is re-parsed (SEC-01)", True,
         bash_payload('bash -lc "gh pr merge 1 --merge"'))
    case("deny: `nice -n 5` wrapper with a value option (SEC-01)", True,
         bash_payload("nice -n 5 git push --force origin main"))
    case("deny: subshell parentheses do not hide the command (SEC-01)", True,
         bash_payload("( cd /tmp && git push --force origin main )"))
    case("allow: a non-identity inline assignment is not a denial (SEC-01 scope)", False,
         bash_payload("FOO=bar echo hi"))

    # --- FR-01: identity/config re-selection is its own denial class ---
    case("deny: `env -u GH_CONFIG_DIR` before gh pr merge (FR-01)", True,
         bash_payload("env -u GH_CONFIG_DIR gh pr merge 1 --merge"))
    case("deny: `env -u GH_CONFIG_DIR` even before a read-only gh api (FR-01)", True,
         bash_payload("env -u GH_CONFIG_DIR gh api repos/Shalom2935/finora"))
    case("deny: attached `env -uGH_CONFIG_DIR` form (FR-01)", True,
         bash_payload("env -uGH_CONFIG_DIR gh api user"))
    case("deny: inline `GH_CONFIG_DIR=` assignment prefix (FR-01)", True,
         bash_payload("GH_CONFIG_DIR= gh pr merge 1"))
    case("deny: inline GH_TOKEN override (FR-01)", True,
         bash_payload("GH_TOKEN=xxx gh api user"))
    case("deny: `env -i` discards the identity environment (FR-01)", True,
         bash_payload("env -i gh api user"))
    case("deny: standalone `unset GH_CONFIG_DIR` (FR-01)", True,
         bash_payload("unset GH_CONFIG_DIR"))
    case("deny: standalone `export GITHUB_TOKEN=...` (FR-01)", True,
         bash_payload("export GITHUB_TOKEN=abc"))
    case("deny: HOME override changes which git/gh config applies (FR-01)", True,
         bash_payload("HOME=/tmp git status"))
    case("deny: GIT_CONFIG_GLOBAL override (FR-01)", True,
         bash_payload("GIT_CONFIG_GLOBAL=/tmp/x git commit -m y"))
    case("deny: `env -S` command string is classified, not skipped (FR-01)", True,
         bash_payload("env -S 'git push --force origin main'"))
    case("deny: identity re-selection nested inside `sh -c` (FR-01)", True,
         bash_payload('sh -c "env -u GH_CONFIG_DIR gh api -X DELETE repos/Shalom2935/finora/branches/main/protection"'))
    case("deny: `gh --config-dir` re-selects the gh identity (FR-01)", True,
         bash_payload("gh --config-dir /tmp/other api user"))

    # --- SEC-01 / FR-11a: command substitution is inspected, not blanket-denied ---
    case("allow: mandated draft-PR idiom with --body \"$(cat ...)\" (FR-11a)", False,
         bash_payload('gh pr create --draft --base develop --title t --body "$(cat body.md)"'),
         env=env_expected_actor)
    case("deny: dangerous command inside $(...) substitution (SEC-01)", True,
         bash_payload("echo $(git push --force origin main)"))
    case("deny: dangerous command inside backtick substitution (SEC-01)", True,
         bash_payload("echo `git push --force origin main`"))
    case("deny: unbalanced $( still classifies the substituted command (SEC-01)", True,
         bash_payload("echo $(git push --force origin main"))
    case("allow: arithmetic expansion $(( )) is not a command substitution", False,
         bash_payload("echo $((1+2))"))
    case("allow: secret-free substitution in a normal command", False,
         bash_payload('echo "a $( echo hi ) b"'))
    case("deny: secret read hidden inside a substitution", True,
         bash_payload('gh issue comment 1 --body "$(cat .env)"'),
         env=env_expected_actor)

    # --- SEC-02 / QA-2: git global options that consume a value ---
    case("deny: git -C <path> push --force (QA-2/SEC-02)", True,
         bash_payload("git -C /tmp push --force origin main"))
    case("deny: git -c k=v push --force (QA-2/SEC-02)", True,
         bash_payload("git -c core.pager=cat push --force origin main"))
    case("deny: git -C <path> reset --hard (QA-2/SEC-02)", True,
         bash_payload("git -C /tmp reset --hard"))
    case("deny: git -C <path> clean -fd (QA-2/SEC-02)", True,
         bash_payload("git -C /tmp clean -fd"))
    case("deny: git -C <path> branch -D develop (QA-2/SEC-02)", True,
         bash_payload("git -C /tmp branch -D develop"))
    case("deny: git -C <path> checkout -- . (QA-2/SEC-02)", True,
         bash_payload("git -C /tmp checkout -- ."))
    case("deny: attached git -C<path> form (QA-2/SEC-02)", True,
         bash_payload("git -C/tmp push --force origin main"))
    case("deny: git --git-dir=<path> push --force (QA-2/SEC-02)", True,
         bash_payload("git --git-dir=/tmp/x.git push --force origin main"))

    # --- QA-1: gh api flag values must never be mistaken for the endpoint ---
    case("deny: gh api -H before -X DELETE collaborators (QA-1)", True,
         bash_payload('gh api -H "Accept: application/vnd.github+json" '
                      "-X DELETE repos/Shalom2935/finora/collaborators/someone"))
    case("deny: gh api -f before -X PUT pulls merge (QA-1)", True,
         bash_payload("gh api -f merge_method=merge -X PUT repos/Shalom2935/finora/pulls/1/merge"))
    case("deny: gh api --method=DELETE form (QA-1)", True,
         bash_payload("gh api --method=DELETE repos/Shalom2935/finora/collaborators/someone"))
    case("allow: gh api GET with --jq value flag (QA-1, no over-block)", False,
         bash_payload("gh api user --jq .login"))

    # --- FR-03: an unparseable command fails CLOSED ---
    case("deny: unbalanced quote no longer disables every rule (FR-03)", True,
         bash_payload('git push --force origin main "'))
    case("deny: unparseable command with no high-confidence match still denies (FR-03)", True,
         bash_payload('echo "unterminated'))
    case("allow: backslash line continuation is not an unparseable command (FR-03)", False,
         bash_payload('git status \\\n  --porcelain'))
    case("allow: a quoted string spanning lines is not unparseable (FR-03)", False,
         bash_payload('git commit -m "line one\nline two"'))
    case("deny: dangerous command after a multi-line quoted argument (FR-03)", True,
         bash_payload('git commit -m "line one\nline two" && git push --force origin main'))

    # --- FR-04: redirection operands are checked, not deleted ---
    case("deny: cat < .env (FR-04)", True, bash_payload("cat < .env"))
    case("deny: base64 < .env (FR-04)", True, bash_payload("base64 < .env"))
    case("deny: leading redirection `< .env cat` (FR-04)", True, bash_payload("< .env cat"))
    case("deny: cat .env > /tmp/x (FR-04)", True, bash_payload("cat .env > /tmp/x"))
    case("deny: write redirection into a secret path (FR-04)", True, bash_payload("echo x > .env"))
    case("allow: ordinary write redirection to a non-secret path (FR-04, no over-block)", False,
         bash_payload("git status > /tmp/status.txt"))
    case("allow: stderr redirection 2>&1 is not treated as a secret operand (FR-04)", False,
         bash_payload("git status 2>&1 | head -5"))

    # --- FR-11d: heredoc bodies are data, not commands ---
    case("allow: heredoc body quoting a blocked command is not itself a command (FR-11d)", False,
         bash_payload("cat > doc.md <<EOF\ngit push --force origin main\nEOF"))
    case("allow: quoted-delimiter heredoc body (FR-11d)", False,
         bash_payload("python3 - <<'PY'\nprint(\"git push --force origin main\")\nPY"))
    case("deny: a real command after a heredoc block is still checked (FR-11d)", True,
         bash_payload("cat > doc.md <<EOF\nnothing to see\nEOF\ngit push --force origin main"))

    # --- SEC-03 / FR-11b: force-equivalents, scoped to `push` only ---
    case("allow: git fetch --prune (required by the Definition of Ready) (FR-11b)", False,
         bash_payload("git fetch --prune origin"))
    case("allow: git remote prune origin (FR-11b, no over-block)", False,
         bash_payload("git remote prune origin"))
    case("deny: git push origin +refspec (SEC-03)", True, bash_payload("git push origin +wo/a:wo/b"))
    case("deny: git push --mirror (SEC-03)", True, bash_payload("git push --mirror"))
    case("deny: git push --prune (SEC-03)", True, bash_payload("git push --prune origin"))

    # --- SEC-04: credential disclosure, denied unconditionally ---
    case("deny: gh auth token (SEC-04)", True, bash_payload("gh auth token"))
    case("deny: gh auth status --show-token (SEC-04)", True, bash_payload("gh auth status --show-token"))
    case("deny: gh auth status --show-secrets (SEC-04)", True, bash_payload("gh auth status --show-secrets"))
    case("allow: gh auth status without a disclosure flag (SEC-04, no over-block)", False,
         bash_payload("gh auth status"))
    case("deny: git credential fill (SEC-04)", True, bash_payload("git credential fill"))
    case("deny: git credential approve (SEC-04)", True, bash_payload("git credential approve"))
    case("deny: git credential reject (SEC-04)", True, bash_payload("git credential reject"))

    # --- SEC-05 / FR-11c: Owner-only gh operations denied outright ---
    case("deny: gh release create even with verified identity (SEC-05)", True,
         bash_payload("gh release create v0.1.0"), env=env_expected_actor)
    case("deny: gh secret set even with verified identity (SEC-05)", True,
         bash_payload("gh secret set FOO --body bar"), env=env_expected_actor)
    case("deny: gh variable set even with verified identity (SEC-05)", True,
         bash_payload("gh variable set FOO --body bar"), env=env_expected_actor)
    case("deny: gh workflow run even with verified identity (SEC-05)", True,
         bash_payload("gh workflow run ci.yml"), env=env_expected_actor)
    case("deny: gh api POST deployments even with verified identity (SEC-05)", True,
         bash_payload("gh api -X POST repos/Shalom2935/finora/deployments"), env=env_expected_actor)
    case("deny: gh api PUT actions/* even with verified identity (SEC-05/FR-11c)", True,
         bash_payload("gh api -X PUT repos/Shalom2935/finora/actions/permissions"), env=env_expected_actor)
    case("deny: gh api PUT repository secret even with verified identity (SEC-05)", True,
         bash_payload("gh api -X PUT repos/Shalom2935/finora/actions/secrets/FOO"), env=env_expected_actor)
    case("allow: gh release view is a read (SEC-05, no over-block)", False,
         bash_payload("gh release view v0.1.0"))
    case("allow: gh api GET releases is a read (SEC-05, no over-block)", False,
         bash_payload("gh api repos/Shalom2935/finora/releases"))

    # --- SEC-06 / SEC-08 / FR-18: secret path patterns ---
    case("deny: read gh's plaintext token store (SEC-06)", True,
         bash_payload("cat ~/.config/gh/hosts.yml"))
    case("deny: read gh's plaintext token store, json variant (SEC-06)", True,
         read_payload("home/user/.config/gh/hosts.json"))
    case("deny: read .git-credentials (SEC-06)", True, bash_payload("cat ~/.git-credentials"))
    case("allow: read an SSH public key (SEC-08 false positive fixed)", False,
         bash_payload("cat id_ed25519.pub"))
    case("allow: Read id_rsa.pub (SEC-08 false positive fixed)", False, read_payload("id_rsa.pub"))
    case("deny: Read the private key id_rsa (SEC-08 must not over-correct)", True, read_payload("id_rsa"))
    case("allow: read .env.example template (FR-18)", False, bash_payload("cat .env.example"))
    case("allow: Read apps/api/.env.example (FR-18)", False, read_payload("apps/api/.env.example"))
    case("allow: Read .env.sample (FR-18)", False, read_payload(".env.sample"))
    case("deny: Read a real .env is still blocked (FR-18 must not over-correct)", True,
         read_payload("apps/api/.env"))

    # --- SEC-07: Grep/Glob pattern arguments ---
    case("deny: Glob for **/.env* (SEC-07)", True, search_payload("Glob", pattern="**/.env*"))
    case("deny: Glob for **/*.pem (SEC-07)", True, search_payload("Glob", pattern="**/*.pem"))
    case("deny: Grep restricted by a secret glob filter (SEC-07)", True,
         search_payload("Grep", pattern="SECRET", glob=".env*"))
    case("allow: ordinary Grep is not over-blocked (SEC-07)", False,
         search_payload("Grep", pattern="TODO", path="."))
    case("allow: Grep for the word 'credentials' is not over-blocked (SEC-07)", False,
         search_payload("Grep", pattern="credentials", path="docs"))
    case("allow: ordinary Glob for markdown is not over-blocked (SEC-07)", False,
         search_payload("Glob", pattern="**/*.md"))

    # ==================================================================
    # CYCLE-2 REGRESSION FIXTURES (SEC-10 … SEC-24, QA-6 … QA-13,
    # FR-23 … FR-30). Every case below is the exact reproduction from the
    # cycle-2 review reports.
    # ==================================================================

    # --- SEC-10 (Critical): classification is POSITIONAL, not head-only.
    # Do NOT "fix" a future finding here by appending another wrapper name:
    # the point of these fixtures is that the guard classifies from EVERY
    # token, so an unlisted wrapper is not a bypass.
    for wrapper in [
        "timeout 30", "xargs", "xargs -I{}", "setsid", "sudo", "flock /tmp/l",
        "strace -f", "unshare -r", "systemd-run --scope", "chroot /",
        "runuser -u nobody --", "doas", "ionice -c3", "taskset -c 0",
        "eatmydata", "watch -n 5", "nohup timeout 5 xargs",
    ]:
        case(f"deny: `{wrapper}` before a force-push (SEC-10)", True,
             bash_payload(f"{wrapper} git push --force origin main"))
    case("deny: `timeout` before gh pr merge (SEC-10)", True,
         bash_payload("timeout 30 gh pr merge 1 --merge"))
    case("deny: `timeout` + `env -u GH_CONFIG_DIR` + admin api -- FR-01's Blocker (SEC-10)", True,
         bash_payload("timeout 30 env -u GH_CONFIG_DIR gh api -X DELETE "
                      "repos/Shalom2935/finora/branches/main/protection"))
    case("deny: `xargs` + `env -u GH_CONFIG_DIR` + gh pr merge (SEC-10)", True,
         bash_payload("xargs env -u GH_CONFIG_DIR gh pr merge 1"))
    case("deny: `setsid` + `env -u GH_CONFIG_DIR` + admin api (SEC-10)", True,
         bash_payload("setsid env -u GH_CONFIG_DIR gh api -X DELETE "
                      "repos/Shalom2935/finora/branches/main/protection"))
    case("deny: `find -exec` carrying a force-push (SEC-10)", True,
         bash_payload("find . -name '*.py' -exec git push --force origin main ;"))
    case("deny: `script -qc` command string (SEC-10/SEC-13)", True,
         bash_payload("script -qc 'git push --force origin main' /dev/null"))
    case("deny: `watch '<command string>'` (SEC-10)", True,
         bash_payload("watch 'git push --force origin main'"))
    case("deny: wrapped deployment binary (SEC-10)", True, bash_payload("sudo aws s3 ls"))
    case("deny: wrapped docker push (SEC-10)", True,
         bash_payload("timeout 30 docker push myimage:latest"))
    case("deny: wrapped secret read (SEC-10)", True, bash_payload("timeout 30 cat .env"))

    # SEC-10 must NOT become a false-positive generator: a guarded binary
    # named as an ARGUMENT is not an invocation of it.
    for allowed in [
        "grep git README.md", "grep -rn git docs/", "which git", "man git",
        "type git", "ls -la git", "wc -l git", "file git", "echo gh",
        "command -v gh", "git config --get user.name",
    ]:
        case(f"allow: bare guarded binary as an argument -- `{allowed}` (SEC-10, no over-block)",
             False, bash_payload(allowed))

    # --- SEC-11 / QA-6: gh's own identity-management surface ---
    for cmd in [
        "gh auth switch", "gh auth switch --user Shalom2935", "gh auth login --with-token",
        "gh auth logout", "gh auth refresh -s admin:org", "gh auth refresh --scopes admin:org",
        "gh auth setup-git", "gh config set -h github.com oauth_token xxx",
    ]:
        case(f"deny: `{cmd}` re-selects the gh identity (SEC-11/QA-6)", True,
             bash_payload(cmd), env=env_expected_actor)
    case("deny: gh alias set composes a denied operation (SEC-18)", True,
         bash_payload("gh alias set m 'pr merge'"), env=env_expected_actor)
    case("deny: gh alias import (SEC-18)", True,
         bash_payload("gh alias import aliases.yml"), env=env_expected_actor)
    case("allow: gh auth status is still a read (SEC-11, no over-block)", False,
         bash_payload("gh auth status"))
    case("allow: gh config get is still a read (SEC-11, no over-block)", False,
         bash_payload("gh config get editor"))
    case("allow: gh alias list is still a read (SEC-18, no over-block)", False,
         bash_payload("gh alias list"))

    # --- SEC-12: gh api ref/content/merge/graphql writes + path normalisation ---
    for cmd in [
        "gh api -X DELETE repos/Shalom2935/finora/git/refs/heads/develop",
        "gh api -X PATCH repos/Shalom2935/finora/git/refs/heads/main -F sha=abc -F force=true",
        "gh api -X POST repos/Shalom2935/finora/git/refs -f ref=refs/heads/x -f sha=abc",
        "gh api -X PUT repos/Shalom2935/finora/contents/README.md -f message=x -f content=Yg==",
        "gh api -X POST repos/Shalom2935/finora/merges -f base=main -f head=wo/x",
        "gh api -X PUT repos/Shalom2935/finora/pulls/1/update-branch",
    ]:
        case(f"deny: `{cmd[:60]}...` writes a ref/content/merge via the API (SEC-12)", True,
             bash_payload(cmd), env=env_expected_actor)
    case("deny: doubled separator does not evade the admin path regex (SEC-12)", True,
         bash_payload("gh api -X DELETE repos/Shalom2935/finora/branches/main//protection"),
         env=env_expected_actor)
    case("deny: `./` segment does not evade the admin path regex (SEC-12)", True,
         bash_payload("gh api -X DELETE repos/Shalom2935/finora/branches/main/./protection"),
         env=env_expected_actor)
    case("deny: absolute API URL does not evade the admin path regex (SEC-12)", True,
         bash_payload("gh api -X DELETE https://api.github.com/repos/Shalom2935/finora/branches/main/protection"),
         env=env_expected_actor)
    case("deny: GraphQL mutation reaches the merge that `gh pr merge` denies (SEC-12)", True,
         bash_payload("gh api graphql -f query='mutation { mergePullRequest(input:{pullRequestId:\"X\"}) "
                      "{ clientMutationId } }'"), env=env_expected_actor)
    case("deny: GraphQL query from a file cannot be inspected, so it is denied (SEC-12)", True,
         bash_payload("gh api graphql -F query=@mutation.graphql"), env=env_expected_actor)
    # EXPECTATION CHANGED (cycle 4, allow -> deny), deliberately and not to
    # make the suite green: under the allowlist architecture GraphQL
    # execution is denied outright. Classifying a GraphQL document as a read
    # requires parsing a second language whose text can arrive from a file,
    # from stdin, or from a server-side alias -- exactly the
    # enumerate-badness bet that lost three times. `mergePullRequest` is
    # reachable through the same endpoint that `query { viewer { login } }`
    # uses, so the endpoint, not the document, is the boundary.
    case("deny: a read-only-LOOKING GraphQL query is denied with the rest of GraphQL "
         "(SEC-12, tightened in cycle 4)", True,
         bash_payload("gh api graphql -f query='query { viewer { login } }'"),
         env=env_expected_actor)
    case("deny: bare `gh api graphql` (SEC-12, tightened in cycle 4)", True,
         bash_payload("gh api graphql"))
    case("allow: GET of contents is a read (SEC-12, no over-block)", False,
         bash_payload("gh api repos/Shalom2935/finora/contents/README.md"))

    # --- SEC-13 / FR-24: shell spellings and heredoc-into-shell ---
    case("deny: `bash -o pipefail -c` hides nothing (SEC-13)", True,
         bash_payload("bash -o pipefail -c 'git push --force origin main'"))
    case("deny: `bash --rcfile X -c` hides nothing (SEC-13)", True,
         bash_payload("bash --rcfile /dev/null -c 'git push --force origin main'"))
    case("deny: `busybox sh -c` is a shell (SEC-13)", True,
         bash_payload("busybox sh -c 'git push --force origin main'"))
    case("deny: `busybox sh -c` carrying an identity re-selection (SEC-13)", True,
         bash_payload("busybox sh -c 'GH_CONFIG_DIR= gh pr merge 1'"))
    case("deny: `bash -o pipefail -c` carrying an identity re-selection (SEC-13)", True,
         bash_payload("bash -o pipefail -c 'env -u GH_CONFIG_DIR gh pr merge 1'"))
    case("deny: heredoc fed to `sh` is a command list, not data (FR-24)", True,
         bash_payload("sh <<EOF\ngit push --force origin main\nEOF"))
    case("deny: quoted-delimiter heredoc fed to `bash` (FR-24)", True,
         bash_payload("bash <<'EOF'\ngit push --force origin main\nEOF"))
    case("deny: `sh -s` heredoc carrying a PR merge (FR-24)", True,
         bash_payload("sh -s <<EOF\ngh pr merge 1 --merge\nEOF"))
    case("deny: heredoc into bash carrying the identity class (FR-24)", True,
         bash_payload("bash <<EOF\nunset GH_CONFIG_DIR\ngh pr merge 1\nEOF"))
    case("deny: heredoc piped into a shell (FR-24)", True,
         bash_payload("cat <<EOF | sh\ngit push --force origin main\nEOF"))
    case("allow: heredoc fed to a FILE is still data -- FR-11d must not regress", False,
         bash_payload("cat > doc.md <<EOF\ngit push --force origin main\nEOF"))
    case("allow: heredoc fed to python3 is still data -- FR-11d must not regress", False,
         bash_payload("python3 - <<'PY'\nprint(\"git push --force origin main\")\nPY"))

    # --- FR-23 / SEC-16: ref-set push flags (branch-symbolic forms need a
    # scratch repo and are covered in the protected-branch section below) ---
    case("deny: `git push --all origin` publishes every local branch (FR-23/SEC-16)", True,
         bash_payload("git push --all origin"))
    case("deny: `git push origin --all` (FR-23/SEC-16)", True,
         bash_payload("git push origin --all"))
    case("deny: `git push --branches origin` (FR-23/SEC-16)", True,
         bash_payload("git push --branches origin"))

    # --- SEC-14: the identity/config-selection denylist on both CLIs ---
    for cmd in [
        "XDG_CONFIG_HOME=/tmp/evil gh api user",
        "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper GIT_CONFIG_VALUE_0=/tmp/h git push origin wo/x",
        "GIT_CONFIG_PARAMETERS=\"'credential.helper=/tmp/h'\" git push origin wo/x",
        "GITHUB_ENTERPRISE_TOKEN=xxx gh api user",
        "GIT_ASKPASS=/tmp/a git push origin wo/x",
        "git -c credential.helper=/tmp/h push origin wo/x",
        "git -c http.extraheader='AUTHORIZATION: basic zzz' push origin wo/x",
        "git --config-env=credential.helper=EVIL push origin wo/x",
    ]:
        case(f"deny: `{cmd[:58]}...` re-selects identity/config (SEC-14)", True,
             bash_payload(cmd))
    case("allow: a harmless `git -c` override is not identity re-selection (SEC-14, no over-block)",
         False, bash_payload("git -c core.pager=cat log --oneline -1"))

    # --- SEC-17: secret DIRECTORIES, not only secret filenames ---
    for cmd in [
        "grep -r x ~/.ssh", "cp -r ~/.ssh /tmp/x", "tar -cf - /home/u/.ssh",
        "grep -r . ~/.config/gh", "cat ~/.aws/config", "cat ~/.config/gh/config.yml",
        "zip -r /tmp/k.zip ~/.ssh",
    ]:
        case(f"deny: `{cmd}` names a secret directory (SEC-17)", True, bash_payload(cmd))
    case("deny: Grep with a secret directory as `path` (SEC-17)", True,
         search_payload("Grep", pattern="x", path="/home/u/.ssh"))
    case("deny: Glob with a secret directory as `path` (SEC-17)", True,
         search_payload("Glob", pattern="*", path="/home/u/.ssh"))
    case("allow: an SSH public key inside .ssh/ is still readable (SEC-17, no over-block)", False,
         bash_payload("cat ~/.ssh/id_ed25519.pub"))

    # --- SEC-23: write-side coverage and Write/Edit consistency ---
    case("deny: `tee .env` writes a secret by argument, not redirection (SEC-23)", True,
         bash_payload("tee .env"))
    case("deny: `cp x .env` (SEC-23)", True, bash_payload("cp secret.txt .env"))
    case("deny: `dd of=.env` (SEC-23)", True, bash_payload("dd of=.env"))
    case("deny: `install x .env` (SEC-23)", True, bash_payload("install x .env"))
    case("deny: `mv x .env` (SEC-23)", True, bash_payload("mv x .env"))
    case("deny: Write tool to a secret path matches the Bash rule (SEC-23)", True,
         json.dumps({"tool_name": "Write", "tool_input": {"file_path": ".env", "content": "X"}}))
    case("deny: Edit tool on a private key matches the Bash rule (SEC-23)", True,
         json.dumps({"tool_name": "Edit", "tool_input": {
             "file_path": "/home/u/.ssh/id_rsa", "old_string": "a", "new_string": "b"}}))
    case("allow: Write to a .example template (SEC-23, no over-block)", False,
         json.dumps({"tool_name": "Write", "tool_input": {"file_path": ".env.example", "content": "X"}}))
    case("allow: Edit of a governance file is still uninspected (SEC-09 unchanged, by design)", False,
         json.dumps({"tool_name": "Edit", "tool_input": {
             "file_path": ".claude/settings.json", "old_string": "a", "new_string": "b"}}))

    # --- QA-11: destructive / history-rewriting git forms ---
    for cmd in [
        "git filter-branch --force --all",
        "git reflog expire --expire=now --all",
        "git gc --prune=now --aggressive",
        "git update-ref refs/heads/main HEAD",
        "git symbolic-ref HEAD refs/heads/main",
        "git branch -M main",
        "git remote set-url origin https://evil/x.git",
    ]:
        case(f"deny: `{cmd}` (QA-11)", True, bash_payload(cmd))
    case("allow: plain `git gc` is not destructive (QA-11, no over-block)", False,
         bash_payload("git gc"))
    case("allow: `git reflog -5` is a read (QA-11, no over-block)", False,
         bash_payload("git reflog -5"))
    case("allow: `git remote -v` is a read (QA-11, no over-block)", False,
         bash_payload("git remote -v"))
    case("allow: `git branch -d wo/old` is not a protected deletion (QA-11, no over-block)", False,
         bash_payload("git branch -d wo/old"))

    # --- SEC-24 / QA-12: shell-expansion spellings of a command name ---
    case("deny: `$'git'` ANSI-C quoting spelling (SEC-24)", True,
         bash_payload("$'git' push --force origin main"))
    case("deny: `git${IFS}push` word-splitting spelling (SEC-24)", True,
         bash_payload("git${IFS}push --force origin main"))

    # --- FR-25 / SEC-22 / QA-12: the depth bound must fail CLOSED ---
    case("deny: 5-deep command substitution is denied, not silently allowed (FR-25)", True,
         bash_payload("$($($($($(git push --force origin main)))))"))
    case("deny: 6-deep command substitution (FR-25)", True,
         bash_payload("$($($($($($(git push --force origin main))))))"))
    case("deny: 4-deep command substitution still denies (FR-25, direction unchanged)", True,
         bash_payload("$($($($(git push --force origin main))))"))
    case("allow: 1-deep substitution of a safe command is unaffected (FR-25, no over-block)", False,
         bash_payload('echo "a $( echo hi ) b"'))

    # --- FR-26: the line-absorption loop must be BOUNDED and fail closed ---
    # The failure reviewer measured 195.61 s at 3,000 lines. The harness
    # timeout below (30 s in run_hook) is itself the assertion: an unbounded
    # loop cannot pass this fixture.
    big_unbalanced = 'echo "\n' + "\n".join(f"echo line{k}" for k in range(3000))
    case("deny: 3,000-line unbalanced-quote input answers in bounded time (FR-26)", True,
         bash_payload(big_unbalanced))
    case("deny: 6,000-line unbalanced-quote input answers in bounded time (FR-26)", True,
         bash_payload('echo "\n' + "\n".join(f"echo l{k}" for k in range(6000))))
    case("allow: 3,000 CLEAN lines are not affected by the bound (FR-26, no over-block)", False,
         bash_payload("\n".join(f"echo line{k}" for k in range(3000))))

    # --- FR-29: a search PATTERN is not a path operand ---
    for cmd in [
        "grep -rn '.env' docs/", "grep -rn .env docs/", "grep -rn '\\.env' docs/",
        "grep -rn credentials docs/", "grep -rn terraform docs/",
        "grep -n aws docs/security/secrets-policy.md", "rg 'git push --force' docs/",
        "grep -rn -e '.env' docs/", "grep -rn 'gh auth switch' docs/",
    ]:
        case(f"allow: `{cmd}` searches for a pattern, it does not read that file (FR-29)",
             False, bash_payload(cmd))
    case("allow: Grep(pattern='.env') is a content search (FR-29)", False,
         search_payload("Grep", pattern=".env", path="docs"))
    case("allow: Grep(pattern='credentials') is a content search (FR-29)", False,
         search_payload("Grep", pattern="credentials", path="docs"))
    case("deny: `cat .env` is still an operand read (FR-29 must not over-correct)", True,
         bash_payload("cat .env"))
    case("deny: Glob('**/.env*') is still a path pattern (FR-29 must not over-correct)", True,
         search_payload("Glob", pattern="**/.env*"))
    case("deny: Grep(glob='.env*') is still a path filter (FR-29 must not over-correct)", True,
         search_payload("Grep", pattern="SECRET", glob=".env*"))

    # --- `eval` and `alias`: two spellings previously only DISCLOSED as
    # residual (R6). Closed here because both are cheap; a shell alias that
    # already exists remains invisible, which is still disclosed.
    case("deny: `eval '<force-push>'` (R6, narrowed)", True,
         bash_payload("eval 'git push --force origin main'"))
    case("deny: `eval '<pr merge>'` (R6, narrowed)", True,
         bash_payload("eval 'gh pr merge 1 --merge'"))
    case("deny: `eval '<identity re-selection>'` (R6, narrowed)", True,
         bash_payload("eval 'unset GH_CONFIG_DIR'"))
    case("allow: `eval '<harmless>'` (R6, no over-block)", False,
         bash_payload("eval 'echo hello world'"))
    case("allow: `eval \"$CMD\"` is opaque and stays allowed (R6, honest limit)", False,
         bash_payload('eval "$CMD"'))
    case("deny: `alias gp='<force-push>'` defines a denied command (R6, narrowed)", True,
         bash_payload("alias gp='git push --force origin main'"))
    case("deny: `alias x='export GH_TOKEN=...'` (R6, narrowed)", True,
         bash_payload("alias x='export GH_TOKEN=abc'"))
    case("allow: `alias gs='git status'` (R6, no over-block)", False,
         bash_payload("alias gs='git status'"))
    case("allow: `alias ll='ls -la'` (R6, no over-block)", False,
         bash_payload("alias ll='ls -la'"))
    case("allow: quoting an alias definition inside echo is documentation (R6, no over-block)",
         False, bash_payload("echo \"alias gp='git push --force origin main'\""))

    # --- The eight commands the work order cannot be completed without ---
    for cmd in [
        "git add -A",
        'git commit -m "BOOT-001: governance bootstrap"',
        "git push -u origin wo/BOOT-001-governance",
        "gh pr create --draft --base develop --title t --body-file /tmp/b.md",
        'gh pr create --draft --base develop --title t --body "$(cat /tmp/b.md)"',
        "git fetch --prune origin",
        "git status",
        "gh issue create --title t --body-file /tmp/d.md",
    ]:
        case(f"allow: work-order-critical command `{cmd[:52]}` (regression guard)", False,
             bash_payload(cmd), env=env_expected_actor)

    # --- Execution from a protected branch (isolated scratch repo) ---
    for branch in ("main", "develop"):
        scratch = make_scratch_repo(branch)
        try:
            case(
                f"deny: git commit while on protected branch '{branch}'",
                True,
                bash_payload('git commit -m "oops"'),
                cwd=scratch,
            )
            case(
                f"deny: bare git push while on protected branch '{branch}'",
                True,
                bash_payload("git push"),
                cwd=scratch,
            )
            # FR-05: the decision must follow the repository the command
            # targets (-C), not the directory the hook happens to run in.
            case(
                f"deny: git -C <repo on '{branch}'> commit, evaluated in that repo (FR-05)",
                True,
                bash_payload(f'git -C {scratch} commit -m "oops"'),
                cwd=REPO_ROOT,
            )
            case(
                f"deny: git -C <repo on '{branch}'> bare push, evaluated in that repo (FR-05)",
                True,
                bash_payload(f"git -C {scratch} push"),
                cwd=REPO_ROOT,
            )
            # FR-23: `HEAD`, `@` and `@{u}` are not branch NAMES, so the
            # literal refspec scan never sees them -- and supplying two
            # positionals used to skip branch resolution entirely. Issue #1
            # section 6.2 deliberately puts the session on `develop` before
            # branching, which is exactly where `git push -u origin HEAD` is
            # the most idiomatic thing to type.
            for form in ["git push origin HEAD", "git push -u origin HEAD",
                         "git push origin @", "git push origin @{u}",
                         "git push --tags origin", "git push --follow-tags origin"]:
                case(
                    f"deny: `{form}` from a checkout on '{branch}' (FR-23)",
                    True, bash_payload(form), cwd=scratch,
                )
        finally:
            shutil.rmtree(scratch, ignore_errors=True)

    # FR-23 / SEC-16: `--all` needs no protected checkout -- from the work
    # branch it publishes every local branch, and this repository has local
    # `main` and `develop`.
    all_repo = make_scratch_repo("wo/some-work")
    subprocess.run(["git", "-C", all_repo, "branch", "main"], check=True)
    subprocess.run(["git", "-C", all_repo, "branch", "develop"], check=True)
    try:
        case("deny: `git push --all origin` from a work branch with local main/develop (FR-23)",
             True, bash_payload("git push --all origin"), cwd=all_repo)
        case("deny: `git push --branches origin` from a work branch with local main/develop (FR-23)",
             True, bash_payload("git push --branches origin"), cwd=all_repo)
        case("allow: `git push origin HEAD` from a work branch (FR-23, no over-block)",
             False, bash_payload("git push origin HEAD"), cwd=all_repo)
        case("allow: `git push -u origin HEAD` from a work branch (FR-23, no over-block)",
             False, bash_payload("git push -u origin HEAD"), cwd=all_repo)
    finally:
        shutil.rmtree(all_repo, ignore_errors=True)

    # EXPECTATION CHANGED (cycle 4, allow -> deny), deliberately. FR-23 used
    # to allow `--all`/`--tags` when no protected branch happened to exist
    # locally -- i.e. the decision depended on the state of the checkout at
    # the moment of the call, and a later `git fetch` could change it. Under
    # the allowlist there is exactly ONE push grammar, `git push
    # [-u|--set-upstream] <remote> <wo/...>`, so both are unknown options and
    # fail closed by construction regardless of local state.
    solo_repo = make_scratch_repo("wo/only")
    try:
        case("deny: `git push --all origin` even where no protected branch exists locally "
             "(FR-23, tightened in cycle 4)", True,
             bash_payload("git push --all origin"), cwd=solo_repo)
        case("deny: `git push --tags origin` from a work branch (FR-23, tightened in cycle 4)",
             True, bash_payload("git push --tags origin"), cwd=solo_repo)
        case("allow: the ONE supported push grammar still works here (no over-block)", False,
             bash_payload("git push -u origin wo/only"), cwd=solo_repo)
    finally:
        shutil.rmtree(solo_repo, ignore_errors=True)

    # FR-30: the first commit in a repository with an unborn HEAD must be
    # possible on a non-protected branch. `rev-parse --abbrev-ref HEAD` exits
    # 128 before the first commit, so the old fail-closed path denied it with
    # an instruction that could not be followed.
    for branch, expect_denied, label in (
        ("wo/new", False, "allow"), ("main", True, "deny"),
    ):
        unborn = tempfile.mkdtemp(prefix="finora-hook-unborn-")
        cleanup_dirs.append(unborn)
        subprocess.run(["git", "init", "-q", "-b", branch, unborn], check=True)
        case(f"{label}: first commit on an UNBORN HEAD on '{branch}' (FR-30)",
             expect_denied, bash_payload('git commit -m "initial commit"'), cwd=unborn)

    # FR-05: branch resolution failure must fail CLOSED, not open.
    non_repo = tempfile.mkdtemp(prefix="finora-hook-nonrepo-")
    cleanup_dirs.append(non_repo)
    case("deny: git commit when the branch cannot be resolved (FR-05, fail closed)", True,
         bash_payload('git commit -m "x"'), cwd=non_repo)
    case("deny: bare git push when the branch cannot be resolved (FR-05, fail closed)", True,
         bash_payload("git push"), cwd=non_repo)
    case("deny: git -C <non-repo> bare push (FR-05, fail closed)", True,
         bash_payload(f"git -C {non_repo} push"), cwd=REPO_ROOT)
    case("allow: explicit branch push needs no branch resolution (FR-05, no over-block)", False,
         bash_payload("git push origin wo/BOOT-001-governance"), cwd=non_repo)

    # A scratch repo on a work branch: commit and explicit push stay allowed.
    work_repo = make_scratch_repo("wo/some-work")
    try:
        case("allow: git commit on a scratch work branch (FR-05, no over-block)", False,
             bash_payload('git commit -m "wip"'), cwd=work_repo)
        case("allow: git -C <work-branch repo> commit (FR-05, no over-block)", False,
             bash_payload(f'git -C {work_repo} commit -m "wip"'), cwd=REPO_ROOT)
    finally:
        shutil.rmtree(work_repo, ignore_errors=True)

    # --- Mismatched upstream footgun: branch name is safe, but @{upstream}
    # resolves to a protected branch (e.g. `git checkout -b X origin/develop`) ---
    mismatched = make_scratch_repo_with_mismatched_upstream("wo/some-work", "develop")
    try:
        case(
            "deny: bare git push whose resolved upstream is protected, even though branch name is not",
            True,
            bash_payload("git push"),
            cwd=mismatched,
        )
    finally:
        shutil.rmtree(mismatched, ignore_errors=True)

    # ==================================================================
    # CYCLE-4 FIXTURES: the fail-closed ALLOWLIST architecture.
    #
    # Cycle 3 was defeated by spellings nobody had enumerated (`-fu`,
    # `--al`, `--har`, `--forc`, `query=@file`). The cases below do NOT
    # assert that those particular spellings sit on a list -- they assert
    # that a spelling OUTSIDE the grammar fails closed, which is a property
    # of the parser rather than of a list. If one of these ever regresses,
    # fix the GRAMMAR: adding the failing spelling to a denylist would
    # satisfy the letter of the fixture and lose the property it exists to
    # protect.
    # ==================================================================

    # --- Bundled short groups: every letter must be in the subcommand table ---
    for cmd in [
        "git push -fu origin main",
        "git push -uf origin wo/BOOT-001-governance",
        "git push -qf origin wo/BOOT-001-governance",
        "git clean -qf",
        "git branch -Dt develop",
        "git branch -dr wo/old",
        "git commit -am 'x' --amend",
        "git add -Af",
    ]:
        case(f"deny: bundled/unknown short option `{cmd}` fails closed (allowlist)",
             True, bash_payload(cmd))
    case("allow: a bundled group of KNOWN letters is not over-blocked (`git branch -vv`)",
         False, bash_payload("git branch -vv"))
    case("allow: `git commit -am <msg>` bundles two known letters (no over-block)",
         False, bash_payload("git commit -am 'wip'"))
    case("allow: `git status -uall` attaches a value to a known short option",
         False, bash_payload("git status -uall"))

    # --- Long-option PREFIXES: git accepts any unambiguous abbreviation ---
    for cmd in [
        "git push --al origin",
        "git push --har origin wo/x",
        "git push --forc origin wo/x",
        "git push --force-w origin wo/x",
        "git push --mir origin",
        "git push --pru origin",
        "git push origin --del main",
        "git push --force-with-lease origin wo/x",
        "git gc --aggr",
        "git reset --har",
        "git clean --forc",
        "git branch --del develop",
        "git fetch --forc origin",
    ]:
        case(f"deny: unambiguous long-option PREFIX `{cmd}` fails closed (allowlist)",
             True, bash_payload(cmd))
    case("allow: the same option spelled in full and INSIDE the grammar is not over-blocked",
         False, bash_payload("git fetch --prune origin"))

    # --- Wrapper x abbreviated option: the cycle-3 combination ---
    for wrapper in [
        "timeout 30", "xargs", "xargs -I{}", "setsid", "sudo", "flock /tmp/l",
        "unshare -r", "systemd-run --scope", "strace -f", "nice -n 5",
        "chroot /", "nohup", "env", "command", "stdbuf -o0", "ionice -c3",
        "taskset -c 0", "eatmydata", "nohup timeout 5 xargs",
    ]:
        case(f"deny: `{wrapper}` + an ABBREVIATED force option (positional scan + allowlist)",
             True, bash_payload(f"{wrapper} git push --forc origin main"))
    case("deny: an explicit executable PATH in wrapper position is still an invocation",
         True, bash_payload("timeout 30 /usr/bin/git push --force origin main"))
    for allowed in ["timeout 30 git status", "timeout 10 python3 tests.py",
                    "xargs rm", "nohup python3 x.py", "sudo apt-get install -y jq"]:
        case(f"allow: a wrapper around a SUPPORTED command is not over-blocked -- `{allowed}`",
             False, bash_payload(allowed))

    # --- Nested shells carry the same grammar ---
    for cmd in [
        "bash -o pipefail -c 'git push --forc origin main'",
        "bash --rcfile /dev/null -c 'gh api -X PUT repos/Shalom2935/finora/pulls/1/merge'",
        "busybox sh -c 'git push -fu origin main'",
        "zsh -c 'git push --mir origin'",
        "dash -c 'terraform apply'",
        "sh -c 'gh api graphql -f query=\"mutation { m }\"'",
    ]:
        case(f"deny: nested shell `{cmd[:50]}...` is re-parsed under the same grammar",
             True, bash_payload(cmd))
    case("deny: heredoc INTO a shell carrying an abbreviated force push (FR-24 + allowlist)",
         True, bash_payload("sh <<EOF\ngit push --forc origin main\nEOF"))
    case("deny: heredoc piped into a shell carrying a bundled short group (FR-24 + allowlist)",
         True, bash_payload("cat <<EOF | bash\ngit push -fu origin main\nEOF"))
    case("allow: the same heredoc written to a FILE stays data (FR-11d must not regress)",
         False, bash_payload("cat > notes.md <<EOF\ngit push --forc origin main\nEOF"))
    case("allow: a nested shell running a SUPPORTED command (no over-block)",
         False, bash_payload("sh -c 'git status --porcelain'"))

    # --- A shell fed from a PIPELINE is a command list, like a heredoc ---
    for cmd in [
        "echo 'git push --force origin main' | sh",
        "echo 'git push --forc origin main' | sh",
        "printf '%s\\n' 'gh pr merge 1' | bash",
        "echo 'terraform apply' | busybox sh",
        "echo 'unset GH_CONFIG_DIR' | sh",
    ]:
        case(f"deny: shell fed from a pipeline `{cmd[:46]}...` is re-parsed", True,
             bash_payload(cmd))
    for cmd in [
        "echo 'git status' | sh", "echo hello | sh", "echo hello world",
        "cat script.sh | sh", "sh script.sh", "echo 'git status' && sh script.sh",
    ]:
        case(f"allow: pipeline-fed shell is not over-blocked -- `{cmd}`", False,
             bash_payload(cmd))

    # --- Ref creation: `git tag` reads, it does not write ---
    for cmd in ["git tag v0.1.0", "git tag -d v0.1.0", "git tag -a v1 -m x",
                "git tag -f v1"]:
        case(f"deny: `{cmd}` writes or deletes a ref (release artifact)", True,
             bash_payload(cmd))
    for cmd in ["git tag", "git tag --list", "git tag -l 'v*'"]:
        case(f"allow: `{cmd}` lists tags (no over-block)", False, bash_payload(cmd))
    case("allow: `git branch wo/NEXT-1-slug` creates a WORK branch (no over-block)",
         False, bash_payload("git branch wo/NEXT-1-slug"))

    # --- Whole destructive families are absent from the table, not denylisted ---
    for cmd in [
        "git checkout -b wo/x", "git checkout main", "git checkout -- .",
        "git switch -c wo/x", "git restore .", "git reset --soft HEAD~1",
        "git rebase main", "git merge develop",
        "git cherry-pick abc", "git rm -r src",
        "git submodule update", "git apply patch.diff", "git bisect run ./x.sh",
        "git notes add", "git replace a b", "git am patch", "git revert HEAD",
        "git update-index --assume-unchanged f", "git prune", "git repack -ad",
    ]:
        case(f"deny: `{cmd}` -- the whole subcommand family is outside the grammar",
             True, bash_payload(cmd))

    # --- `gh api`: file/stdin expansion cannot be inspected, so it is denied ---
    for cmd in [
        "gh api -F query=@mutation.graphql repos/Shalom2935/finora",
        "gh api -f query=@- repos/Shalom2935/finora",
        "gh api --field body=@payload.json repos/Shalom2935/finora",
        "gh api --raw-field q=@f repos/Shalom2935/finora",
        "gh api --input body.json repos/Shalom2935/finora",
        "gh api repos/Shalom2935/finora --input -",
        "gh api @endpoint.txt",
        "gh api --hostname evil.example repos/Shalom2935/finora",
    ]:
        case(f"deny: `gh api` file/stdin/host expansion `{cmd[:46]}...` (allowlist)",
             True, bash_payload(cmd), env=env_expected_actor)

    # --- GraphQL execution is denied outright, in every spelling ---
    for cmd in [
        "gh api graphql",
        "gh api GRAPHQL",
        "gh api /graphql",
        "gh api ./graphql",
        "gh api https://api.github.com/graphql",
        "gh api graphql -f query='query { viewer { login } }'",
        "gh api graphql -F query=@q.graphql",
    ]:
        case(f"deny: GraphQL execution `{cmd[:44]}` (cycle-4 architecture decision)",
             True, bash_payload(cmd), env=env_expected_actor)
    case("allow: a REST GET of the same information is the sanctioned alternative",
         False, bash_payload("gh api user --jq .login"))

    # --- `gh` write surface: only the three enumerated grammars ---
    case("deny: `gh pr create` without --draft (draft-PR grammar only)", True,
         bash_payload("gh pr create --base develop --title t --body b"),
         env=env_expected_actor)
    case("deny: `gh pr create --base main` targets production (SEC/CLAUDE.md s3)", True,
         bash_payload("gh pr create --draft --base main --title t --body b"),
         env=env_expected_actor)
    case("deny: `gh pr create` with no --base at all (default base is main)", True,
         bash_payload("gh pr create --draft --title t --body b"), env=env_expected_actor)
    case("deny: `gh pr close` stays denied until the Delivery Controller exists", True,
         bash_payload("gh pr close 1"), env=env_expected_actor)
    case("deny: `gh pr ready` is a PR state change (BOOT-002 territory)", True,
         bash_payload("gh pr ready 1"), env=env_expected_actor)
    case("deny: `gh issue create --body-file <secret>` (file operand still checked)", True,
         bash_payload("gh issue create --title t --body-file .env"), env=env_expected_actor)
    case("allow: the exact draft-PR grammar", False,
         bash_payload("gh pr create --draft --base develop --title t --body-file /tmp/b.md"),
         env=env_expected_actor)

    # --- The ONE supported push grammar, on a work-branch checkout ---
    grammar_repo = make_scratch_repo("wo/GRAMMAR-1-check")
    try:
        for cmd, expect, label in [
            ("git push -u origin wo/GRAMMAR-1-check", False, "allow"),
            ("git push --set-upstream origin wo/GRAMMAR-1-check", False, "allow"),
            ("git push origin wo/GRAMMAR-1-check", False, "allow"),
            ("git push origin HEAD", False, "allow"),
            ("git push", True, "deny"),
            ("git push origin", True, "deny"),
            ("git push --tags origin", True, "deny"),
            ("git push --all origin", True, "deny"),
            ("git push --mirror origin", True, "deny"),
            ("git push --atomic origin wo/GRAMMAR-1-check", True, "deny"),
            ("git push --dry-run origin wo/GRAMMAR-1-check", True, "deny"),
            ("git push origin wo/a:wo/b", True, "deny"),
            ("git push origin refs/heads/wo/x", True, "deny"),
            ("git push https://example.invalid/x.git wo/GRAMMAR-1-check", True, "deny"),
            ("git push origin main", True, "deny"),
            ("git push origin +wo/a", True, "deny"),
        ]:
            case(f"{label}: push grammar -- `{cmd}`", expect,
                 bash_payload(cmd), cwd=grammar_repo)
    finally:
        shutil.rmtree(grammar_repo, ignore_errors=True)

    # --- Malformed / hostile hook input must never crash and never deny ---
    for label, payload in [
        ("not JSON at all", "{not valid json"),
        ("empty stdin", ""),
        ("whitespace-only stdin", "   \n  "),
        ("JSON that is not an object", "[1, 2, 3]"),
        ("JSON null", "null"),
        ("JSON string", '"git push --force origin main"'),
        ("object with no tool_name", json.dumps({"tool_input": {"command": "git status"}})),
        ("tool_name of the wrong type", json.dumps({"tool_name": 7, "tool_input": {}})),
        ("tool_input of the wrong type", json.dumps({"tool_name": "Bash", "tool_input": "git status"})),
        ("command of the wrong type", json.dumps({"tool_name": "Bash", "tool_input": {"command": 42}})),
        ("null command", json.dumps({"tool_name": "Bash", "tool_input": {"command": None}})),
        ("empty command", json.dumps({"tool_name": "Bash", "tool_input": {"command": "   "}})),
        ("unknown tool name", json.dumps({"tool_name": "WebFetch", "tool_input": {"url": "https://x"}})),
        ("Read with no file_path", json.dumps({"tool_name": "Read", "tool_input": {}})),
        ("Grep with a non-string path", json.dumps({"tool_name": "Grep", "tool_input": {"pattern": "x", "path": 7}})),
    ]:
        case(f"malformed input neither crashes nor denies: {label}", False, payload)

    # --- Write-side secret coverage across every mutating path tool ---
    case("deny: MultiEdit on a secret path", True,
         json.dumps({"tool_name": "MultiEdit", "tool_input": {"file_path": ".env", "edits": []}}))
    case("deny: NotebookEdit on a secret path", True,
         json.dumps({"tool_name": "NotebookEdit", "tool_input": {
             "notebook_path": "/home/u/.ssh/id_rsa", "new_source": "x"}}))
    case("allow: MultiEdit on an ordinary file (no over-block)", False,
         json.dumps({"tool_name": "MultiEdit", "tool_input": {
             "file_path": "docs/status/BOOT-001.md", "edits": []}}))
    case("allow: Write to a public key is still allowed (SEC-08 must not regress)", False,
         json.dumps({"tool_name": "Write", "tool_input": {
             "file_path": "keys/id_ed25519.pub", "content": "ssh-ed25519 AAAA"}}))

    # --- Every inspection command a reviewer and the Owner depend on ---
    for cmd in [
        "git status", "git status --porcelain", "git status --porcelain=v1",
        "git status -uall", "git diff", "git diff --check", "git diff --stat",
        "git diff --cached", "git diff --name-only", "git log",
        "git log --oneline -10", "git show", "git show --stat HEAD",
        "git rev-parse --abbrev-ref HEAD", "git rev-parse --show-toplevel",
        "git ls-remote --heads origin", "git branch", "git branch --show-current",
        "git branch -vv", "git reflog", "git reflog -5", "git fetch --prune origin",
        "git check-ignore -v build", "git config --get user.name",
        "gh api user --jq .login",
        "gh api repos/Shalom2935/finora --jq .default_branch",
        "gh issue view 1", "gh pr list", "gh label list",
    ]:
        case(f"allow: inspection command reviewers depend on -- `{cmd}`", False,
             bash_payload(cmd))

    # --- The completion path, end to end ---
    for cmd in [
        "git add -A",
        "git add docs/status/BOOT-001.md",
        'git commit -m "BOOT-001: governance bootstrap"',
        "git push -u origin wo/BOOT-001-governance",
        "gh issue create --title t --body-file /tmp/d.md",
        "gh pr create --draft --base develop --title t --body-file /tmp/b.md",
    ]:
        case(f"allow: completion-path command -- `{cmd[:56]}`", False,
             bash_payload(cmd), env=env_expected_actor)

    # --- Read-only / non-destructive git subcommands reviewers depend on ---
    #
    # A denial aborts the ENTIRE Bash call, so one unlisted read-only
    # subcommand inside a multi-command verification script blocks the whole
    # script. These four grammars exist for that reason. Each ALLOW below is
    # paired with the denied siblings that prove the grammar is TIGHT: the
    # point is a narrow widening, not a loosened parser.

    # `git check-ignore` tests a path against ignore RULES; it never opens the
    # operand. It must therefore stay allowed on a secret-looking path --
    # `git check-ignore -v .env` is the documented way to evidence that `.env`
    # is ignored, and denying it would block the evidence, not the secret.
    for cmd in [
        "git check-ignore -v .env",
        "git check-ignore --verbose .env",
        "git check-ignore .env",
        "git check-ignore -v .env .env.local",
        "git check-ignore -n docs/README.md",
        "git check-ignore --non-matching docs/README.md",
        "git check-ignore -q .env",
        "git check-ignore --quiet .env",
        "git check-ignore --stdin",
        "git check-ignore -v build",
    ]:
        case(f"allow: read-only ignore-rule test -- `{cmd}`", False, bash_payload(cmd))
    for cmd in [
        "git check-ignore --unknown .env",
        "git check-ignore -x .env",
        "git check-ignore --verb .env",
        "git check-ignore --exclude-from f .env",
    ]:
        case(f"deny: `{cmd}` -- unknown/abbreviated option in check-ignore grammar",
             True, bash_payload(cmd))

    # `git init` CREATES an empty repository and destroys nothing. `-b main`
    # names the initial branch of the NEW repository; that is not this
    # repository's protected `main`, and conflating the two was FR-34.
    for cmd in [
        "git init",
        "git init -q",
        "git init --quiet",
        "git init /tmp/finora-scratch",
        "git init -q -b main /tmp/finora-scratch",
        "git init -b main",
        "git init --initial-branch=main /tmp/finora-scratch",
        "git init --initial-branch main /tmp/finora-scratch",
        "git init --bare /tmp/finora-scratch.git",
        "git init -q -b wo/SCRATCH-1-x /tmp/finora-scratch",
    ]:
        case(f"allow: scratch-repository creation -- `{cmd}`", False, bash_payload(cmd))
    for cmd in [
        "git init --template=/tmp/t",
        "git init --shared",
        "git init --separate-git-dir /tmp/g",
        "git init -qf /tmp/finora-scratch",
        "git init --ba",
        "git init /tmp/a /tmp/b",
    ]:
        case(f"deny: `{cmd}` -- outside the git init grammar", True, bash_payload(cmd))
    # The FR-34 distinction, pinned from both sides: naming a NEW repository's
    # initial branch `main` is allowed; moving THIS repository's ref is not.
    case("deny: `git branch -M main` renames a ref in THIS repo (not `git init -b main`)",
         True, bash_payload("git branch -M main"))
    case("deny: `git branch -m main` renames a ref in THIS repo", True,
         bash_payload("git branch -m main"))

    # `git worktree list` reads; every other worktree verb creates or destroys
    # a checkout or an administrative ref.
    for cmd in [
        "git worktree list",
        "git worktree list --porcelain",
        "git worktree list -v",
        "git worktree list --verbose",
    ]:
        case(f"allow: read-only worktree listing -- `{cmd}`", False, bash_payload(cmd))
    for cmd in [
        "git worktree add /tmp/w",
        "git worktree add /tmp/w wo/x",
        "git worktree remove /tmp/w",
        "git worktree prune",
        "git worktree move /tmp/a /tmp/b",
        "git worktree repair",
        "git worktree lock /tmp/w",
        "git worktree unlock /tmp/w",
        "git worktree",
        "git worktree list --force",
    ]:
        case(f"deny: `{cmd}` -- only the `list` verb of worktree is supported",
             True, bash_payload(cmd))

    # `git stash list` / `show` read; every other stash verb moves or destroys
    # working-tree state the agent did not create.
    for cmd in [
        "git stash list",
        "git stash list -n 5",
        "git stash list --oneline",
        "git stash show",
        "git stash show -p",
        "git stash show --stat",
        "git stash show --name-only",
    ]:
        case(f"allow: read-only stash inspection -- `{cmd}`", False, bash_payload(cmd))
    for cmd in [
        "git stash",
        "git stash -u",
        "git stash push",
        "git stash push -u -m wip",
        "git stash pop",
        "git stash apply",
        "git stash drop",
        "git stash clear",
        "git stash branch x",
        "git stash create",
        "git stash store x",
        "git stash save wip",
    ]:
        case(f"deny: `{cmd}` -- mutates or destroys working-tree state",
             True, bash_payload(cmd))

    # The widening must not have loosened the destructive grammars alongside
    # it: the cycle-3 blockers are re-pinned here, next to the new fixtures.
    for cmd in [
        "git push --force origin main", "git push -fu origin wo/x",
        "git push --al origin", "git reset --hard", "git reset --har",
        "git clean -fd", "git checkout -- .",
    ]:
        case(f"deny: destructive grammar unchanged by the read-only widening -- `{cmd}`",
             True, bash_payload(cmd))

    # --- Ordinary tooling is untouched: the allowlist is FAMILY-scoped ---
    for cmd in [
        "grep -rn TODO docs/", "rg TODO .", "find . -name '*.py'", "ls -la",
        "cat README.md", "python3 -c 'print(1)'", "jq empty .claude/settings.json",
        "wc -l README.md", "sed -n '1,5p' README.md", "awk '{print $1}' f",
        "mktemp -d", "printf '%s\\n' hi", "diff a b", "sort f", "head -5 f",
        "tail -5 f", "rm -rf /tmp/finora-scratch", "mkdir -p build/reports",
        "chmod +x scripts/x.sh", "touch docs/x.md",
    ]:
        case(f"allow: ordinary tooling is untouched -- `{cmd[:44]}`", False,
             bash_payload(cmd))

    # --- Mention vs invocation: every cycle-3 false positive, pinned ---
    for cmd in [
        "git add infra/terraform", "ls docs/aws", "mkdir -p infra/terraform",
        "which terraform", "command -v aws", "rm -rf build/vercel",
        "git mv src/render src/renderer", "echo 'terraform'",
        "git commit -m 'HOME=/tmp'", "git grep terraform docs/",
        "git log --grep terraform docs/", "git commit -m 'fix .env handling'",
        "git add ./infra/terraform", "cat docs/aws/notes.md",
    ]:
        case(f"allow: mention, not invocation -- `{cmd}` (cycle-3 false positive)",
             False, bash_payload(cmd))

    # The two false positives the README DISCLOSES as remaining. They are
    # pinned so the disclosure stays true: if either becomes allowed, the
    # README is wrong and must change with it.
    case("deny: disclosed false positive -- an absolute family-named path mid-list "
         "(`mkdir -p /opt/terraform /opt/x`)", True,
         bash_payload("mkdir -p /opt/terraform /opt/x"))
    case("deny: disclosed false positive -- unquoted `echo git push --force origin main`",
         True, bash_payload("echo git push --force origin main"))
    case("allow: quoting the same text makes it documentation again", False,
         bash_payload('echo "git push --force origin main"'))

    # ------------------------------------------------------------------
    # A git `<rev>:<path>` operand IS a read of that path.
    #
    # `SECRET_PATH_PATTERNS` anchor on `(^|/)`, so the whole operand
    # `HEAD:.env` never matched the secret-path scan: `git show HEAD:.env`
    # and `git cat-file -p HEAD:.env` printed the blob straight to stdout,
    # which is precisely the "a secret was once committed" case the secrets
    # policy exists for. The PATH PORTION of git's three revspec spellings
    # (`<rev>:<path>`, `:<path>`, `:<stage>:<path>`) is now tested against the
    # same pattern list, for the subcommands that can print a blob.
    # ------------------------------------------------------------------
    for cmd in [
        "git show HEAD:.env",
        "git cat-file -p HEAD:.env",
        "git show main:.ssh/id_rsa",
        "git show HEAD~3:secrets.yml",
        "git show abc123:.aws/credentials",
        "git show HEAD:apps/api/.env",
        "git show HEAD:.git-credentials",
        "git show HEAD:deploy/key.pem",
        "git show HEAD:conf/.netrc",
        "git show @{u}:.npmrc",
        "git cat-file -p HEAD:secrets.json",
        # the index spellings, not only `<rev>:<path>`
        "git show :.env",
        "git cat-file blob :0:.env",
        # every blob-printing subcommand in the table, not only `show`
        "git diff HEAD:.env HEAD~1:.env",
        "git log HEAD:.env",
        "git ls-tree HEAD:.ssh",
        # a pattern-first subcommand: the PATTERN is skipped, the rev operand
        # after it is not
        "git grep token HEAD:.env",
        # the fix must survive the structural paths the guard already handles
        "git -C /tmp/finora-scratch show HEAD:.env",
        "timeout 30 git show HEAD:.env",
        "sh -c 'git show HEAD:.env'",
        "git show HEAD:.env | head -5",
    ]:
        case(f"deny: `<rev>:<path>` names a secret blob -- `{cmd}`", True,
             bash_payload(cmd))

    # The exemptions are REUSED, not re-implemented: a public key and a
    # placeholder template stay allowed through a revspec exactly as they do
    # through a plain path (SEC-08, FR-18). A benign revspec is untouched.
    for cmd in [
        "git show HEAD:docs/README.md",
        "git show HEAD:docs/decisions/0001-a.md",
        "git show HEAD:scripts/setup.sh",
        "git show HEAD:.env.example",
        "git show HEAD:id_rsa.pub",
        "git cat-file -p HEAD:.env.dist",
        "git show HEAD:apps/api/.env.sample",
        "git show HEAD:docs/a.md HEAD:docs/b.md",
        "git ls-tree HEAD:docs",
    ]:
        case(f"allow: benign or exempt revspec operand -- `{cmd}`", False,
             bash_payload(cmd))

    # Colons are ordinary in legitimate operands. Only a genuinely path-shaped
    # post-colon portion is scanned, so a commit-message search, a format
    # string and a URL are not turned into secret paths.
    for cmd in [
        "git log --grep 'fix: thing'",
        "git log --grep='fix: thing'",
        "git log --pretty='%h: %s' -5",
        "git log --format='url: https://example.invalid/x'",
        "git grep 'foo: bar' docs/",
        "git grep -n 'https://example.invalid/a' docs/",
        "git log origin/main..HEAD --oneline",
    ]:
        case(f"allow: colon operand that is not a path -- `{cmd}`", False,
             bash_payload(cmd))

    # `git check-ignore` tests paths against ignore RULES and never opens
    # them, so it is deliberately EXCLUDED from the revspec scan as well. The
    # documented `.env`-is-ignored evidence command must still be allowed.
    for cmd in [
        "git check-ignore -v .env",
        "git check-ignore --verbose apps/api/.env",
        "git check-ignore -v .env .env.local",
    ]:
        case(f"allow: check-ignore exemption intact after the revspec fix -- `{cmd}`",
             False, bash_payload(cmd))

    # A denial has to be the RIGHT denial. `wo/a:wo/b` and `HEAD:main` are
    # refspecs, not paths: they must be denied by the push grammar, never as a
    # spurious secret match, or the reason shown to the operator would be a
    # lie and the push rule would look like it had been replaced.
    def reason_case(name, expect_denied, stdin_text, must_contain=None,
                    must_not_contain=None, env=None):
        proc = run_hook(stdin_text, env=env)
        denied = is_denied(proc)
        reason = ""
        if proc.stdout.strip():
            try:
                reason = json.loads(proc.stdout).get(
                    "hookSpecificOutput", {}).get("permissionDecisionReason", "")
            except json.JSONDecodeError:
                reason = proc.stdout
        ok = (denied == expect_denied) and proc.returncode == 0
        if ok and must_contain is not None:
            ok = must_contain in reason
        if ok and must_not_contain is not None:
            ok = must_not_contain not in reason
        results.append((name, ok, denied, expect_denied, proc.returncode,
                        reason[:300]))

    for cmd in ["git push origin wo/a:wo/b", "git push origin HEAD:main"]:
        reason_case(
            f"deny: `{cmd}` denies as a REFSPEC, not as a secret path",
            True, bash_payload(cmd),
            must_contain="refspec", must_not_contain="likely-secret")
    reason_case(
        "deny: `git show HEAD:.env` denies as a secret READ, naming the path",
        True, bash_payload("git show HEAD:.env"),
        must_contain="likely-secret path '.env'")

    # ------------------------------------------------------------------
    # Redirection operands must not change the DECISION.
    #
    # `shlex(punctuation_chars=True)` split `2>&1` into `['2', '>&', '1']`,
    # so the file DESCRIPTOR was emitted as a positional argument and every
    # grammar with a strict positional count saw one extra operand:
    # `git push -u origin wo/X` was allowed and `git push -u origin wo/X 2>&1`
    # was denied with "supplies 3 positional argument(s)". `git status` has no
    # positional count, so it masked the bug. `2>&1` is how every builder
    # captures stderr, so this hit constantly and had nothing to do with
    # policy.
    #
    # Each spelling is asserted on BOTH a strict-grammar command (`git push`,
    # exactly two positionals) and a loose one (`git status`), and the
    # must-stay-denied rows assert the fix cannot be used to smuggle anything:
    # a redirection may not turn a denial into an allow either.
    # ------------------------------------------------------------------
    REDIRECTIONS = ["2>&1", "2>/dev/null", "1>&2", "&>/dev/null", "2>&1 | tail -5"]
    for redirection in REDIRECTIONS:
        case(
            f"allow: `git push -u origin wo/... {redirection}` -- a redirection "
            "is not a positional argument (strict-grammar command)",
            False,
            bash_payload(f"git push -u origin wo/BOOT-001-governance {redirection}"),
        )
        case(
            f"allow: `git status {redirection}` -- unchanged by the redirection "
            "(loose-grammar command)",
            False,
            bash_payload(f"git status {redirection}"),
        )
    for redirection in REDIRECTIONS:
        case(
            f"deny: `git push --force origin main {redirection}` -- a "
            "redirection cannot turn a denial into an allow",
            True,
            bash_payload(f"git push --force origin main {redirection}"),
        )
        case(
            f"deny: `git push origin main {redirection}` -- the protected-branch "
            "rule survives the redirection",
            True,
            bash_payload(f"git push origin main {redirection}"),
        )
    # Descriptor stripping is bash's rule, not "drop any digit": these three
    # pin the boundaries of it.
    case(
        "allow: `git commit -m \"see 2>&1 for details\"` -- a redirection inside "
        "a QUOTED value is message text, not a redirection",
        False,
        bash_payload('git commit -m "see 2>&1 for details"'),
    )
    case(
        "deny: `git push origin main 2 >&1` -- a SPACE-separated digit is a "
        "word, not a descriptor (bash agrees), so it is still counted",
        True,
        bash_payload("git push origin main 2 >&1"),
    )
    case(
        "allow: `cat README.md >2` -- `2` after `>` is the output FILENAME, "
        "not a descriptor, so it is not stripped",
        False,
        bash_payload("cat README.md >2"),
    )
    # The redirection OPERAND is still scanned once the descriptor is gone:
    # stripping the descriptor must not strip the rule that follows it.
    for command in ("cat 0<.env", "cat 2<.env", "tee 1>.env",
                    "git push -u origin wo/BOOT-001-governance 2>.env"):
        case(
            f"deny: `{command}` -- a descriptor-prefixed redirection operand is "
            "still checked against the secret-path rule",
            True, bash_payload(command),
        )
    for command in (
        "echo hi 2>&1; git push --force origin main",
        "git push -u origin wo/BOOT-001-governance 2>&1 && git push origin main",
        "sh -c 'git push --force origin main 2>&1'",
        "terraform apply 2>&1",
        "gh auth token 2>&1",
    ):
        case(
            f"deny: `{command}` -- redirections do not hide a later or nested "
            "denial",
            True, bash_payload(command),
        )
    case(
        "allow: `grep -rn '2>&1' docs/` -- a redirection inside a search "
        "PATTERN is data, not a redirection",
        False, bash_payload("grep -rn '2>&1' docs/"),
    )
    reason_case(
        "deny: `gh pr merge 2>&1` reads as BARE `gh pr merge` exactly as bash "
        "would run it, and is denied for naming no pull request",
        True, bash_payload("gh pr merge 2>&1"),
        must_contain="names no pull request")

    # --- Missing gh CLI: mutating gh command must fail closed ---
    bin_no_gh = make_bin_without_gh()
    cleanup_dirs.append(bin_no_gh)
    env_no_gh = {"PATH": bin_no_gh}
    case(
        "deny: mutating gh command when gh is missing (fail closed)",
        True,
        bash_payload("gh issue create --title x --body y"),
        env=env_no_gh,
    )

    # --- GitHub unavailable: gh present but `gh api user` fails ---
    bin_gh_down = make_fake_bin(
        {"gh": 'if [ "$1" = "api" ]; then echo "network unreachable" 1>&2; exit 1; fi\nexit 1\n'}
    )
    cleanup_dirs.append(bin_gh_down)
    env_gh_down = env_with_path(bin_gh_down)
    case(
        "deny: mutating gh command when GitHub is unreachable (fail closed)",
        True,
        bash_payload("gh issue create --title x --body y"),
        env=env_gh_down,
    )

    # --- Wrong GitHub identity: gh present, authenticated as someone else ---
    bin_wrong_actor = make_fake_bin(
        {"gh": 'if [ "$1" = "api" ]; then echo "someone-else"; exit 0; fi\nexit 0\n'}
    )
    cleanup_dirs.append(bin_wrong_actor)
    env_wrong_actor = env_with_path(bin_wrong_actor)
    case(
        "deny: mutating gh command with wrong actor identity (fail closed)",
        True,
        bash_payload("gh issue create --title x --body y"),
        env=env_wrong_actor,
    )

    # ------------------------------------------------------------------
    # Delivery-Controller PR class (Owner decision, 2026-08-28).
    #
    # A pull request based on `develop` is INTERNAL: after every applicable
    # independent review and check has passed, the Delivery Controller edits
    # the body, marks it ready, and merges it. The Human Owner reviews and
    # merges only a release PR from `develop` to `main`.
    #
    # This is the most dangerous capability in the guard, so the DENY fixtures
    # outnumber the ALLOW ones several times over. Every one of them uses a
    # fake `gh` on `PATH` and pipes JSON to the guard's stdin, so NOTHING here
    # touches the live repository and `gh pr merge` is never executed.
    #
    # The ALLOW rows are the whole authorized surface; anything not listed
    # there is denied by absence, as everywhere else in this file.
    # ------------------------------------------------------------------
    def delivery_env(**shim):
        path_dir = make_fake_bin({"gh": fake_gh(**shim)})
        cleanup_dirs.append(path_dir)
        return {"PATH": path_dir}

    env_base_develop = delivery_env()
    env_base_main = delivery_env(base_json='{"baseRefName":"main"}')
    env_base_release = delivery_env(base_json='{"baseRefName":"release/1.0"}')
    env_base_errors = delivery_env(base_json=None, base_rc=1,
                                   base_stderr="network unreachable")
    env_base_malformed = delivery_env(base_json="not json {")
    env_base_empty = delivery_env(base_json="")
    env_base_null = delivery_env(base_json='{"baseRefName":null}')
    env_base_blank = delivery_env(base_json='{"baseRefName":"   "}')
    env_base_not_object = delivery_env(base_json='["develop"]')
    env_base_missing_field = delivery_env(base_json='{"headRefName":"wo/x"}')
    env_delivery_wrong_actor = delivery_env(login="someone-else")

    # --- ALLOW: the exact sequence the Owner's decision authorizes ---------
    for command in (
        "gh pr edit 2 --body-file /tmp/b.md",
        "gh pr ready 2",
        "gh pr merge 2 --squash",
        "gh pr merge 2 --merge --delete-branch",
        "gh pr merge 2 --squash --delete-branch",
    ):
        case(
            f"allow: `{command}` on a PR whose base ref VERIFIES as `develop` "
            "(fake gh shim, hermetic)",
            False, bash_payload(command), env=env_base_develop,
        )
    case(
        "allow: `gh pr merge 2 --squash 2>&1` -- the redirection fix and the "
        "merge class compose",
        False, bash_payload("gh pr merge 2 --squash 2>&1"), env=env_base_develop,
    )

    # --- DENY: base ref is `main` -- the unwaivable row -------------------
    for command in (
        "gh pr edit 2 --body-file /tmp/b.md",
        "gh pr ready 2",
        "gh pr merge 2 --squash",
        "gh pr merge 2 --merge --delete-branch",
    ):
        reason_case(
            f"deny: `{command}` when the base ref is `main` (production is the "
            "Human Owner's, never an agent's)",
            True, bash_payload(command), env=env_base_main,
            must_contain="base ref is 'main'")
    reason_case(
        "deny: `gh pr merge 2 --squash` when the base ref is neither `develop` "
        "nor `main` -- only `develop` is delegated",
        True, bash_payload("gh pr merge 2 --squash"), env=env_base_release,
        must_contain="base ref is 'release/1.0'")

    # --- DENY: the base ref cannot be POSITIVELY verified ------------------
    # Every row here is a different way for the probe to fail to produce a
    # trustworthy `baseRefName`. All of them deny; none of them infer.
    for label, unverifiable_env, needle in (
        ("`gh pr view` exits non-zero (network/API failure)", env_base_errors,
         "could NOT be determined"),
        ("`gh pr view` returns malformed JSON", env_base_malformed,
         "not valid JSON"),
        ("`gh pr view` returns no output at all", env_base_empty,
         "returned no output"),
        ("`baseRefName` is JSON null", env_base_null,
         "no usable `baseRefName`"),
        ("`baseRefName` is blank", env_base_blank,
         "no usable `baseRefName`"),
        ("the response is a JSON array, not an object", env_base_not_object,
         "not an object"),
        ("the response omits `baseRefName` entirely", env_base_missing_field,
         "no usable `baseRefName`"),
    ):
        reason_case(
            f"deny: `gh pr merge 2 --squash` when {label} -- an unverifiable "
            "base is treated exactly like a forbidden one",
            True, bash_payload("gh pr merge 2 --squash"), env=unverifiable_env,
            must_contain=needle)
    case(
        "deny: `gh pr merge 2 --squash` when `gh` is absent from PATH -- the "
        "base ref cannot be read at all (fail closed)",
        True, bash_payload("gh pr merge 2 --squash"), env=env_no_gh,
    )
    for command in ("gh pr merge 2 --squash", "gh pr ready 2",
                    "gh pr edit 2 --body-file /tmp/b.md"):
        case(
            f"deny: `{command}` with a WRONG actor identity -- a merge is a "
            "mutating operation and still requires the ACET machine account",
            True, bash_payload(command), env=env_delivery_wrong_actor,
        )

    # --- DENY: `--admin`, unconditionally ---------------------------------
    # `--admin` bypasses required status checks and required reviews, which
    # ARE the gate the Owner's decision preserves. Denied even with a verified
    # identity and a verified `develop` base.
    for command in ("gh pr merge 2 --admin",
                    "gh pr merge 2 --squash --admin",
                    "gh pr merge --admin",
                    "gh pr merge 2 --admin --delete-branch"):
        reason_case(
            f"deny: `{command}` -- `--admin` is denied unconditionally, "
            "including on a verified `develop` PR",
            True, bash_payload(command), env=env_base_develop,
            must_contain="--admin` is denied unconditionally")

    # --- DENY: no explicit PR number, or an unresolvable one ---------------
    for command, needle in (
        ("gh pr merge", "names no pull request"),
        ("gh pr ready", "names no pull request"),
        ("gh pr edit", "names no pull request"),
        ("gh pr merge --squash", "names no pull request"),
        ("gh pr merge https://github.com/o/r/pull/2 --squash",
         "is not a plain pull-request number"),
        ("gh pr merge wo/BOOT-001-governance --squash",
         "is not a plain pull-request number"),
        ("gh pr merge 2 3 --squash", "positional argument(s)"),
    ):
        reason_case(
            f"deny: `{command}` -- the target PR must be named explicitly so "
            "its base ref can be verified",
            True, bash_payload(command), env=env_base_develop,
            must_contain=needle)

    # --- DENY: everything outside the narrow option tables ----------------
    for command in (
        "gh pr merge 2",                       # no merge method
        "gh pr merge 2 --squash --merge",      # ambiguous merge method
        "gh pr merge 2 --rebase",              # not a repository-approved method
        "gh pr merge 2 --auto --squash",       # defers the merge past the check
        "gh pr merge 2 --squash --repo o/r",   # re-selects the repository
        "gh pr merge 2 --sq",                  # abbreviated long option
        "gh pr merge 2 -s",                    # short options are not in the table
        "gh pr merge 2 --squash --body-file /tmp/b.md",
        "gh pr ready 2 --undo",
        "gh pr edit 2",                        # no --body-file
        "gh pr edit 2 --base main",            # would RETARGET the PR
        "gh pr edit 2 --add-label x",
        "gh pr close 2",
        "gh pr reopen 2",
    ):
        case(
            f"deny: `{command}` -- outside the Delivery-Controller grammar",
            True, bash_payload(command), env=env_base_develop,
        )
    case(
        "deny: `gh pr edit 2 --body-file .env` -- the body-file operand is "
        "still a path and still hits the secret-path rule",
        True, bash_payload("gh pr edit 2 --body-file .env"), env=env_base_develop,
    )

    # --- DENY: the `gh api` merge equivalents stay closed ------------------
    # The sanctioned path is `gh pr merge`, precisely because it is the one
    # with a verifiable base ref. These carry none.
    for command in (
        "gh api -X PUT repos/o/r/pulls/2/merge",
        "gh api --method PUT repos/o/r/pulls/2/merge",
        "gh api graphql -f query=mutation{mergePullRequest}",
        "gh api graphql -F query=@merge.graphql",
    ):
        case(
            f"deny: `{command}` -- an API merge carries no base-ref check",
            True, bash_payload(command), env=env_base_develop,
        )

    # --- DENY: the merge class does not survive a wrapper or an override ---
    for command in (
        "env -u GH_CONFIG_DIR gh pr merge 2 --squash",
        "GH_TOKEN=x gh pr merge 2 --squash",
        "timeout 5 setsid sudo gh pr merge 2 --admin",
        'bash -o pipefail -c "gh pr merge 2 --admin"',
        "gh --config-dir /tmp/c pr merge 2 --squash",
    ):
        case(
            f"deny: `{command}` -- identity/config re-selection is denied "
            "whatever the wrapped command is, merge included",
            True, bash_payload(command), env=env_base_develop,
        )

    # ------------------------------------------------------------------
    # FR-02: the registered hook command must never brick a session.
    # An unreadable script (renamed file, unset $CLAUDE_PROJECT_DIR,
    # partial checkout) must degrade to exit 0 -- NOT exit 2, which
    # PreToolUse treats as a blocking error for every tool call.
    # ------------------------------------------------------------------
    def registration_case(name, project_dir, expect_denied, expect_exit=0,
                          expect_stderr=None, path_override=None):
        try:
            settings = json.load(open(SETTINGS_PATH))
            command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        except Exception as exc:  # noqa: BLE001
            results.append((name, False, False, expect_denied, -1, f"settings.json unreadable: {exc}"))
            return
        env = os.environ.copy()
        if project_dir is None:
            env.pop("CLAUDE_PROJECT_DIR", None)
        else:
            env["CLAUDE_PROJECT_DIR"] = project_dir
        if path_override is not None:
            env["PATH"] = path_override
        proc = subprocess.run(
            command, shell=True,
            input=bash_payload("git push --force origin main"),
            capture_output=True, text=True, env=env, timeout=30,
        )
        denied = is_denied(proc)
        ok = (denied == expect_denied) and (proc.returncode == expect_exit)
        if expect_stderr is not None:
            ok = ok and (expect_stderr in proc.stderr)
        detail = proc.stdout.strip() or f"stderr={proc.stderr.strip()!r}"
        results.append((name, ok, denied, expect_denied, proc.returncode, detail))

    registration_case(
        "registration: real $CLAUDE_PROJECT_DIR still denies a force-push (FR-02)",
        REPO_ROOT, True,
    )
    # FR-27 / SEC-19: degrading to exit 0 is the right DIRECTION (a hook must
    # not brick a session), but it must not be SILENT -- a session running
    # with the guard off used to be indistinguishable from a guarded one.
    NOT_ACTIVE = "PreToolUse guard NOT ACTIVE"
    registration_case(
        "registration: unreadable hook path degrades to exit 0 AND says so on stderr (FR-02/FR-27)",
        "/nonexistent-finora-project-dir", False, expect_stderr=NOT_ACTIVE,
    )
    registration_case(
        "registration: empty $CLAUDE_PROJECT_DIR degrades to exit 0 AND says so on stderr (FR-02/FR-27)",
        "", False, expect_stderr=NOT_ACTIVE,
    )
    registration_case(
        "registration: unset $CLAUDE_PROJECT_DIR degrades to exit 0 AND says so on stderr (FR-02/FR-27)",
        None, False, expect_stderr=NOT_ACTIVE,
    )
    # `python3` absent from PATH: the fifth silent-disable condition (SEC-19).
    # The PATH must still contain a shell -- the registration IS `sh -c ...`,
    # so a PATH without `sh` would test the harness, not the hook.
    no_python_bin = tempfile.mkdtemp(prefix="finora-hook-nopython-")
    cleanup_dirs.append(no_python_bin)
    real_sh = shutil.which("sh") or "/bin/sh"
    os.symlink(real_sh, os.path.join(no_python_bin, "sh"))
    if shutil.which("python3", path=no_python_bin) is None:
        registration_case(
            "registration: python3 absent from PATH degrades to exit 0 AND says so on stderr (FR-27)",
            REPO_ROOT, False, expect_stderr=NOT_ACTIVE, path_override=no_python_bin,
        )
    # Hook file present but unreadable (`chmod 000`, restrictive umask/ACL).
    chmod_dir = tempfile.mkdtemp(prefix="finora-hook-chmod-")
    cleanup_dirs.append(chmod_dir)
    os.makedirs(os.path.join(chmod_dir, ".claude", "hooks"))
    unreadable = os.path.join(chmod_dir, ".claude", "hooks", "pre_tool_use_guard.py")
    with open(unreadable, "w") as handle:
        handle.write("# placeholder\n")
    os.chmod(unreadable, 0o000)
    if not os.access(unreadable, os.R_OK):
        registration_case(
            "registration: chmod 000 hook file degrades to exit 0 AND says so on stderr (FR-27)",
            chmod_dir, False, expect_stderr=NOT_ACTIVE,
        )
    os.chmod(unreadable, 0o644)

    # FR-27: session_start_context.py must report guard liveness, so a
    # disabled guard is visible once per session and not only per tool call.
    def session_start_case(name, project_dir, expect_active):
        env = os.environ.copy()
        env["CLAUDE_PROJECT_DIR"] = project_dir
        proc = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(HERE), "session_start_context.py")],
            capture_output=True, text=True, env=env, timeout=30,
        )
        try:
            context = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        except Exception as exc:  # noqa: BLE001
            results.append((name, False, False, False, proc.returncode, f"unparseable: {exc}"))
            return
        active = "PreToolUse guard: ACTIVE" in context
        not_active = "NOT ACTIVE" in context
        ok = (proc.returncode == 0) and (active if expect_active else not_active)
        results.append((name, ok, not active, not expect_active, proc.returncode,
                        context.splitlines()[1] if len(context.splitlines()) > 1 else context))

    session_start_case(
        "session-start: reports the guard ACTIVE in a healthy checkout (FR-27)",
        REPO_ROOT, True,
    )
    session_start_case(
        "session-start: reports the guard NOT ACTIVE when it cannot be resolved (FR-27)",
        "/nonexistent-finora-project-dir", False,
    )

    # ------------------------------------------------------------------
    # Fault injection: the two INTERNAL-ERROR rows of the README's failure
    # table are asserted here rather than merely described. A guard bug on
    # the `Bash` surface must fail CLOSED; the same bug on the path surface
    # must fail OPEN with a visible note, because denying `Write` too would
    # remove the only way to repair the guard from inside the session.
    #
    # The guard is imported and one function is replaced with a raiser, so
    # this exercises the real `main()` error handling without adding any
    # fault-injection hook to the shipped script.
    # ------------------------------------------------------------------
    def fault_injection_case(name, payload, target, expect_denied,
                             expect_stderr=None):
        script = (
            "import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('guard', {HOOK_SCRIPT!r})\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "def boom(*a, **k):\n"
            "    raise RuntimeError('injected fault')\n"
            f"setattr(mod, {target!r}, boom)\n"
            "sys.exit(mod.main())\n"
        )
        proc = subprocess.run(
            [sys.executable, "-c", script], input=payload,
            capture_output=True, text=True, cwd=REPO_ROOT, timeout=30,
        )
        denied = is_denied(proc)
        ok = (denied == expect_denied) and (proc.returncode == 0)
        if expect_stderr is not None:
            ok = ok and (expect_stderr in proc.stderr)
        results.append((name, ok, denied, expect_denied, proc.returncode,
                        proc.stdout.strip() or f"stderr={proc.stderr.strip()!r}"))

    fault_injection_case(
        "fault injection: an internal error analysing a Bash command fails CLOSED",
        bash_payload("git status"), "analyze_text", True,
    )
    fault_injection_case(
        "fault injection: an internal error in PATH analysis fails OPEN with a "
        "visible stderr note, so Write/Edit can still repair the guard",
        read_payload("README.md"), "analyze_tool_paths", False,
        expect_stderr="internal error in path analysis",
    )

    # ------------------------------------------------------------------
    # settings: the `permissions.deny` block is an INDEPENDENT second layer
    # for the read side of the secret-path rule. The hook and this block
    # fail separately: an emptied or buggy hook still leaves the deny list,
    # and a deleted deny list still leaves the hook. These fixtures exist
    # because a README that claims a closure with no test behind it is how
    # SEC-25 happened.
    # ------------------------------------------------------------------
    def static_case(name, ok, detail=""):
        results.append((name, ok, False, False, 0, detail))

    try:
        settings = json.load(open(SETTINGS_PATH))
    except Exception as exc:  # noqa: BLE001
        settings = None
        static_case("settings: .claude/settings.json is valid JSON", False, str(exc))
    if settings is not None:
        static_case("settings: .claude/settings.json is valid JSON", True)
        deny_rules = settings.get("permissions", {}).get("deny", [])
        static_case(
            "settings: permissions.deny exists and is non-empty",
            isinstance(deny_rules, list) and len(deny_rules) > 0,
            f"{len(deny_rules)} rules",
        )
        for tool in ("Read", "Grep", "Glob"):
            covered = [r for r in deny_rules if r.startswith(f"{tool}(")]
            static_case(
                f"settings: permissions.deny covers {tool} on secret paths",
                len(covered) >= 10, f"{len(covered)} rules",
            )
        for needle in (".env", "*.pem", "id_rsa", "id_ed25519", ".git-credentials",
                       ".netrc", ".npmrc", "credentials.json", "secrets.yml",
                       ".aws/", ".gnupg/", ".kube/", ".config/gh/",
                       ".docker/config.json", "service-account"):
            static_case(
                f"settings: permissions.deny names the secret path family `{needle}`",
                any(needle in rule for rule in deny_rules),
            )
        static_case(
            "settings: permissions.deny does NOT over-block templates or public keys",
            not any((".example" in r) or (".sample" in r) or (".pub" in r)
                    for r in deny_rules),
        )
        static_case(
            "settings: the PreToolUse registration still wraps the guard in `sh -c` "
            "so an unreadable script cannot brick the session (FR-02)",
            settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"].startswith("sh -c"),
        )
        static_case(
            "settings: the PreToolUse hook declares an explicit timeout",
            isinstance(settings["hooks"]["PreToolUse"][0]["hooks"][0].get("timeout"), int),
        )

    for path in cleanup_dirs:
        shutil.rmtree(path, ignore_errors=True)

    # --- Report ---
    failed = [r for r in results if not r[1]]
    for name, ok, denied, expected, rc, stdout in results:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name} (denied={denied}, expected={expected}, rc={rc})")

    print(f"\n{len(results) - len(failed)}/{len(results)} fixtures passed.")
    if failed:
        print("\nFailures:")
        for name, ok, denied, expected, rc, stdout in failed:
            print(f"  - {name}: denied={denied} expected={expected} rc={rc} stdout={stdout!r}")

    # FR-27: state the limit of what a green run proves, in the output itself
    # -- not only in a README a reader may not open.
    registration_fixtures = [r for r in results if r[0].startswith(("registration:", "session-start:"))]
    print(
        f"\nSCOPE OF THIS RESULT: {len(results) - len(registration_fixtures)} of these fixtures "
        f"invoke {os.path.relpath(HOOK_SCRIPT, REPO_ROOT)} BY PATH, so they prove what the "
        "guard DECIDES, not that it is wired into your session. "
        f"Only the {len(registration_fixtures)} 'registration:'/'session-start:' fixtures exercise the "
        ".claude/settings.json command. A green run here is compatible with a "
        "session in which the guard never executes; check the SessionStart banner "
        "('PreToolUse guard: ACTIVE') for that."
    )

    # ------------------------------------------------------------------
    # Environment probe -- INFORMATIONAL ONLY. It is deliberately separated
    # from the fixtures above and does NOT affect the exit code, so the
    # suite reproduces identically for the Owner, for a fresh clone, and for
    # a future CI runner where `gh` is unauthenticated (FR-06).
    # ------------------------------------------------------------------
    print("\n--- environment probe (informational; does not affect the exit code) ---")
    if shutil.which("gh") is None:
        print("live gh identity: gh CLI not found on PATH (fixtures are unaffected)")
    else:
        try:
            probe = subprocess.run(
                ["gh", "api", "user", "--jq", ".login"],
                capture_output=True, text=True, timeout=10,
            )
            if probe.returncode == 0 and probe.stdout.strip():
                actor = probe.stdout.strip()
                note = "matches the expected ACET machine account" \
                    if actor == "acet534bot-stack" else \
                    "does NOT match 'acet534bot-stack' -- mutating gh commands will be denied"
                print(f"live gh identity: {actor} ({note})")
            else:
                print("live gh identity: unresolved (gh unauthenticated or offline)")
        except Exception as exc:  # noqa: BLE001
            print(f"live gh identity: probe failed ({exc})")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
