#!/usr/bin/env python3
"""SessionStart hook: fast context/status check for Finora.

Stdlib-only (json, os, shutil, subprocess, sys). No third-party dependencies.
Never blocks a session: on any internal error it prints a warning and
exits 0, since a SessionStart hook is informational, not an enforcement
point (enforcement lives in the PreToolUse hook and GitHub rules).

It does, however, report whether the PreToolUse guard is actually
resolvable (FR-27 / SEC-19). The registration degrades to `exit 0` when the
guard script is unreadable or `python3` is missing -- which is the right
direction, because a hook must not brick a session -- but that made a fully
unguarded session look exactly like a guarded one from the inside. This
banner is the once-per-session liveness signal; the registration wrapper
also prints a per-call warning on stderr.
"""

import json
import os
import shutil
import subprocess
import sys

EXPECTED_ACTOR = "acet534bot-stack"
PROTECTED_BRANCHES = {"main", "develop"}
GUARD_RELPATH = os.path.join(".claude", "hooks", "pre_tool_use_guard.py")
SETTINGS_RELPATH = os.path.join(".claude", "settings.json")


def run(cmd, timeout=5):
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except (OSError, subprocess.SubprocessError):
        return 1, "", "command failed to execute"


def get_branch():
    if shutil.which("git") is None:
        return None
    code, out, _ = run(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    if code != 0 or not out:
        return None
    return out


def get_git_status_summary():
    if shutil.which("git") is None:
        return None
    code, out, _ = run(["git", "status", "--porcelain"])
    if code != 0:
        return None
    if not out:
        return "clean"
    return f"{len(out.splitlines())} uncommitted change(s)"


def get_gh_actor():
    if shutil.which("gh") is None:
        return None, "gh CLI not found on PATH"
    code, out, err = run(["gh", "api", "user", "--jq", ".login"], timeout=10)
    if code != 0:
        return None, err or "gh api user failed"
    return out, None


def project_dir():
    """The directory the hook registration resolves against."""
    env_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if env_dir:
        return env_dir, "CLAUDE_PROJECT_DIR"
    # Fall back to this script's own location so the report is still useful
    # when the variable is missing -- and say which source was used, since a
    # missing CLAUDE_PROJECT_DIR is itself the condition that disables the
    # PreToolUse guard.
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here)), "script location (CLAUDE_PROJECT_DIR unset)"


def guard_liveness():
    """Return (is_active, [detail lines]) for the PreToolUse guard."""
    root, source = project_dir()
    problems = []
    guard_path = os.path.join(root, GUARD_RELPATH)
    if not os.access(guard_path, os.R_OK):
        problems.append(f"hook script is not readable at {guard_path}")
    if shutil.which("python3") is None:
        problems.append("python3 is not on PATH, so the registration exits 0 without running")
    if source != "CLAUDE_PROJECT_DIR":
        problems.append(
            "CLAUDE_PROJECT_DIR is not set in this environment; the registered "
            "command resolves the hook path from it"
        )
    settings_path = os.path.join(root, SETTINGS_RELPATH)
    try:
        with open(settings_path) as handle:
            settings = json.load(handle)
        registered = json.dumps(settings.get("hooks", {}).get("PreToolUse", []))
        if "pre_tool_use_guard.py" not in registered:
            problems.append(
                f"{SETTINGS_RELPATH} no longer registers pre_tool_use_guard.py for PreToolUse"
            )
    except Exception as exc:  # noqa: BLE001
        problems.append(f"{SETTINGS_RELPATH} could not be read ({exc})")
    return (not problems), problems


def main():
    lines = ["Finora session context:"]

    active, problems = guard_liveness()
    if active:
        lines.append("- PreToolUse guard: ACTIVE (script readable, python3 present, registered)")
    else:
        lines.append("- PreToolUse guard: *** NOT ACTIVE — LOCAL ENFORCEMENT IS OFF ***")
        for problem in problems:
            lines.append(f"  WARNING: {problem}")
        lines.append(
            "  Every rule in .claude/hooks/README.md is unenforced locally until this "
            "is fixed. Only GitHub branch protection still applies. Do not treat a "
            "green fixture run as evidence that the guard is running: the suite "
            "invokes the script by path and bypasses this registration."
        )

    branch = get_branch()
    if branch is None:
        lines.append("- branch: unknown (git unavailable or not a repository)")
    else:
        lines.append(f"- branch: {branch}")
        if branch in PROTECTED_BRANCHES:
            lines.append(
                f"  WARNING: '{branch}' is a protected branch. Never commit or "
                "push directly here — see CLAUDE.md section 3."
            )

    status = get_git_status_summary()
    if status is not None:
        lines.append(f"- working tree: {status}")

    actor, actor_err = get_gh_actor()
    if actor is None:
        lines.append(f"- GitHub identity: unverified ({actor_err})")
        lines.append(
            "  Mutating GitHub operations will be blocked until identity is "
            f"verified as '{EXPECTED_ACTOR}'."
        )
    elif actor != EXPECTED_ACTOR:
        lines.append(f"- GitHub identity: '{actor}' (expected '{EXPECTED_ACTOR}')")
        lines.append(
            "  WARNING: unexpected GitHub actor. Mutating operations should be "
            "treated as unauthorized until this is resolved."
        )
    else:
        lines.append(f"- GitHub identity: {actor} (verified)")

    lines.append("- Source of truth: CLAUDE.md, then docs/decisions/, docs/work-orders/.")

    payload = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "\n".join(lines),
        }
    }
    print(json.dumps(payload))
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - SessionStart must never crash a session
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "SessionStart",
                        "additionalContext": f"Finora session-start hook error (non-fatal): {exc}",
                    }
                }
            )
        )
        sys.exit(0)
