#!/usr/bin/env python3
"""Static validation for .claude/agents/*.md.

Standard-library only. Resolves the repository relative to this file's own
location (no machine-specific absolute path), so it runs identically on any
checkout. Exits nonzero on any failure -- safe to wire into CI or a
pre-PR check later, without assuming that's authorized yet.

Checks:
  - every role in REQUIRED_ROLES has a role file that actually EXISTS, and no
    unexpected role file is present (a validator that only iterates the files
    that happen to exist can pass after a required role is deleted -- FR-07);
  - every role file has valid frontmatter (name, description, tools);
  - `name` is unique, lowercase-hyphenated, and matches the filename stem;
  - every role file has all required Markdown sections (mission, scope,
    inputs/outputs, prohibitions, handoffs, evidence, escalation);
  - engineering-lead's `tools:` carries an explicit Agent(...) delegation
    allowlist containing exactly the subordinate roles in
    EXPECTED_SUBORDINATE_ROLES, with no self-delegation;
  - the three independent-review roles (qa-engineer, security-reviewer,
    failure-reviewer) hold no Agent(...) delegation grant and no Edit tool.

WHAT THIS VALIDATOR DOES **NOT** PROVE (FR-13). The reviewer check above is a
tool-grant-level check only. It is NOT a technical guarantee of reviewer
independence: the reviewer roles hold `Write` and `Bash`, and each of those
is a superset of `Edit` (`Write` overwrites a file wholesale; `Bash` can
`tee`, `sed -i`, or redirect into any path). Reviewer independence in this
repository is enforced by role-prompt text and by human review of the diff --
not by the tool grants. This script deliberately says so in its output rather
than printing an affirmative claim it cannot support.

Each "OK" line below is printed only when the assertion behind it actually
ran; a missing file suppresses the corresponding affirmation instead of
silently passing.

`.claude/agents/README.md` is a navigation index, not a role definition, and
is exempt from the per-role frontmatter/section checks (but still counted).
"""
import re
import sys
from pathlib import Path

AGENTS_DIR = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
AGENT_CLAUSE_RE = re.compile(r"Agent\(([^)]*)\)")

INDEX_FILES = {"README.md"}

LEAD_NAME = "engineering-lead"
REVIEWER_NAMES = {"qa-engineer", "security-reviewer", "failure-reviewer"}

# Every role BOOT-001 installed, minus engineering-lead itself -- the exact
# allowlist required on engineering-lead's `tools:` Agent(...) clause.
#
# This is a DECLARED required list, deliberately not derived from whatever
# files happen to be on disk. Adding or removing a role is a governance
# change: update this list AND engineering-lead's Agent(...) allowlist in the
# same, work-order-authorized change, so a role cannot silently disappear.
EXPECTED_SUBORDINATE_ROLES = {
    "project-scribe", "requirements-engineer", "financial-domain-analyst",
    "solution-architect", "ux-designer", "backend-engineer",
    "frontend-engineer", "sync-reliability-engineer", "platform-engineer",
    "qa-engineer", "security-reviewer", "failure-reviewer",
}

# The full set of role definitions that must exist on disk.
REQUIRED_ROLES = {LEAD_NAME} | EXPECTED_SUBORDINATE_ROLES

REQUIRED_SECTIONS = [
    "## Mission", "## In scope", "## Out of scope", "## Required inputs",
    "## Required outputs", "## Prohibitions", "## Handoff rules",
    "## Evidence requirements", "## Escalation triggers",
]


def main():
    presence_errors = []
    content_errors = []
    delegation_errors = []
    reviewer_errors = []

    names = {}
    role_fields = {}

    all_agent_files = sorted(AGENTS_DIR.glob("*.md"))
    if not all_agent_files:
        print(f"No agent files found under {AGENTS_DIR} -- refusing to report a false pass.")
        return 1

    role_files = [f for f in all_agent_files if f.name not in INDEX_FILES]
    index_files = [f for f in all_agent_files if f.name in INDEX_FILES]
    discovered_stems = {f.stem for f in role_files}

    # --- Presence: every REQUIRED_ROLES file must actually exist (FR-07) ---
    for missing in sorted(REQUIRED_ROLES - discovered_stems):
        presence_errors.append(
            f"required role file '{missing}.md' is MISSING from {AGENTS_DIR} -- "
            "the control it defines does not exist in this checkout"
        )
    for unexpected in sorted(discovered_stems - REQUIRED_ROLES):
        presence_errors.append(
            f"unexpected role file '{unexpected}.md' is present but not in REQUIRED_ROLES -- "
            "if this role is intended, add it to REQUIRED_ROLES/EXPECTED_SUBORDINATE_ROLES "
            "here and to engineering-lead's Agent(...) allowlist, under an approved work order"
        )

    for f in role_files:
        text = f.read_text()
        if not text.startswith("---\n"):
            content_errors.append(f"{f.name}: missing frontmatter opening '---'")
            continue
        end = text.find("\n---\n", 4)
        if end == -1:
            content_errors.append(f"{f.name}: missing frontmatter closing '---'")
            continue
        fm = text[4:end]
        fields = {}
        for line in fm.splitlines():
            if not line.strip():
                continue
            if ":" not in line:
                content_errors.append(f"{f.name}: malformed frontmatter line: {line!r}")
                continue
            key, _, val = line.partition(":")
            fields[key.strip()] = val.strip()

        for required in ("name", "description", "tools"):
            if required not in fields or not fields[required]:
                content_errors.append(f"{f.name}: missing required frontmatter field '{required}'")

        name = fields.get("name", "")
        if name and not NAME_RE.match(name):
            content_errors.append(f"{f.name}: name '{name}' is not lowercase-hyphenated")
        if name:
            if name in names:
                content_errors.append(f"{f.name}: duplicate name '{name}' also used by {names[name]}")
            names[name] = f.name
            role_fields[name] = fields
        expected_name = f.stem
        if name != expected_name:
            content_errors.append(f"{f.name}: name '{name}' does not match filename stem '{expected_name}'")

        body = text[end + 5:]
        for section in REQUIRED_SECTIONS:
            if section not in body:
                content_errors.append(f"{f.name}: missing required section '{section}'")

    # The declared `name:` values must also cover exactly the required set --
    # a file can exist under the right filename with the wrong role name.
    for missing_name in sorted(REQUIRED_ROLES - set(names)):
        presence_errors.append(
            f"no role file declares the required role name '{missing_name}'"
        )

    # --- Engineering Lead delegation allowlist ---
    delegation_ran = False
    if LEAD_NAME not in role_fields:
        delegation_errors.append(f"delegation check: '{LEAD_NAME}' role file not found")
    else:
        delegation_ran = True
        lead_tools = role_fields[LEAD_NAME].get("tools", "")
        m = AGENT_CLAUSE_RE.search(lead_tools)
        if not m:
            delegation_errors.append(
                f"{LEAD_NAME}.md: tools frontmatter has no Agent(...) delegation allowlist"
            )
        else:
            delegates = {d.strip() for d in m.group(1).split(",") if d.strip()}

            missing = EXPECTED_SUBORDINATE_ROLES - delegates
            if missing:
                delegation_errors.append(
                    f"{LEAD_NAME}.md: Agent(...) allowlist is missing role(s): {sorted(missing)}"
                )

            extra = delegates - EXPECTED_SUBORDINATE_ROLES
            if extra:
                delegation_errors.append(
                    f"{LEAD_NAME}.md: Agent(...) allowlist has unexpected role(s): {sorted(extra)}"
                )

            if LEAD_NAME in delegates:
                delegation_errors.append(
                    f"{LEAD_NAME}.md: Agent(...) allowlist includes '{LEAD_NAME}' itself -- "
                    "self-delegation must not be permitted"
                )

    # --- Reviewer tool grants: no delegation power, no Edit ---
    reviewers_checked = set()
    for reviewer in sorted(REVIEWER_NAMES):
        if reviewer not in role_fields:
            reviewer_errors.append(f"reviewer role '{reviewer}' not found -- its check did NOT run")
            continue
        reviewers_checked.add(reviewer)
        reviewer_tools = role_fields[reviewer].get("tools", "")
        if AGENT_CLAUSE_RE.search(reviewer_tools):
            reviewer_errors.append(
                f"{reviewer}.md: reviewer role must not hold an Agent(...) delegation grant "
                "-- it would let a reviewer sub-delegate the work it is reviewing"
            )
        tool_list = [t.strip() for t in reviewer_tools.split(",")]
        if "Edit" in tool_list:
            reviewer_errors.append(
                f"{reviewer}.md: reviewer role holds 'Edit' -- reviewers report findings, "
                "they do not edit the work under review"
            )

    errors = presence_errors + content_errors + delegation_errors + reviewer_errors

    print(
        f"Checked {len(all_agent_files)} files in .claude/agents/ "
        f"({len(role_files)} role definitions + {len(index_files)} index page), "
        f"{len(names)} unique role names."
    )

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    # Every affirmation below is printed only because its assertion ran and passed.
    print(
        f"Role inventory OK: all {len(REQUIRED_ROLES)} required role files exist and "
        "no unexpected role file is present."
    )
    print(f"Frontmatter/sections OK for all {len(role_files)} role definitions.")
    if delegation_ran:
        print(
            f"Delegation allowlist OK: {LEAD_NAME} -> exactly the "
            f"{len(EXPECTED_SUBORDINATE_ROLES)} required subordinate roles, no self-delegation."
        )
    if reviewers_checked == REVIEWER_NAMES:
        print(
            f"Reviewer tool grants OK (tool-grant level only): "
            f"{', '.join(sorted(REVIEWER_NAMES))} hold no Agent(...) grant and no Edit tool."
        )
        print(
            "  NOTE: this is NOT a technical guarantee of reviewer independence. Those "
            "roles hold Write and Bash, each of which can modify any file, so withholding "
            "Edit changes nothing technically. Independence is enforced by role prompts "
            "and by a human reading the diff."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
