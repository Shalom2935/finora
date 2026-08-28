#!/usr/bin/env python3
"""PreToolUse safety hook for Finora -- fail-closed ALLOWLIST architecture.

Local defense-in-depth ONLY. It is not a security boundary: it runs inside the
same environment as the agent it guards, it inspects a *description* of a
proposed command rather than the process that will eventually run, and a
determined local actor can bypass it. The real, server-enforced boundary is
GitHub branch protection and repository rules. See `.claude/hooks/README.md`
for the explicit separation between server-enforced protection and this local
control.

Stdlib-only (json, os, re, shlex, shutil, subprocess, sys, time).

-------------------------------------------------------------------------
WHY THIS FILE LOOKS THE WAY IT DOES
-------------------------------------------------------------------------
Three independent review cycles defeated three successive *denylists* of
dangerous option spellings:

  cycle 1  wrapper binaries (`env`, `nice`, ...) made every rule inert;
  cycle 2  `timeout` / `xargs` were outside the wrapper allowlist;
  cycle 3  `-fu`, `--al`, `--har`, `--forc`, `query=@file` were spellings
           nobody had enumerated.

Each fix was a longer list, and each list was defeated by a spelling that was
not on it. Enumerating badness does not converge, so this file does not try.

The model is INVERTED. Five RESTRICTED FAMILIES -- git, GitHub CLI,
credentials, deployment, publication -- are DENY BY DEFAULT. A command in a
restricted family is allowed only when it matches an explicitly supported
argv grammar:

  * one simple command, with an explicit per-subcommand option table;
  * every option must match a table entry EXACTLY -- an unknown option, an
    abbreviated long option (`--al`, `--forc`, `--har`, `--force-w`), or a
    bundled short group containing an unknown letter (`-fu`, `-qf`) is a
    parse failure and therefore a DENIAL, not an unmatched rule;
  * unknown subcommands are denied, so an alias defined outside the guard
    (`git pf`) has no path through;
  * wrappers, nested shells, substitutions and multi-command syntax are
    handled structurally, not by naming the wrappers.

The consequence is the property the previous three designs lacked: a spelling
nobody thought of fails CLOSED **by construction**, because it is not in the
allowlist. Nothing here needs to predict the next spelling.

The allowlist applies to the five restricted families ONLY. `grep`, `rg`,
`find`, `ls`, `cat`, `python3`, `jq`, `sed`, `awk`, `rm`, `mkdir`, ... are
untouched; turning this into a global allowlist would break ordinary work
without adding protection, since a `Bash` grant is already arbitrary code
execution.

-------------------------------------------------------------------------
POSITION, AND WHY A MENTION IS NOT AN INVOCATION
-------------------------------------------------------------------------
A restricted-family binary is recognised in COMMAND POSITION:

  * token 0 of a simple command (after any `VAR=value` prefix), matched on
    its basename, so `/usr/bin/terraform apply` is caught;
  * any later token that is a BARE family name (no `/`) or an explicit
    executable path (`/x`, `./x`, `../x`, `~/x`) AND is followed by at least
    one more token -- that is the wrapper shape (`timeout 30 git push ...`,
    `sudo aws s3 ls`, `npx vercel --prod`), caught without naming a single
    wrapper.

A family name as the LAST token of a non-family command is a MENTION and is
allowed: `which terraform`, `command -v aws`, `echo 'terraform'`,
`printf '%s\\n' terraform`, `man git`, `ls -la git`. A family name inside a
path operand is a mention too: `git add infra/terraform`, `ls docs/aws`,
`mkdir -p infra/terraform`, `rm -rf build/vercel`, `git mv src/render
src/renderer`. Both classes were false positives in cycle 3 (SEC-29, FR-33);
they are now allowed by construction rather than by exception.

-------------------------------------------------------------------------
BOUNDS (all fail CLOSED)
-------------------------------------------------------------------------
Input size, per-line length, token count, family-slice count, heredoc
terminator search and total analysis wall-clock are ALL bounded up front.
"I could not finish analysing this" is a denial, never an allow, and the
bound is reached long before the hook's declared timeout.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

EXPECTED_ACTOR = "acet534bot-stack"
PROTECTED_BRANCHES = {"main", "develop"}
HOOK_TAG = "[Finora PreToolUse guard]"

# Work branches are `wo/<WORK-ORDER-ID>-<slug>` (CLAUDE.md section 3). This is
# a PATTERN, never a hardcoded branch name.
WORK_BRANCH_RE = re.compile(r"^wo/[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9._-]+)*$")
REMOTE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

# ---------------------------------------------------------------------------
# Analysis bounds. Every one of them fails CLOSED (SEC-27 / FR-32): the
# previous version bounded line ABSORPTION only, and three other cost curves
# (heredoc terminator scan, positional re-slicing, single-token shlex cost)
# still crossed the declared 20 s hook timeout, which converts a correct
# denial into no decision at all.
# ---------------------------------------------------------------------------
MAX_PARSE_DEPTH = 4
MAX_ABSORB_LINES = 60
MAX_ABSORB_CHARS = 40000
MAX_COMMAND_CHARS = 120000      # whole tool_input.command
MAX_LINE_CHARS = 20000          # one logical line (shlex is quadratic in token length)
MAX_LINES = 8000
MAX_TOKENS_PER_COMMAND = 2000   # tokens in one simple command
MAX_FAMILY_SLICES = 64          # restricted-family slices classified per simple command
MAX_HEREDOC_OPENERS = 200
MAX_ANALYSIS_SECONDS = 5.0      # wall clock for parsing+classification only

ESCALATION_NOTE = (
    "If this is a false positive on a legitimately authorized action, open a decision "
    "request per docs/governance/escalation-policy.md and have the work order amended "
    "-- do not rephrase the command to get around this guard."
)


def deny_reason(rule, alternative=None):
    """Build an actionable denial string: rule + alternative + escalation route."""
    parts = [rule.strip()]
    if alternative:
        parts.append(f"Sanctioned alternative: {alternative.strip()}")
    parts.append(ESCALATION_NOTE)
    return " ".join(parts)


def basename(token):
    return token.rsplit("/", 1)[-1] if token else ""


# ---------------------------------------------------------------------------
# Analysis budget
# ---------------------------------------------------------------------------

_BUDGET = {"deadline": None}


def start_budget():
    _BUDGET["deadline"] = time.monotonic() + MAX_ANALYSIS_SECONDS


def budget_exceeded():
    deadline = _BUDGET["deadline"]
    return deadline is not None and time.monotonic() > deadline


def budget_denial():
    return deny_reason(
        f"the guard's analysis budget ({MAX_ANALYSIS_SECONDS:.0f}s) was exhausted before "
        "this command could be classified, so the policy rules were not all evaluated. "
        "'I could not finish analysing this' is treated exactly like 'I could not parse "
        "this': denied, not allowed. The budget expires well inside the hook's declared "
        "timeout, so a denial is always delivered.",
        "split the command into separate, smaller tool calls, or write a long payload to "
        "a file with the Write tool and pass the path.",
    )


def oversize_denial(what, limit, actual):
    return deny_reason(
        f"this command exceeds the guard's {what} bound ({actual} > {limit}), so it is "
        "denied without being analysed. Unbounded input is how a correct denial becomes "
        "no decision at all: the guard would otherwise still be parsing when its declared "
        "timeout killed it, and a tool call that receives no decision is not blocked.",
        "write long content to a file with the Write tool instead of embedding it in a "
        "shell command, and split long chains into separate tool calls.",
    )


# ---------------------------------------------------------------------------
# IDENTITY_ENV_VARS -- identity / config-selection variables.
#
# Setting, unsetting, or overriding any of these re-selects *which* GitHub or
# Git identity (and which configuration) a subsequent command runs as. The
# guard verifies identity in its OWN environment and therefore cannot vouch
# for a command that changes that environment.
#
# AMENDABLE ONLY BY AN APPROVED WORK ORDER + ADR (docs/decisions/).
# ---------------------------------------------------------------------------
IDENTITY_ENV_VARS = {
    "GH_CONFIG_DIR",
    "GH_TOKEN",
    "GITHUB_TOKEN",
    "GH_ENTERPRISE_TOKEN",
    "GITHUB_ENTERPRISE_TOKEN",
    "GH_HOST",
    "GIT_CONFIG",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_SYSTEM",
    "GIT_CONFIG_COUNT",
    "GIT_CONFIG_PARAMETERS",
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_SSH_COMMAND",
    "GIT_ASKPASS",
    "SSH_ASKPASS",
    "HOME",
    "XDG_CONFIG_HOME",
}

IDENTITY_ENV_VAR_PATTERNS = [
    re.compile(r"^GIT_CONFIG_(KEY|VALUE)_\d+$"),
]

# `git -c <key>=<value>` keys that re-select credentials/transport identity.
SENSITIVE_GIT_CONFIG_PREFIXES = (
    "credential.",
    "http.extraheader",
    "core.sshcommand",
    "core.askpass",
    "core.editor",
    "core.pager.",
    "url.",
    "include.path",
    "includeif.",
    "protocol.",
    "safe.directory",
    "alias.",
    "uploadpack.",
    "receivepack.",
)

# ---------------------------------------------------------------------------
# The five restricted families. Membership is by BINARY NAME in command
# position. Anything in a restricted family that is not explicitly allowed by
# the grammars below is DENIED.
#
# AMENDABLE ONLY BY AN APPROVED WORK ORDER + ADR. This is the deliberate,
# reviewable seam for the CI/status-check work order announced in issue #1
# section 7: it must widen these tables explicitly, with an ADR recording the
# scope, rather than an implementer quietly loosening the parser.
# ---------------------------------------------------------------------------
FAMILY_GIT = "git"
FAMILY_GH = "gh"
FAMILY_CREDENTIAL = "credentials"
FAMILY_DEPLOY = "deployment"
FAMILY_PUBLICATION = "publication"

DEPLOY_BINARIES = {
    "vercel", "netlify", "flyctl", "fly", "heroku", "railway", "render",
    "serverless", "sls", "sam", "cdk", "pulumi", "terraform", "terragrunt",
    "ansible", "ansible-playbook", "kubectl", "kubeadm", "helm", "eb",
    "gcloud", "az", "aws", "firebase", "doctl", "linode-cli", "openstack",
}

# Container/artifact publication tooling. No current work order authorizes
# building or publishing an image or package, so the whole binary is denied
# in command position (not just its `push` verb).
PUBLICATION_BINARIES = {
    "docker", "docker-compose", "podman", "nerdctl", "skopeo", "buildah",
    "oras", "twine", "crane",
}

# Package managers are NOT wholesale-restricted -- `npm test` must keep
# working for a future work order. They enter the publication family only on
# a publication/authentication verb. This is a coarse, deliberately DISCLOSED
# trigger, not a claim of completeness; see README "What this guard does NOT
# protect against".
PACKAGE_MANAGERS = {
    "npm", "pnpm", "yarn", "bun", "cargo", "gem", "poetry", "mvn", "gradle",
    "dotnet", "nuget", "composer",
}
PACKAGE_PUBLICATION_VERBS = {
    "publish", "login", "logout", "adduser", "add-user", "token", "unpublish",
    "deprecate", "owner", "access", "dist-tag", "push", "deploy", "release",
    "upload",
}

# Credential-material tooling. Deliberately NOT including generic words such
# as `pass` or `security`: a family list that collides with English is how
# cycle 3's SEC-29 false positives happened.
CREDENTIAL_BINARIES = {
    "secret-tool", "keyring", "gh-token",
    "git-credential-store", "git-credential-cache", "git-credential-libsecret",
    "git-credential-manager", "git-credential-manager-core",
    "git-credential-osxkeychain", "git-credential-wincred",
    "docker-credential-desktop", "docker-credential-secretservice",
    "docker-credential-pass", "docker-credential-ecr-login",
}


def family_of(name):
    """Restricted family of a binary basename, or None."""
    if name == "git":
        return FAMILY_GIT
    if name == "gh":
        return FAMILY_GH
    if name in DEPLOY_BINARIES:
        return FAMILY_DEPLOY
    if name in PUBLICATION_BINARIES:
        return FAMILY_PUBLICATION
    if name in CREDENTIAL_BINARIES:
        return FAMILY_CREDENTIAL
    return None


CHAIN_OPERATORS = {"&&", "||", ";", "|", "&", ";;", "|&", "(", ")"}
READ_REDIRECTIONS = {"<", "<<<"}
WRITE_REDIRECTIONS = {">", ">>", ">|", ">&", "&>", "&>>", "<>"}
HEREDOC_REDIRECTIONS = {"<<", "<<-"}

SHELL_BINARIES = {"sh", "bash", "zsh", "dash", "ksh", "ash", "busybox"}
SHELL_VALUE_OPTS = {"-o", "+o", "-O", "+O", "--rcfile", "--init-file"}
DASH_C_COMMAND_BINARIES = {"script", "su", "runuser", "doas"}
COMMAND_STRING_POSITIONAL_BINARIES = {"watch", "eval"}
ALIAS_DEFINING_BUILTINS = {"alias"}
ENV_MUTATING_BUILTINS = {"unset", "export", "declare", "typeset", "setenv"}

ENV_ASSIGN_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.DOTALL)
IFS_SPLIT_RE = re.compile(r"\$\{IFS\}|\$IFS(?![A-Za-z0-9_])")

# Paths that look like secrets. `.pub` public keys are deliberately NOT
# matched -- SEC-08 was a confirmed false positive and must not regress.
SECRET_PATH_PATTERNS = [
    re.compile(r"(^|/)\.env(\.[^/]*)?$"),
    re.compile(r"(^|/)id_rsa$"),
    re.compile(r"(^|/)id_ed25519$"),
    re.compile(r"(^|/)id_ecdsa$"),
    re.compile(r"(^|/)id_dsa$"),
    re.compile(r"\.pem$"),
    re.compile(r"\.pfx$"),
    re.compile(r"\.p12$"),
    re.compile(r"(^|/)credentials(\.json)?$"),
    re.compile(r"(^|/)secrets\.(ya?ml|json)$"),
    re.compile(r"(^|/)\.npmrc$"),
    re.compile(r"(^|/)\.netrc$"),
    re.compile(r"service[-_]account.*\.json$"),
    re.compile(r"(^|/)\.git/config$"),
    re.compile(r"(^|/)\.git-credentials$"),
    re.compile(r"(^|/)gh/hosts\.(ya?ml|json)$"),
    re.compile(r"(^|/)\.ssh(/|$)"),
    re.compile(r"(^|/)\.aws(/|$)"),
    re.compile(r"(^|/)\.gnupg(/|$)"),
    re.compile(r"(^|/)\.config/gh(/|$)"),
    re.compile(r"(^|/)\.docker/config\.json$"),
    re.compile(r"(^|/)\.kube(/|$)"),
]

SECRET_PATH_EXEMPT_SUFFIXES = (".example", ".sample", ".template", ".dist", ".pub")

# A git `<rev>:<path>` operand names a BLOB, and `git show HEAD:.env` prints
# that blob straight to stdout. Every pattern above anchors on `(^|/)`, so the
# whole operand never matches -- `HEAD:.env` is not `.env` -- and the operand
# scan used to walk straight past it. This splits off the PATH portion of the
# three revspec spellings git accepts (`<rev>:<path>`, `:<path>` for the index,
# `:<stage>:<path>` for a conflict stage) so the SAME pattern list and the SAME
# `.example`/`.pub` exemptions apply to it.
#
# `<path>` must be genuinely path-shaped -- no whitespace, no further colon,
# and not starting with `/` -- because colons are ordinary in legitimate
# operands. A URL (`https://…`, whose post-colon part starts with `//`) and a
# commit-message search (`:/text`) both fail that shape and are untouched; a
# refspec (`wo/a:wo/b`) matches the shape but its right side is a ref that no
# secret pattern matches, and `git push` is not one of the subcommands scanned.
GIT_REVSPEC_PATH_RE = re.compile(
    r"^[^\s:]*(?::[0-3])?:(?!/)(?P<path>[^\s:]+)$"
)

CONTENT_REVEALING_COMMANDS = {
    "cat", "less", "more", "head", "tail", "tac", "grep", "egrep", "fgrep",
    "rg", "ag", "bat", "strings", "xxd", "od", "hexdump", "cp", "scp",
    "rsync", "curl", "wget", "base64", "openssl", "sed", "awk", "python",
    "python3", "node", "perl", "ruby", "php", "jq", "yq", "diff", "vi",
    "vim", "nano", "emacs", "code", "dd", "source", ".", "tar", "zip",
    "gzip", "bzip2", "xz", "7z", "shasum", "md5sum", "sha1sum", "sha256sum",
}

WRITE_ARG_COMMANDS = {"tee", "install", "truncate", "mv", "ln"}

# Commands whose first non-option operand is a PATTERN or SCRIPT, not a path
# or a command (FR-29): `grep -rn terraform docs/` searches for a word.
PATTERN_FIRST_OPERAND_COMMANDS = {
    "grep", "egrep", "fgrep", "rg", "ag", "ack", "sed", "awk", "gawk", "nawk",
}
PATTERN_VALUE_FLAGS = {
    "-e", "--regexp", "-f", "--file", "--include", "--exclude",
    "--include-dir", "--exclude-dir", "-g", "--glob", "--expression",
    "-name", "-iname", "-path", "-ipath", "-regex", "-iregex",
}
INTERPRETER_COMMANDS = {"python", "python3", "node", "perl", "ruby", "php"}
INTERPRETER_VALUE_FLAGS = {"-c", "-e", "--command", "--eval"}
PATTERN_SCAN_HEADS = (
    PATTERN_FIRST_OPERAND_COMMANDS | INTERPRETER_COMMANDS | {"find"}
)

# High-confidence patterns used ONLY to enrich the message when a line cannot
# be tokenized. They never allow anything; unparseable input is denied either
# way.
UNPARSEABLE_HIGH_CONFIDENCE = [
    (re.compile(r"\bpush\b[^\n]*(--force|--force-with-lease|\s-\w*f\b)"), "a force-push"),
    (re.compile(r"\bpush\b[^\n]*\b(main|develop)\b"), "a push touching a protected branch"),
    (re.compile(r"\bpush\b[^\n]*--(all|branches|mirror)\b"),
     "a push of every local branch"),
    (re.compile(r"\breset\b[^\n]*--hard"), "a destructive `git reset --hard`"),
    (re.compile(r"\bclean\b[^\n]*\s-\w*f\b"), "a destructive `git clean -f`"),
    (re.compile(r"\bpr\s+merge\b"), "a pull-request merge"),
    (re.compile(r"\bcredential\s+(fill|approve|reject)\b"), "a git credential operation"),
    (re.compile(r"\bauth\s+token\b"), "a credential disclosure"),
    (re.compile(r"\bauth\s+(switch|login|logout|refresh|setup-git)\b"),
     "a GitHub identity re-selection"),
    (re.compile(r"\bfilter-branch\b|\breflog\s+expire\b"), "a history rewrite"),
    (re.compile(r"\bgraphql\b"), "a GraphQL API call"),
    (re.compile(r"\b(" + "|".join(sorted(IDENTITY_ENV_VARS)) + r")\b"),
     "an identity/config-selection environment variable"),
    (re.compile(r"\b(" + "|".join(sorted(DEPLOY_BINARIES)) + r")\b"),
     "a deployment/cloud-provisioning tool"),
]

_PROBE_CACHE = {}


def run(cmd, timeout=8):
    # No `cwd` parameter: the repository a git probe targets is selected with
    # the `-C`/`--git-dir` context built by parse_git_globals, so a second,
    # unused mechanism for the same thing would only be a way to disagree.
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return 1, "", str(exc)


def _cached(key, producer):
    if key not in _PROBE_CACHE:
        _PROBE_CACHE[key] = producer()
    return _PROBE_CACHE[key]


# ---------------------------------------------------------------------------
# Secret-path matching
# ---------------------------------------------------------------------------

def matches_secret_path(candidate):
    if not candidate:
        return False
    base = candidate.rstrip("/").rsplit("/", 1)[-1]
    if base.endswith(SECRET_PATH_EXEMPT_SUFFIXES):
        return False
    return any(pattern.search(candidate) for pattern in SECRET_PATH_PATTERNS)


def secret_revspec_path(candidate):
    """Path portion of a git `<rev>:<path>` operand that names a secret.

    Returns that path when the operand is one of git's revspec spellings AND
    the path matches the secret-path rules; otherwise None. The exemptions are
    reused rather than re-implemented, so `HEAD:.env.example` (FR-18) and
    `HEAD:id_rsa.pub` (SEC-08) return None exactly as `.env.example` and
    `id_rsa.pub` do.
    """
    if not candidate or ":" not in candidate:
        return None
    match = GIT_REVSPEC_PATH_RE.match(candidate)
    if not match:
        return None
    path = match.group("path")
    return path if matches_secret_path(path) else None


def strip_value(token):
    stripped = token.strip("'\"")
    stripped = stripped.lstrip("@")
    if "=" in stripped and not stripped.startswith("-"):
        stripped = stripped.split("=", 1)[1].lstrip("@")
    return stripped


def secret_read_denial(path):
    return deny_reason(
        f"reading likely-secret path '{path}' is blocked "
        "(docs/security/secrets-policy.md).",
        "read the committed `.example`/`.sample` template instead, or ask the Owner "
        "for the value through a channel that is not the repository.",
    )


def secret_write_denial(path):
    return deny_reason(
        f"writing to likely-secret path '{path}' is blocked "
        "(docs/security/secrets-policy.md); a secret must never be created or "
        "overwritten by an agent.",
        "write a `.example` template with placeholder values instead.",
    )


# ---------------------------------------------------------------------------
# Command-substitution extraction (recursive, not blanket-denied): the
# mandated draft-PR idiom `--body "$(cat body.md)"` must stay allowed.
# ---------------------------------------------------------------------------

SUBST_PLACEHOLDER = "FINORA_CMD_SUBST"


def extract_command_substitutions(line):
    """Return (line_with_placeholders, [inner_command_strings])."""
    inners = []
    out = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "\\" and i + 1 < n:
            out.append(line[i:i + 2])
            i += 2
            continue
        if ch == "$" and i + 1 < n and line[i + 1] == "(":
            depth = 0
            j = i + 1
            closing = -1
            while j < n:
                if line[j] == "(":
                    depth += 1
                elif line[j] == ")":
                    depth -= 1
                    if depth == 0:
                        closing = j
                        break
                j += 1
            if closing == -1:
                inners.append(line[i + 2:])
                out.append(SUBST_PLACEHOLDER)
                break
            inner = line[i + 2:closing]
            if not inner.startswith("("):        # `$(( ))` is arithmetic
                inners.append(inner)
            out.append(SUBST_PLACEHOLDER)
            i = closing + 1
            continue
        if ch == "`":
            closing = line.find("`", i + 1)
            if closing == -1:
                inners.append(line[i + 1:])
                out.append(SUBST_PLACEHOLDER)
                break
            inners.append(line[i + 1:closing])
            out.append(SUBST_PLACEHOLDER)
            i = closing + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), inners


# ---------------------------------------------------------------------------
# Heredocs. A body fed to a file/interpreter is DATA; a body fed to a SHELL is
# a command list and is re-parsed. The terminator search is BOUNDED (SEC-27).
# ---------------------------------------------------------------------------

HEREDOC_RE = re.compile(
    r"<<-?\s*(?:(['\"])([A-Za-z_][A-Za-z0-9_.\-]*)\1|([A-Za-z_][A-Za-z0-9_.\-]*))"
)


def _inside_quotes(text):
    single = 0
    double = 0
    i = 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "'" and double % 2 == 0:
            single += 1
        elif c == '"' and single % 2 == 0:
            double += 1
        i += 1
    return (single % 2 == 1) or (double % 2 == 1)


def _line_feeds_a_shell(line):
    for raw in re.split(r"[\s|;&()<>]+", line):
        if not raw:
            continue
        if basename(raw.strip("\"'")) in SHELL_BINARIES:
            return True
    return False


def strip_heredoc_bodies(command):
    """Return (lines_without_heredoc_bodies, [shell_bodies], error_or_None)."""
    lines = command.splitlines()
    kept = []
    shell_bodies = []
    openers = 0
    i = 0
    while i < len(lines):
        if budget_exceeded():
            return kept, shell_bodies, budget_denial()
        line = lines[i]
        kept.append(line)
        i += 1
        delimiters = []
        for match in HEREDOC_RE.finditer(line):
            if _inside_quotes(line[:match.start()]):
                continue
            delimiters.append(match.group(2) or match.group(3))
        feeds_shell = _line_feeds_a_shell(line) if delimiters else False
        for delimiter in delimiters:
            openers += 1
            if openers > MAX_HEREDOC_OPENERS:
                return kept, shell_bodies, oversize_denial(
                    "heredoc-opener", MAX_HEREDOC_OPENERS, openers
                )
            # BOUNDED forward search (was: to end of input, i.e. O(N^2)).
            limit = min(len(lines), i + MAX_ABSORB_LINES)
            found = -1
            j = i
            while j < limit:
                if lines[j].strip() == delimiter:
                    found = j
                    break
                j += 1
            if found == -1:
                break
            if feeds_shell:
                shell_bodies.append("\n".join(lines[i:found]))
            i = found + 1
    return kept, shell_bodies, None


# ---------------------------------------------------------------------------
# Tokenization into simple commands
# ---------------------------------------------------------------------------

class ParseFailure(Exception):
    def __init__(self, line):
        super().__init__(line)
        self.line = line


# ---------------------------------------------------------------------------
# Redirection FILE-DESCRIPTOR prefixes.
#
# `shlex(punctuation_chars=True)` tokenizes `2>&1` as three tokens --
# `['2', '>&', '1']` -- because it splits the punctuation run `>&` off the
# preceding word. The `2` is a FILE DESCRIPTOR, not an argument, but the
# splitter emitted it as one, so every grammar with a strict positional count
# saw one extra positional:
#
#     git push -u origin wo/X          ->  2 positionals   ALLOW
#     git push -u origin wo/X 2>&1     ->  3 positionals   DENY  (spurious)
#     git status 2>&1                  ->  no count        ALLOW (masked it)
#
# `2>&1` is the standard way every builder captures stderr, so this converted
# an ordinary evidence-gathering command into a denial while the identical
# command without the redirection was allowed. That is a correctness bug in
# the tokenizer, not a policy: it changed the DECISION based on where output
# goes.
#
# The fix strips the descriptor digits before tokenizing, matching bash's own
# rule: a digit run is a descriptor only when it is DIRECTLY attached to `<`
# or `>` and is itself at a word boundary. Consequences that matter:
#
#   * `cmd >2>&1` is untouched -- there `2` is the FILENAME stdout is
#     redirected to, which is why `>` and `<` are excluded from the boundary
#     set below;
#   * `cmd a2>&1` is untouched -- `a2` is a word, not a descriptor;
#   * quoted text is untouched -- `git commit -m "see 2>&1"` is a message;
#   * `&>`/`&>>` never had the problem (no leading digit) and still do not.
#
# This never turns a denial into an allow for the protected assets: the token
# removed is always a bare digit run, which is never a branch name, a remote,
# a path, or a command. `git push --force origin main 2>&1` stays denied, and
# `gh pr merge 2>&1` correctly reads as BARE `gh pr merge` -- which is exactly
# what bash would run, and is denied for having no explicit PR number.
# ---------------------------------------------------------------------------

# Characters after which a digit run can only be a descriptor. `>` and `<` are
# deliberately absent (see above), and so is `&`: in `>&1>&2` the `1` is the
# OPERAND of the first `>&`, not a descriptor.
FD_PREFIX_BOUNDARY = set(" \t\r\n;|()")
ASCII_DIGITS = set("0123456789")


def strip_fd_redirect_prefixes(line):
    """Remove the descriptor digits of `N>`, `N>>`, `N>&M`, `N<`, `N<>`, `N>|`.

    Quote- and escape-aware: text inside `'...'` or `"..."`, and any
    backslash-escaped character, is copied through untouched.
    """
    out = []
    i = 0
    n = len(line)
    quote = None
    while i < n:
        ch = line[i]
        if quote is not None:
            out.append(ch)
            if quote == '"' and ch == "\\" and i + 1 < n:
                out.append(line[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch == "\\" and i + 1 < n:
            out.append(ch)
            out.append(line[i + 1])
            i += 2
            continue
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch in ASCII_DIGITS and (not out or out[-1] in FD_PREFIX_BOUNDARY):
            j = i
            while j < n and line[j] in ASCII_DIGITS:
                j += 1
            if j < n and line[j] in "<>":
                i = j               # the digits are a descriptor: drop them
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def split_line_into_simple_commands(line):
    """Return [(tokens, reads, writes), ...] for one already-cleaned line."""
    line = strip_fd_redirect_prefixes(line)
    try:
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        raise ParseFailure(line)

    simple_commands = []
    current = []
    reads = []
    writes = []
    pending = None

    def flush():
        if current or reads or writes:
            simple_commands.append((list(current), list(reads), list(writes)))
        current.clear()
        reads.clear()
        writes.clear()

    for tok in tokens:
        if pending is not None:
            kind, pending = pending, None
            if kind == "read":
                reads.append(tok)
            elif kind == "write":
                writes.append(tok)
            continue
        if tok in CHAIN_OPERATORS:
            flush()
            continue
        if tok in READ_REDIRECTIONS:
            pending = "read"
            continue
        if tok in WRITE_REDIRECTIONS:
            pending = "write"
            continue
        if tok in HEREDOC_REDIRECTIONS:
            pending = "heredoc"
            continue
        current.append(tok)
    flush()
    return simple_commands


def guarded_names():
    return (
        {"git", "gh"}
        | DEPLOY_BINARIES
        | PUBLICATION_BINARIES
        | CREDENTIAL_BINARIES
        | SHELL_BINARIES
        | CONTENT_REVEALING_COMMANDS
        | WRITE_ARG_COMMANDS
        | DASH_C_COMMAND_BINARIES
        | COMMAND_STRING_POSITIONAL_BINARIES
    )


_GUARDED_NAMES = guarded_names()


def normalize_tokens(tokens):
    """Split `${IFS}`-joined tokens and recover `$'cmd'` spellings (SEC-24)."""
    out = []
    for tok in tokens:
        parts = [p for p in IFS_SPLIT_RE.split(tok) if p != ""]
        if not parts:
            out.append(tok)
            continue
        for part in parts:
            out.append(part)
            if part.startswith("$") and len(part) > 1 and part[1] not in "({":
                candidate = part[1:]
                if basename(candidate) in _GUARDED_NAMES:
                    out.append(candidate)
    return out


def data_operand_indices(tokens):
    """Indices holding a PATTERN/SCRIPT rather than a path or a command (FR-29)."""
    exempt = set()
    if not tokens:
        return exempt
    head = basename(tokens[0])
    if head not in PATTERN_SCAN_HEADS:
        return exempt
    n = len(tokens)
    value_flags = set(PATTERN_VALUE_FLAGS)
    if head in INTERPRETER_COMMANDS:
        value_flags |= INTERPRETER_VALUE_FLAGS
    saw_explicit_pattern_flag = False
    i = 1
    while i < n:
        tok = tokens[i]
        if tok in value_flags and i + 1 < n:
            exempt.add(i + 1)
            if tok in ("-e", "--regexp", "-f", "--file", "--expression"):
                saw_explicit_pattern_flag = True
            i += 2
            continue
        if any(tok.startswith(flag + "=") for flag in value_flags):
            if tok.split("=", 1)[0] in ("-e", "--regexp", "-f", "--file", "--expression"):
                saw_explicit_pattern_flag = True
            i += 1
            continue
        i += 1
    if head in PATTERN_FIRST_OPERAND_COMMANDS and not saw_explicit_pattern_flag:
        j = 1
        while j < n:
            tok = tokens[j]
            if tok in value_flags and j + 1 < n:
                j += 2
                continue
            if tok.startswith("-") and len(tok) > 1:
                j += 1
                continue
            exempt.add(j)
            break
    return exempt


# ---------------------------------------------------------------------------
# THE ARGV GRAMMAR ENGINE
#
# This is what replaces literal dangerous-option matching. An option token is
# accepted only when it EXACTLY matches a table entry. Consequences, all by
# construction rather than by enumeration:
#
#   * abbreviated long options (`--al`, `--forc`, `--har`, `--mir`, `--pru`,
#     `--force-w`, `--del`, `--aggr`) are unknown options -> DENY;
#   * bundled short groups are exploded and every letter must be in the table,
#     so `-fu`, `-qf`, `-nf` are denied while `-vv` and `-am` are accepted;
#   * a value-taking option's value is recorded as DATA, so a commit message
#     that happens to look like `HOME=/tmp` is not an identity assignment.
# ---------------------------------------------------------------------------

# Option names whose VALUE is free text (a commit message, a search pattern, a
# PR title) rather than a path. Their values are excluded from the
# secret-path operand scan, so `git commit -m '.env'` and `git log --grep
# .env` are not mistaken for reads of a secret file. File-taking options
# (`-F`, `--file`, `--body-file`, `--input`, `--pathspec-from-file`) are
# deliberately NOT listed here: those values ARE paths and must be checked.
FREE_TEXT_OPTIONS = {
    "-m", "--message", "--grep", "--grep-reflog", "--author", "--committer",
    "--since", "--after", "--until", "--before", "--date", "--format",
    "--pretty", "--trailer", "--cleanup", "--diff-filter", "--sort",
    "--match", "--exclude", "--state", "--base", "--head", "--label",
    "--assignee", "--milestone", "--reviewer", "--project", "--search",
    "--title", "--body", "--jq", "--template", "--header", "--regexp",
    "-S", "-G", "-L", "-t", "-b", "-q", "-e", "-H",
}


class ArgvSpec:
    __slots__ = ("flags", "values", "short_flags", "short_values",
                 "short_optvalues", "numeric_short")

    def __init__(self, flags=(), values=(), short_flags="", short_values="",
                 short_optvalues="", numeric_short=False):
        self.flags = set(flags)
        self.values = set(values)
        self.short_flags = set(short_flags)
        self.short_values = set(short_values)
        # Short options whose value is OPTIONAL and, when present, always
        # attached (`-uall` for `git status --untracked-files=all`). A long
        # option gets the same behaviour by appearing in both `flags` and
        # `values`.
        self.short_optvalues = set(short_optvalues)
        self.numeric_short = numeric_short


class ParsedArgv:
    __slots__ = ("flags", "values", "positionals", "positional_indices",
                 "data_indices", "text_indices", "double_dash", "error_token",
                 "error_kind")

    def __init__(self):
        self.flags = set()
        self.values = {}
        self.positionals = []
        self.positional_indices = []
        self.data_indices = set()
        self.text_indices = set()
        self.double_dash = False
        self.error_token = None
        self.error_kind = None

    def has(self, *names):
        return any(name in self.flags for name in names)

    def value_of(self, *names):
        for name in names:
            if name in self.values and self.values[name]:
                return self.values[name][0]
        return None


def parse_argv(argv, spec, start=1):
    """Strict allowlist parse. Any unrecognised option is an ERROR (=> deny)."""
    parsed = ParsedArgv()
    i = start
    n = len(argv)
    while i < n:
        tok = argv[i]
        if parsed.double_dash:
            parsed.positionals.append(tok)
            parsed.positional_indices.append(i)
            parsed.data_indices.add(i)
            i += 1
            continue
        if tok == "--":
            parsed.double_dash = True
            i += 1
            continue
        if tok.startswith("--"):
            name, eq, val = tok.partition("=")
            if eq:
                if name in spec.values:
                    parsed.flags.add(name)
                    parsed.values.setdefault(name, []).append(val)
                    parsed.data_indices.add(i)
                    if name in FREE_TEXT_OPTIONS:
                        parsed.text_indices.add(i)
                elif name in spec.flags:
                    parsed.error_token, parsed.error_kind = tok, "takes-no-value"
                    return parsed
                else:
                    parsed.error_token, parsed.error_kind = tok, "unknown-long"
                    return parsed
            else:
                if name in spec.flags:
                    parsed.flags.add(name)
                elif name in spec.values:
                    if i + 1 >= n:
                        parsed.error_token, parsed.error_kind = tok, "missing-value"
                        return parsed
                    parsed.flags.add(name)
                    parsed.values.setdefault(name, []).append(argv[i + 1])
                    parsed.data_indices.add(i + 1)
                    if name in FREE_TEXT_OPTIONS:
                        parsed.text_indices.add(i + 1)
                    i += 1
                else:
                    parsed.error_token, parsed.error_kind = tok, "unknown-long"
                    return parsed
            i += 1
            continue
        if tok.startswith("-") and len(tok) > 1:
            body = tok[1:]
            if spec.numeric_short and body.isdigit():
                parsed.flags.add(tok)
                i += 1
                continue
            consumed_next = False
            j = 0
            while j < len(body):
                ch = body[j]
                if ch in spec.short_values:
                    rest = body[j + 1:]
                    key = "-" + ch
                    if rest:
                        parsed.flags.add(key)
                        parsed.values.setdefault(key, []).append(rest)
                        parsed.data_indices.add(i)
                        if key in FREE_TEXT_OPTIONS:
                            parsed.text_indices.add(i)
                    else:
                        if i + 1 >= n:
                            parsed.error_token, parsed.error_kind = tok, "missing-value"
                            return parsed
                        parsed.flags.add(key)
                        parsed.values.setdefault(key, []).append(argv[i + 1])
                        parsed.data_indices.add(i + 1)
                        if key in FREE_TEXT_OPTIONS:
                            parsed.text_indices.add(i + 1)
                        consumed_next = True
                    j = len(body)
                    break
                if ch in spec.short_optvalues:
                    rest = body[j + 1:]
                    key = "-" + ch
                    parsed.flags.add(key)
                    if rest:
                        parsed.values.setdefault(key, []).append(rest)
                        parsed.data_indices.add(i)
                        if key in FREE_TEXT_OPTIONS:
                            parsed.text_indices.add(i)
                    j = len(body)
                    break
                if ch in spec.short_flags:
                    parsed.flags.add("-" + ch)
                    j += 1
                    continue
                parsed.error_token, parsed.error_kind = tok, "unknown-short"
                return parsed
            i += 2 if consumed_next else 1
            continue
        parsed.positionals.append(tok)
        parsed.positional_indices.append(i)
        i += 1
    return parsed


OPTION_ERROR_TEXT = {
    "unknown-long": (
        "'{tok}' is not an option this grammar accepts. The guard matches options "
        "EXACTLY: abbreviated long options (git accepts any unambiguous prefix, so "
        "`--al`, `--forc`, `--har`, `--force-w` all reach real, dangerous options) "
        "are rejected by default rather than enumerated"
    ),
    "unknown-short": (
        "'{tok}' contains a short option this grammar does not accept. Bundled short "
        "groups are exploded and every letter must be allowed, so `-fu`/`-qf` cannot "
        "smuggle `-f` past a rule that only looked for the exact string `-f`"
    ),
    "takes-no-value": "'{tok}' supplies a value to an option that takes none",
    "missing-value": "'{tok}' is missing its required value",
}


def option_denial(family_label, subcommand, parsed, allowed_hint=None):
    template = OPTION_ERROR_TEXT.get(parsed.error_kind, "'{tok}' is not accepted")
    detail = template.format(tok=parsed.error_token)
    rule = (
        f"`{family_label} {subcommand}`: {detail}. The {family_label} family is "
        "DENY-BY-DEFAULT: only an explicitly supported argv grammar is allowed, so "
        "anything outside it fails closed (CLAUDE.md sections 3 and 9)."
    )
    alternative = allowed_hint or (
        "spell the option in full and use only the documented form of this command; "
        "if the operation genuinely needs this option, it needs an approved work order."
    )
    return deny_reason(rule, alternative)


# ===========================================================================
# FINORA_SECTION_GIT
#
# `git` is DENY BY DEFAULT. A subcommand is reachable only if it appears in
# GIT_SUBCOMMAND_SPECS (or has a dedicated handler below), and every one of
# its options must match that subcommand's table exactly.
#
# What this buys, without enumerating a single dangerous spelling:
#   * `checkout`, `restore`, `reset`, `clean`, `rebase`, `merge`,
#     `cherry-pick`, `filter-branch`, `update-ref`, `symbolic-ref`, `rm`,
#     `credential`, ... are absent from the table, so the whole command
#     FAMILY is denied -- not just the destructive spellings of it;
#   * `stash` and `worktree` ARE in the table, but a per-subcommand verb
#     check narrows them to their read-only verbs (`stash list`/`show`,
#     `worktree list`); every mutating verb is denied;
#   * `--forc`, `--al`, `--har`, `--mir`, `--pru`, `--del`, `--force-w` are
#     unknown long options in every table, so git's own unambiguous-prefix
#     matching cannot reach an option the guard never listed;
#   * `-fu`, `-qf`, `-Dt` explode into letters that must each be listed.
# ===========================================================================

# Global options accepted BEFORE the subcommand. Options that select a
# different configuration or a different executable path are denied here.
GIT_GLOBAL_FLAGS = {
    "--no-pager", "--paginate", "--bare", "--literal-pathspecs",
    "--glob-pathspecs", "--noglob-pathspecs", "--icase-pathspecs",
    "--no-replace-objects", "--no-optional-locks", "--version", "--help",
    "--html-path", "--man-path", "--info-path",
}
GIT_GLOBAL_SHORT_FLAGS = {"P", "v", "h"}
# Value-taking globals that select the repository the command acts on. They
# are honoured, and the branch/upstream resolution below runs in exactly that
# repository -- `git -C /other/repo push` is evaluated against /other/repo.
GIT_GLOBAL_REPO_CONTEXT = {"--git-dir", "--work-tree", "--namespace"}
# Value-taking globals that re-select credentials/config: denied outright.
GIT_GLOBAL_DENIED = {"--config-env", "--exec-path"}

GIT_PUSH_HINT = (
    "the only push grammar this guard accepts is "
    "`git push [-u|--set-upstream] <remote> <wo/...-branch>`, where the "
    "destination ref resolves to a `wo/<WORK-ORDER-ID>-<slug>` work branch "
    "(CLAUDE.md section 3). `HEAD`, `@` and `@{u}` are resolved to the branch "
    "they actually name before that check."
)

# `git push` accepts exactly two options. Everything else -- including every
# force spelling, `--all`, `--mirror`, `--prune`, `--delete`, `--tags` -- is
# an unknown option and therefore a denial, with no list of bad options.
GIT_PUSH_SPEC = ArgvSpec(flags=("--set-upstream",), short_flags="u")

GIT_SUBCOMMAND_SPECS = {
    "status": ArgvSpec(
        flags=("--porcelain", "--short", "--long", "--branch", "--show-stash",
               "--ignored", "--untracked-files", "--no-renames", "--renames",
               "--ahead-behind", "--no-ahead-behind", "--column", "--no-column",
               "--null", "--verbose", "--find-renames", "--no-column"),
        values=("--porcelain", "--untracked-files", "--ignored", "--column",
                "--find-renames", "--ignore-submodules"),
        short_flags="sblvz",
        short_optvalues="u",
    ),
    "diff": ArgvSpec(
        flags=("--check", "--stat", "--cached", "--staged", "--name-only",
               "--name-status", "--numstat", "--shortstat", "--summary",
               "--patch", "--no-patch", "--raw", "--binary", "--text",
               "--minimal", "--no-ext-diff", "--no-color", "--color",
               "--word-diff", "--ignore-all-space", "--ignore-space-change",
               "--ignore-space-at-eol", "--ignore-blank-lines",
               "--find-renames", "--find-copies", "--no-renames",
               "--compact-summary", "--exit-code", "--quiet", "--full-index",
               "--no-prefix", "--relative", "--histogram", "--patience",
               "--indent-heuristic", "--irreversible-delete", "--stat"),
        values=("--unified", "--stat", "--color", "--word-diff",
                "--diff-filter", "--diff-algorithm", "--relative",
                "--src-prefix", "--dst-prefix", "--find-renames",
                "--find-copies", "--ignore-submodules", "--abbrev"),
        short_flags="psbwaRzMC",
        short_values="U",
    ),
    "log": ArgvSpec(
        flags=("--oneline", "--graph", "--decorate", "--no-decorate", "--stat",
               "--shortstat", "--name-only", "--name-status", "--numstat",
               "--patch", "--no-patch", "--reverse", "--all", "--branches",
               "--tags", "--remotes", "--first-parent", "--merges",
               "--no-merges", "--abbrev-commit", "--no-abbrev-commit",
               "--color", "--no-color", "--date-order", "--author-date-order",
               "--topo-order", "--follow", "--source", "--full-history",
               "--simplify-merges", "--cherry-pick", "--left-right",
               "--boundary", "--no-walk", "--do-walk", "--children",
               "--parents", "--show-signature", "--compact-summary",
               "--no-ext-diff", "--pretty", "--format", "--abbrev"),
        values=("--pretty", "--format", "--date", "--author", "--committer",
                "--grep", "--grep-reflog", "--since", "--after", "--until",
                "--before", "--max-count", "--skip", "--max-parents",
                "--min-parents", "--abbrev", "--diff-filter", "--stat",
                "--decorate", "--no-walk", "--branches", "--tags", "--remotes",
                "--color", "--unified"),
        short_flags="pszgmc",
        short_values="nLSGU",
        numeric_short=True,
    ),
    "show": ArgvSpec(
        flags=("--stat", "--shortstat", "--name-only", "--name-status",
               "--numstat", "--oneline", "--no-patch", "--patch", "--raw",
               "--abbrev-commit", "--no-color", "--color", "--show-signature",
               "--compact-summary", "--no-ext-diff", "--pretty", "--format",
               "--summary"),
        values=("--pretty", "--format", "--unified", "--abbrev", "--date",
                "--diff-filter", "--stat", "--color"),
        short_flags="psz",
        short_values="U",
        numeric_short=True,
    ),
    "rev-parse": ArgvSpec(
        flags=("--abbrev-ref", "--short", "--show-toplevel", "--git-dir",
               "--absolute-git-dir", "--git-common-dir", "--is-inside-work-tree",
               "--is-inside-git-dir", "--is-bare-repository", "--show-prefix",
               "--show-cdup", "--verify", "--quiet", "--symbolic",
               "--symbolic-full-name", "--all", "--branches", "--tags",
               "--remotes", "--show-superproject-working-tree", "--revs-only",
               "--no-revs", "--flags", "--no-flags", "--show-object-format"),
        values=("--default", "--abbrev-ref", "--short", "--disambiguate",
                "--git-path"),
        short_flags="q",
    ),
    "ls-remote": ArgvSpec(
        flags=("--heads", "--tags", "--refs", "--exit-code", "--get-url",
               "--quiet", "--symref"),
        values=("--sort", "--branches"),
        short_flags="htq",
    ),
    "branch": ArgvSpec(
        flags=("--all", "--remotes", "--list", "--verbose", "--show-current",
               "--no-color", "--color", "--quiet", "--merged", "--no-merged",
               "--contains", "--no-contains", "--ignore-case", "--column",
               "--no-column", "--delete", "--omit-empty"),
        values=("--color", "--merged", "--no-merged", "--contains",
                "--no-contains", "--points-at", "--sort", "--format",
                "--column"),
        short_flags="arlvdq",
    ),
    "reflog": ArgvSpec(
        flags=("--all", "--oneline", "--no-abbrev", "--abbrev-commit",
               "--relative-date", "--date", "--format", "--pretty"),
        values=("--date", "--format", "--pretty"),
        short_flags="z",
        numeric_short=True,
    ),
    "fetch": ArgvSpec(
        flags=("--prune", "--prune-tags", "--all", "--tags", "--no-tags",
               "--quiet", "--verbose", "--dry-run", "--atomic", "--multiple",
               "--unshallow", "--no-recurse-submodules", "--recurse-submodules",
               "--progress", "--no-progress", "--ipv4", "--ipv6",
               "--no-auto-gc", "--append"),
        values=("--depth", "--deepen", "--shallow-since", "--shallow-exclude",
                "--jobs", "--filter", "--recurse-submodules"),
        short_flags="pqvnta",
        short_values="j",
    ),
    "check-ignore": ArgvSpec(
        flags=("--quiet", "--verbose", "--non-matching", "--no-index",
               "--stdin"),
        short_flags="qvnz",
    ),
    # `git init` CREATES an empty repository; it destroys nothing and touches
    # no existing ref. `-b <name>` / `--initial-branch=<name>` names the
    # initial branch of the NEW repository, which is not this repository's
    # protected `main` -- conflating the two was FR-34. Ref-moving spellings
    # (`git branch -M main`) remain denied by their own grammars.
    "init": ArgvSpec(
        flags=("--quiet", "--bare"),
        values=("--initial-branch",),
        short_flags="q",
        short_values="b",
    ),
    # Read-only verbs only; see check_git_worktree / check_git_stash below.
    "worktree": ArgvSpec(
        flags=("--porcelain", "--verbose"),
        short_flags="vz",
    ),
    "stash": ArgvSpec(
        flags=("--oneline", "--stat", "--shortstat", "--numstat",
               "--name-only", "--name-status", "--patch", "--no-patch",
               "--include-untracked", "--only-untracked", "--no-color",
               "--color", "--pretty", "--format"),
        values=("--pretty", "--format", "--date", "--max-count", "--color"),
        short_flags="puz",
        short_values="n",
        numeric_short=True,
    ),
    "config": ArgvSpec(
        flags=("--get", "--get-all", "--get-regexp", "--list", "--show-origin",
               "--show-scope", "--global", "--local", "--system", "--worktree",
               "--includes", "--no-includes", "--null", "--name-only",
               "--get-color", "--get-colorbool"),
        values=("--default", "--type", "--get-urlmatch", "--file", "--blob"),
        short_flags="lz",
        short_values="f",
    ),
    "remote": ArgvSpec(
        flags=("--verbose", "--dry-run"),
        short_flags="vn",
    ),
    "add": ArgvSpec(
        flags=("--all", "--update", "--dry-run", "--verbose", "--no-all",
               "--ignore-removal", "--no-ignore-removal", "--renormalize",
               "--refresh", "--intent-to-add", "--ignore-errors",
               "--ignore-missing", "--sparse", "--no-warn-embedded-repo",
               "--pathspec-file-nul"),
        values=("--chmod", "--pathspec-from-file"),
        short_flags="AuNnv",
    ),
    "commit": ArgvSpec(
        flags=("--all", "--quiet", "--verbose", "--signoff", "--no-signoff",
               "--allow-empty", "--allow-empty-message", "--no-edit",
               "--dry-run", "--short", "--long", "--null", "--branch",
               "--status", "--no-status", "--porcelain", "--include", "--only",
               "--untracked-files", "--no-post-rewrite", "--pathspec-file-nul"),
        values=("--message", "--file", "--author", "--date", "--cleanup",
                "--pathspec-from-file", "--untracked-files", "--trailer"),
        short_flags="aqvszoi",
        short_values="mF",
    ),
    "mv": ArgvSpec(
        flags=("--dry-run", "--verbose"),
        short_flags="nvk",
    ),
    "gc": ArgvSpec(
        flags=("--auto", "--quiet", "--no-quiet"),
        short_flags="q",
    ),
    "ls-files": ArgvSpec(
        flags=("--cached", "--deleted", "--modified", "--others", "--ignored",
               "--stage", "--unmerged", "--exclude-standard", "--error-unmatch",
               "--full-name", "--directory", "--no-empty-directory", "--others"),
        values=("--exclude", "--exclude-from"),
        short_flags="cdmoisuz",
    ),
    "ls-tree": ArgvSpec(
        flags=("--name-only", "--name-status", "--full-name", "--full-tree",
               "--abbrev", "--long"),
        values=("--abbrev", "--format"),
        short_flags="rtdlz",
    ),
    "cat-file": ArgvSpec(
        flags=("--batch", "--batch-check", "--batch-all-objects",
               "--buffer", "--follow-symlinks"),
        values=("--batch", "--batch-check"),
        short_flags="ptse",
    ),
    "merge-base": ArgvSpec(
        flags=("--is-ancestor", "--fork-point", "--all", "--octopus",
               "--independent"),
        short_flags="a",
    ),
    "describe": ArgvSpec(
        flags=("--tags", "--all", "--always", "--long", "--dirty", "--contains",
               "--exact-match", "--abbrev", "--first-parent"),
        values=("--match", "--exclude", "--abbrev", "--dirty", "--candidates"),
    ),
    "shortlog": ArgvSpec(
        flags=("--summary", "--numbered", "--email", "--all", "--no-merges"),
        values=("--format", "--group"),
        short_flags="sne",
        numeric_short=True,
    ),
    "blame": ArgvSpec(
        flags=("--line-porcelain", "--porcelain", "--show-name", "--show-email",
               "--show-number", "--root", "--date", "--abbrev"),
        values=("--date", "--abbrev", "--since"),
        short_flags="wMCsfetbln",
        short_values="L",
    ),
    "count-objects": ArgvSpec(
        flags=("--verbose", "--human-readable"),
        short_flags="vH",
    ),
    "grep": ArgvSpec(
        flags=("--line-number", "--ignore-case", "--files-with-matches",
               "--files-without-match", "--name-only", "--count",
               "--word-regexp", "--extended-regexp", "--fixed-strings",
               "--basic-regexp", "--perl-regexp", "--cached", "--untracked",
               "--no-index", "--recursive", "--heading", "--break",
               "--invert-match", "--color", "--no-color", "--full-name",
               "--column", "--only-matching", "--recurse-submodules"),
        values=("--regexp", "--max-depth", "--color", "--and", "--or"),
        short_flags="nilLcwrhEFPIvzGoq",
        short_values="e",
        numeric_short=True,
    ),
    "tag": ArgvSpec(
        flags=("--list", "--ignore-case", "--omit-empty", "--column",
               "--no-column", "--merged", "--no-merged", "--contains",
               "--no-contains"),
        values=("--sort", "--format", "--points-at", "--contains",
                "--no-contains", "--merged", "--no-merged", "--column"),
        short_flags="li",
        short_values="n",
    ),
    "version": ArgvSpec(flags=("--build-options",)),
    "help": ArgvSpec(flags=("--all", "--guides", "--verbose")),
}

# Subcommands whose FIRST positional is a search pattern, not a path or a
# command name (`git grep terraform docs/` must not read as an invocation of
# `terraform`, and `git grep .env docs/` must not read as a secret read).
GIT_PATTERN_FIRST_SUBCOMMANDS = {"grep"}

# Subcommands whose operands are PATHS TESTED AGAINST RULES, never file
# contents. `git check-ignore -v .env` answers "is this path ignored?" by
# consulting `.gitignore`; it never opens the operand, so exempting its
# operands from the secret-path scan discloses nothing. That exact command is
# the documented way to evidence that `.env` is ignored
# (docs/quality/evidence-policy.md), so denying it would block the evidence
# rather than protect the secret.
GIT_PATH_TEST_SUBCOMMANDS = {"check-ignore"}

# Subcommands that can PRINT THE CONTENTS of a blob named by a revspec, so a
# `<rev>:<path>` operand of theirs is a read of that path. `check-ignore` is
# deliberately absent: its operands are tested against ignore rules and never
# opened (see the constant above), and that exemption must stay intact.
GIT_REVSPEC_PATH_SUBCOMMANDS = {
    "show", "cat-file", "diff", "log", "grep", "ls-tree",
}

# `git worktree` verbs that only read. `add`, `remove`, `move`, `prune`,
# `repair`, `lock`, `unlock` create or destroy checkouts and refs.
GIT_WORKTREE_READ_VERBS = {"list"}

# `git stash` verbs that only read. Bare `git stash`, `push`, `pop`, `apply`,
# `drop`, `clear`, `branch`, `create`, `store` mutate or destroy working-tree
# state, which is the whole reason the family is denied by default.
GIT_STASH_READ_VERBS = {"list", "show"}

# `git remote` verbs that only read. Anything else (`set-url`, `add`, `rm`,
# `rename`, `set-head`, `set-branches`, `update`) is denied.
GIT_REMOTE_READ_VERBS = {"show", "prune", "get-url"}

# `git reflog` verbs that destroy reflog entries -- the recovery path for
# everything else in this file.
GIT_REFLOG_WRITE_VERBS = {"expire", "delete", "drop"}


def git_family_denial(detail, alternative=None):
    return deny_reason(
        f"the `git` family is DENY-BY-DEFAULT in this repository: {detail} "
        "Only explicitly supported argv grammars are allowed, so an unlisted "
        "subcommand or option fails closed by construction "
        "(CLAUDE.md sections 3 and 9).",
        alternative,
    )


def denied_git_subcommand(sub):
    return git_family_denial(
        f"`git {sub}` is not one of the supported subcommands.",
        "the supported set covers inspection (`status`, `diff`, `log`, `show`, "
        "`rev-parse`, `branch`, `reflog`, `ls-remote`, `config --get`, "
        "`check-ignore`, `worktree list`, `stash list`/`show`), scratch-"
        "repository setup (`init`), the completion path (`add`, `commit`, "
        "`push` to a work branch, `fetch`, `mv`) and nothing else. History "
        "rewriting, working-tree destruction (`reset`, `checkout`, `restore`, "
        "`clean`, `stash push`/`pop`) and ref surgery are outside every "
        "current work order; if one is genuinely needed, it needs an approved "
        "work order naming it.",
    )


def parse_git_globals(argv):
    """Return (repo_context_args, subcommand_index, denial)."""
    ctx = []
    i = 1
    n = len(argv)
    while i < n:
        tok = argv[i]
        if not tok.startswith("-") or tok == "-":
            break
        if tok == "--":
            i += 1
            break
        if tok in ("-C", "-c") or (len(tok) > 2 and tok[1] in "Cc"
                                   and not tok.startswith("--")):
            if tok in ("-C", "-c"):
                if i + 1 >= n:
                    return None, None, git_family_denial(
                        f"`git {tok}` is missing its value.")
                letter, value, step = tok[1], argv[i + 1], 2
            else:
                letter, value, step = tok[1], tok[2:], 1
            if letter == "C":
                ctx.extend(["-C", value])
            else:
                key = value.split("=", 1)[0].strip().lower()
                if key.startswith(tuple(SENSITIVE_GIT_CONFIG_PREFIXES)):
                    return None, None, deny_reason(
                        f"`git -c {value}` re-selects credentials, transport or "
                        "command configuration for this invocation. The guard "
                        "verified identity against the configuration it can see; "
                        "it cannot vouch for a command that replaces that "
                        "configuration.",
                        "run the command without the `-c` override.",
                    )
            i += step
            continue
        if tok.startswith("--"):
            name, eq, val = tok.partition("=")
            if name in GIT_GLOBAL_DENIED:
                return None, None, deny_reason(
                    f"`git {name}` selects a different configuration source or "
                    "a different git executable path for this invocation, which "
                    "the guard cannot vouch for.",
                    "run git without that global option.",
                )
            if name in GIT_GLOBAL_REPO_CONTEXT:
                if eq:
                    ctx.append(f"{name}={val}")
                    i += 1
                else:
                    if i + 1 >= n:
                        return None, None, git_family_denial(
                            f"`git {name}` is missing its value.")
                    ctx.append(f"{name}={argv[i + 1]}")
                    i += 2
                continue
            if name in GIT_GLOBAL_FLAGS and not eq:
                i += 1
                continue
            return None, None, git_family_denial(
                f"`git {tok}` is not a global option this guard accepts.")
        body = tok[1:]
        if all(ch in GIT_GLOBAL_SHORT_FLAGS for ch in body):
            i += 1
            continue
        return None, None, git_family_denial(
            f"`git {tok}` is not a global option this guard accepts.")
    return ctx, i, None


def git_resolve_branch(ctx):
    """Current branch of the targeted repository, or None (which is a DENIAL
    for every caller: 'unknown' must never mean 'allowed')."""
    def probe():
        # symbolic-ref works on an UNBORN HEAD, where rev-parse exits 128 --
        # that is the first commit of a fresh repository (FR-30).
        rc, out, _ = run(["git"] + ctx + ["symbolic-ref", "--quiet", "--short", "HEAD"])
        if rc == 0 and out:
            return out
        rc, out, _ = run(["git"] + ctx + ["rev-parse", "--abbrev-ref", "HEAD"])
        if rc == 0 and out and out != "HEAD":
            return out
        return None
    return _cached(("git-branch",) + tuple(ctx), probe)


def git_resolve_upstream(ctx):
    """Branch name the configured upstream points at, or None."""
    def probe():
        rc, out, _ = run(["git"] + ctx + ["rev-parse", "--abbrev-ref", "@{u}"])
        if rc != 0 or not out:
            return None
        return out.split("/", 1)[1] if "/" in out else out
    return _cached(("git-upstream",) + tuple(ctx), probe)


def resolve_push_destination(refspec, ctx):
    """Return (destination_branch_or_None, human_readable_detail)."""
    if refspec.startswith("+"):
        return None, "the refspec is force-prefixed with '+', which overwrites the remote ref"
    if ":" in refspec:
        return None, "explicit `<src>:<dst>` refspecs are outside the supported grammar"
    if refspec.startswith("-"):
        return None, "the destination ref may not start with '-'"
    if refspec in ("HEAD", "@"):
        branch = git_resolve_branch(ctx)
        if not branch:
            return None, (f"'{refspec}' could not be resolved to a branch in the "
                          "targeted repository")
        return branch, f"'{refspec}' resolves to branch '{branch}'"
    if refspec in ("@{u}", "@{upstream}", "@{push}"):
        upstream = git_resolve_upstream(ctx)
        if not upstream:
            return None, f"'{refspec}' could not be resolved to an upstream branch"
        return upstream, f"'{refspec}' resolves to upstream branch '{upstream}'"
    if refspec.startswith("refs/"):
        return None, "fully-qualified `refs/...` destinations are outside the supported grammar"
    return refspec, f"the destination ref is '{refspec}'"


def check_git_push(argv, sub_index, ctx):
    parsed = parse_argv(argv, GIT_PUSH_SPEC, start=sub_index + 1)
    if parsed.error_kind:
        return option_denial("git", "push", parsed, GIT_PUSH_HINT), parsed
    if len(parsed.positionals) != 2:
        return deny_reason(
            "every `git push` form is denied except one: "
            f"{GIT_PUSH_HINT} This command supplies "
            f"{len(parsed.positionals)} positional argument(s), so the "
            "destination is implicit and the guard will not infer it. A bare "
            "`git push` follows whatever upstream is configured -- which is "
            "exactly how a protected branch gets written to by accident.",
            "name the remote and the work branch explicitly: "
            "`git push -u origin wo/<WORK-ORDER-ID>-<slug>`.",
        ), parsed
    remote, refspec = parsed.positionals
    if not REMOTE_NAME_RE.match(remote):
        return deny_reason(
            f"`git push` accepts a configured remote NAME as its first "
            f"positional; '{remote}' is not one (a URL or refspec here would "
            "push to a destination the guard cannot check).",
            "use the configured remote name, normally `origin`.",
        ), parsed
    destination, detail = resolve_push_destination(refspec, ctx)
    if destination is None:
        return deny_reason(
            f"`git push` was denied because {detail}. The destination ref is "
            "resolved and validated, not compared as a literal string, so "
            "`HEAD`, `@` and `@{u}` cannot smuggle a protected branch past a "
            "name check. A destination that cannot be resolved is denied: "
            "'unknown' must not mean 'allowed'.",
            GIT_PUSH_HINT,
        ), parsed
    if not WORK_BRANCH_RE.match(destination):
        protected = " It is a PROTECTED branch." if destination in PROTECTED_BRANCHES else ""
        return deny_reason(
            f"`git push` would write to '{destination}' ({detail}).{protected} "
            "Only a `wo/<WORK-ORDER-ID>-<slug>` work branch may be pushed by an "
            "agent; `main` and `develop` are written only through a pull "
            "request the Owner merges (CLAUDE.md sections 3 and 9).",
            GIT_PUSH_HINT,
        ), parsed
    return None, parsed


def check_git_commit(argv, sub_index, ctx):
    parsed = parse_argv(argv, GIT_SUBCOMMAND_SPECS["commit"], start=sub_index + 1)
    if parsed.error_kind:
        return option_denial(
            "git", "commit", parsed,
            "`--amend` and `--no-verify` are deliberately absent: one rewrites "
            "published history, the other bypasses the hooks that are part of "
            "the control being relied on.",
        ), parsed
    branch = git_resolve_branch(ctx)
    if branch is None:
        return deny_reason(
            "`git commit` was denied because the current branch of the targeted "
            "repository could not be resolved, so the guard cannot tell whether "
            "this would commit onto `main` or `develop`. Resolution failure is "
            "treated as a denial, never as an allow.",
            "run the command from inside the work branch checkout, or name the "
            "repository explicitly with `git -C <path> ...`.",
        ), parsed
    if branch in PROTECTED_BRANCHES:
        return deny_reason(
            f"`git commit` would commit directly onto the protected branch "
            f"'{branch}'. Work happens on `wo/<WORK-ORDER-ID>-<slug>` branches "
            "and reaches `develop` only through a pull request "
            "(CLAUDE.md section 3).",
            "create or switch to the work branch for this work order first.",
        ), parsed
    return None, parsed


def check_git_branch(parsed):
    if parsed.has("-d", "--delete"):
        if parsed.has("-r", "--remotes"):
            return deny_reason(
                "`git branch -d -r` deletes remote-tracking refs.",
                "let `git fetch --prune origin` reconcile remote-tracking refs.",
            )
        for name in parsed.positionals:
            if not WORK_BRANCH_RE.match(name):
                return deny_reason(
                    f"`git branch --delete {name}` deletes a branch that is not a "
                    "`wo/<WORK-ORDER-ID>-<slug>` work branch. Branch deletion is "
                    "denied by default; only a fully-merged work branch may be "
                    "deleted, and only by its exact name.",
                    "delete only the work branch of a completed work order, by "
                    "its full `wo/...` name.",
                )
        if not parsed.positionals:
            return deny_reason(
                "`git branch --delete` was given no branch name to delete.",
                "name the `wo/...` work branch explicitly.",
            )
    return None


def check_git_config(parsed):
    read_flags = ("--get", "--get-all", "--get-regexp", "--get-urlmatch",
                  "--list", "-l", "--get-color", "--get-colorbool")
    if len(parsed.positionals) > 1:
        return deny_reason(
            "`git config <key> <value>` WRITES configuration. Only reads are "
            "allowed, because configuration selects credentials, transports and "
            "hooks -- the things the guard verified identity against.",
            "read with `git config --get <key>`; a configuration change needs an "
            "approved work order.",
        )
    if parsed.positionals and not parsed.has(*read_flags):
        return deny_reason(
            "`git config` was called without an explicit read flag, so the guard "
            "cannot distinguish a read from a write.",
            "spell the read out: `git config --get <key>`.",
        )
    return None


def check_git_remote(parsed):
    if parsed.positionals and parsed.positionals[0] not in GIT_REMOTE_READ_VERBS:
        return deny_reason(
            f"`git remote {parsed.positionals[0]}` changes where this repository "
            "pushes and fetches. Re-pointing a remote redirects every later "
            "push, including one the guard already approved for a work branch.",
            "`git remote -v`, `git remote show <name>` and `git remote prune "
            "<name>` are the supported read/reconcile forms.",
        )
    return None


def check_git_reflog(parsed):
    if parsed.positionals and parsed.positionals[0] in GIT_REFLOG_WRITE_VERBS:
        return deny_reason(
            f"`git reflog {parsed.positionals[0]}` destroys reflog entries. The "
            "reflog is the recovery path for an accidental ref move, so "
            "destroying it removes the last local mitigation.",
            "`git reflog` and `git reflog show` read it.",
        )
    return None


def check_git_fetch(parsed):
    for ref in parsed.positionals[1:]:
        if ref.startswith("+") or ":" in ref:
            return deny_reason(
                f"`git fetch` with the explicit refspec '{ref}' can update LOCAL "
                "refs (`git fetch origin main:main` moves the local `main` "
                "without a checkout, and a leading '+' makes it a forced "
                "update).",
                "`git fetch --prune origin` updates remote-tracking refs only.",
            )
    return None


def check_git_tag(parsed):
    if parsed.positionals and not parsed.has("--list", "-l"):
        return deny_reason(
            f"`git tag {parsed.positionals[0]}` CREATES a tag, which is a ref "
            "write. Tags are release artifacts: creating one is an Owner "
            "decision, and no current work order authorizes a release.",
            "`git tag --list` and `git tag -l '<pattern>'` are the supported "
            "read forms.",
        )
    return None


def check_git_init(parsed):
    if len(parsed.positionals) > 1:
        return deny_reason(
            "`git init` accepts at most one directory operand; this call "
            f"supplies {len(parsed.positionals)}, so the guard cannot tell "
            "which repository would be created.",
            "`git init [-q] [-b <name>] [--bare] [<directory>]` is the "
            "supported form.",
        )
    return None


def check_git_worktree(parsed):
    if (len(parsed.positionals) != 1
            or parsed.positionals[0] not in GIT_WORKTREE_READ_VERBS):
        verb = parsed.positionals[0] if parsed.positionals else "<no verb>"
        return deny_reason(
            f"`git worktree {verb}` is not a read-only worktree operation. "
            "`add`, `move`, `remove`, `prune`, `repair`, `lock` and `unlock` "
            "create or destroy checkouts and administrative refs outside the "
            "current work order.",
            "`git worktree list` (optionally `--porcelain`/`-v`) is the only "
            "supported form.",
        )
    return None


def check_git_stash(parsed):
    if not parsed.positionals:
        return deny_reason(
            "bare `git stash` STASHES the working tree, reverting uncommitted "
            "work to the last commit. Only the read-only verbs of this family "
            "are supported.",
            "`git stash list` and `git stash show` are the supported forms; "
            "commit work on the work branch instead of shelving it.",
        )
    verb = parsed.positionals[0]
    if verb not in GIT_STASH_READ_VERBS:
        return deny_reason(
            f"`git stash {verb}` mutates or destroys stashed and working-tree "
            "state (`push`, `pop`, `apply`, `drop`, `clear`, `branch`, "
            "`store` all move work an agent did not create).",
            "`git stash list` and `git stash show` are the supported forms.",
        )
    return None


GIT_EXTRA_CHECKS = {
    "branch": check_git_branch,
    "init": check_git_init,
    "worktree": check_git_worktree,
    "stash": check_git_stash,
    "tag": check_git_tag,
    "config": check_git_config,
    "remote": check_git_remote,
    "reflog": check_git_reflog,
    "fetch": check_git_fetch,
}


def git_revspec_secret_denial(sub, parsed):
    """Deny a `<rev>:<path>` operand of `sub` that names a secret blob.

    Only POSITIONALS are examined, so an option VALUE is never treated as a
    path: `git log --grep 'fix: thing'` and `git log --pretty='%h: %s'` carry
    their colon in a value, not an operand. For a pattern-first subcommand the
    first positional is the search pattern, skipped here exactly as it already
    is for the whole-operand scan (`git grep 'a: b' docs/`).
    """
    skip = set()
    if sub in GIT_PATTERN_FIRST_SUBCOMMANDS and parsed.positional_indices:
        skip.add(parsed.positional_indices[0])
    for index, operand in zip(parsed.positional_indices, parsed.positionals):
        if index in skip:
            continue
        path = secret_revspec_path(strip_value(operand))
        if path:
            return secret_read_denial(path)
    return None


def classify_git(argv):
    """Return (denial_or_None, data_indices, text_indices).

    The index sets are relative to `argv` and tell the caller which tokens are
    DATA (an option value, a search pattern) rather than a path or a nested
    command, so a commit message is never read as an identity assignment and
    `git grep terraform docs/` is never read as an invocation of terraform.
    """
    ctx, sub_index, denial = parse_git_globals(argv)
    if denial:
        return denial, set(), set()
    if sub_index is None or sub_index >= len(argv):
        return None, set(), set()
    sub = argv[sub_index]
    if sub == "push":
        denial, parsed = check_git_push(argv, sub_index, ctx)
    elif sub == "commit":
        denial, parsed = check_git_commit(argv, sub_index, ctx)
    elif sub in GIT_SUBCOMMAND_SPECS:
        parsed = parse_argv(argv, GIT_SUBCOMMAND_SPECS[sub], start=sub_index + 1)
        if parsed.error_kind:
            denial = option_denial("git", sub, parsed)
        else:
            extra = GIT_EXTRA_CHECKS.get(sub)
            denial = extra(parsed) if extra else None
    else:
        return denied_git_subcommand(sub), set(), set()
    # Positionals of a git command that PARSED are operands (paths, refs,
    # pathspecs) -- never a nested command. Without this, `git add
    # ./infra/terraform src/` would read as an invocation of terraform.
    data = set(parsed.data_indices) | set(parsed.positional_indices)
    text = set(parsed.text_indices)
    if sub in GIT_PATTERN_FIRST_SUBCOMMANDS and parsed.positional_indices:
        data.add(parsed.positional_indices[0])
        text.add(parsed.positional_indices[0])
    if sub in GIT_PATH_TEST_SUBCOMMANDS:
        # These operands are tested against ignore rules, never opened, so the
        # secret-path READ scan must not fire on them.
        text |= set(parsed.positional_indices)
    if denial is None and sub in GIT_REVSPEC_PATH_SUBCOMMANDS:
        # The caller's operand scan tests the WHOLE token, which `(^|/)`-anchored
        # secret patterns can never match for `HEAD:.env`. Test the path portion
        # of a revspec operand too, or the blob is printed unimpeded.
        denial = git_revspec_secret_denial(sub, parsed)
    return denial, data, text


# ===========================================================================
# FINORA_SECTION_GH
#
# `gh` is DENY BY DEFAULT and enumerated as (noun, verb) pairs. Only reads
# and four narrowly-shaped write grammars exist, plus the Delivery-Controller
# PR class documented at GH_DELIVERY_PR_COMMANDS; everything else -- `pr
# close`, `pr reopen`, `repo edit`, `release create`, `secret set`, `workflow
# run`, `auth switch/login/logout/refresh/setup-git`, `config set`, `alias
# set/import`, `ruleset ...` -- is absent from the table and therefore denied,
# with no denylist to keep in step with gh's release notes.
#
# The `gh api` handler adds three structural rules that a verb list cannot
# express: GET only, no GraphQL, and no file/stdin expansion. Those three are
# also what keeps the API equivalents of a merge (`PUT .../pulls/N/merge`,
# GraphQL `mergePullRequest`) closed while `gh pr merge` is conditionally
# open: only the latter has a base ref the guard can verify.
# ===========================================================================

GH_GLOBAL_FLAGS = {"--version", "--help"}
GH_GLOBAL_SHORT_FLAGS = {"h", "v"}

# --- read grammars: no identity verification required -------------------
GH_READ_COMMANDS = {
    ("pr", "view"): ArgvSpec(
        flags=("--comments", "--web"),
        values=("--json", "--jq", "--template", "--repo"),
        short_flags="cw", short_values="qtR"),
    ("pr", "list"): ArgvSpec(
        flags=("--draft", "--web"),
        values=("--state", "--limit", "--author", "--base", "--head", "--label",
                "--assignee", "--json", "--jq", "--template", "--repo",
                "--search", "--app"),
        short_flags="w", short_values="sLalqtR"),
    ("pr", "status"): ArgvSpec(
        values=("--json", "--jq", "--template", "--repo"),
        short_values="qtR"),
    ("pr", "diff"): ArgvSpec(
        flags=("--patch", "--name-only"),
        values=("--color", "--repo"), short_values="R"),
    ("pr", "checks"): ArgvSpec(
        flags=("--required",),
        values=("--json", "--jq", "--template", "--repo"),
        short_values="qtR"),
    ("issue", "view"): ArgvSpec(
        flags=("--comments", "--web"),
        values=("--json", "--jq", "--template", "--repo"),
        short_flags="cw", short_values="qtR"),
    ("issue", "list"): ArgvSpec(
        flags=("--web",),
        values=("--state", "--limit", "--author", "--label", "--assignee",
                "--json", "--jq", "--template", "--repo", "--search",
                "--milestone", "--app"),
        short_flags="w", short_values="sLalqtR"),
    ("issue", "status"): ArgvSpec(
        values=("--json", "--jq", "--template", "--repo"),
        short_values="qtR"),
    ("repo", "view"): ArgvSpec(
        flags=("--web",),
        values=("--json", "--jq", "--template", "--branch"),
        short_flags="w", short_values="qtb"),
    ("release", "view"): ArgvSpec(
        flags=("--web",),
        values=("--json", "--jq", "--template", "--repo"),
        short_flags="w", short_values="qtR"),
    ("release", "list"): ArgvSpec(
        flags=("--exclude-drafts", "--exclude-pre-releases"),
        values=("--limit", "--json", "--jq", "--template", "--repo",
                "--order", "--exclude-drafts"),
        short_values="LqtR"),
    ("label", "list"): ArgvSpec(
        flags=("--web",),
        values=("--limit", "--search", "--sort", "--order", "--json", "--jq",
                "--template", "--repo"),
        short_flags="w", short_values="LqtR"),
    ("run", "view"): ArgvSpec(
        flags=("--log", "--log-failed", "--verbose", "--exit-status"),
        values=("--job", "--json", "--jq", "--template", "--repo"),
        short_flags="v", short_values="jqtR"),
    ("run", "list"): ArgvSpec(
        values=("--limit", "--workflow", "--branch", "--status", "--user",
                "--event", "--json", "--jq", "--template", "--repo"),
        short_values="LwbusqtR"),
    ("workflow", "view"): ArgvSpec(
        flags=("--web", "--yaml"),
        values=("--ref", "--json", "--jq", "--template", "--repo"),
        short_flags="wy", short_values="rqtR"),
    ("workflow", "list"): ArgvSpec(
        flags=("--all",),
        values=("--limit", "--json", "--jq", "--template", "--repo"),
        short_flags="a", short_values="LqtR"),
    ("auth", "status"): ArgvSpec(
        flags=("--active",), values=("--hostname",), short_values="h"),
    ("config", "get"): ArgvSpec(values=("--host",), short_values="h"),
    ("config", "list"): ArgvSpec(values=("--host",), short_values="h"),
    ("alias", "list"): ArgvSpec(),
    ("cache", "list"): ArgvSpec(
        values=("--limit", "--json", "--jq", "--template", "--repo"),
        short_values="LqtR"),
    ("search", "issues"): ArgvSpec(
        values=("--limit", "--json", "--jq", "--template", "--state",
                "--repo", "--owner", "--author", "--label", "--sort"),
        short_values="LqtR"),
    ("search", "prs"): ArgvSpec(
        values=("--limit", "--json", "--jq", "--template", "--state",
                "--repo", "--owner", "--author", "--label", "--sort"),
        short_values="LqtR"),
}

# --- write grammars: identity MUST verify as the ACET machine account ----
GH_WRITE_COMMANDS = {
    ("pr", "create"): ArgvSpec(
        flags=("--draft", "--fill", "--fill-first", "--fill-verbose",
               "--no-maintainer-edit", "--dry-run"),
        values=("--base", "--head", "--title", "--body", "--body-file",
                "--label", "--assignee", "--reviewer", "--milestone",
                "--project", "--repo"),
        short_flags="d", short_values="BHtbFlarmpR"),
    ("issue", "create"): ArgvSpec(
        values=("--title", "--body", "--body-file", "--label", "--assignee",
                "--milestone", "--project", "--repo"),
        short_values="tbFlampR"),
    ("issue", "comment"): ArgvSpec(
        values=("--body", "--body-file", "--repo"),
        short_values="bFR"),
    ("pr", "comment"): ArgvSpec(
        values=("--body", "--body-file", "--repo"),
        short_values="bFR"),
}

GH_API_SPEC = ArgvSpec(
    flags=("--paginate", "--include", "--silent", "--verbose", "--slurp"),
    values=("--header", "--method", "--raw-field", "--field", "--input",
            "--jq", "--template", "--cache", "--hostname", "--preview"),
    short_flags="i",
    short_values="HXfFqtp",
)

GH_MERGE_NOTE = (
    "closing or reopening a pull request is an Owner decision and is not "
    "delegated to an agent by any current work order (CLAUDE.md section 9)."
)

# ---------------------------------------------------------------------------
# --- Delivery-Controller PR grammars ---------------------------------------
#
# OWNER DECISION, 2026-08-28. A pull request targeting `develop` is INTERNAL
# and must never wait on Human Owner review or an Owner merge. After every
# applicable independent review and check has PASSED, the ACET Delivery
# Controller updates the PR body, marks it ready, and merges it into
# `develop`. The Human Owner reviews and merges only a release PR from
# `develop` to `main`.
#
# This is the single most dangerous capability in the guard, so it is the one
# with the most conditions. It is allowed ONLY when ALL of the following are
# true, and any one of them being unknown is a DENIAL:
#
#   1. the command is exactly `gh pr merge|ready|edit <number> [options]`,
#      parsed against the minimal option tables below -- no `--repo`, no
#      `--auto`, no `--rebase`, no short options, no abbreviations;
#   2. an EXPLICIT PR number is present, and is a plain positive integer.
#      A bare `gh pr merge` acts on the current branch's PR implicitly, which
#      is the same class of accident as a bare `git push`;
#   3. `--admin` is absent -- see GH_ADMIN_FLAG_NOTE. That flag bypasses
#      required status checks and required reviews, i.e. precisely the gate
#      the Owner's decision preserves. It is denied even for a `develop` PR;
#   4. `gh pr merge` names exactly one merge method, and it is one of the
#      repository-approved ones (`--squash`, `--merge`). `--rebase` rewrites
#      the commits it lands and is not approved;
#   5. the acting identity verifies as EXPECTED_ACTOR -- a merge is a
#      mutating operation like any other write in this family;
#   6. the pull request's base ref is POSITIVELY VERIFIED as `develop` by
#      querying it. `main`, any other base, and every failure to determine
#      the base (gh missing, non-zero exit, empty output, malformed JSON,
#      wrong JSON shape, missing/blank `baseRefName`, timeout) are denials.
#      The guard never infers the base and never defaults to allow.
#
# `gh api` equivalents of merging (`PUT .../pulls/N/merge`, GraphQL
# `mergePullRequest`) remain denied by the GET-only and no-GraphQL rules:
# those paths carry no base-ref check, so the sanctioned path is `gh pr merge`
# with the verification above.
#
# AMENDABLE ONLY BY AN APPROVED WORK ORDER + ADR.
# ---------------------------------------------------------------------------
GH_DELIVERY_BASE_REF = "develop"

# Kept below `run()`'s default so that the worst case -- identity probe (8 s)
# plus base-ref probe -- still lands inside the hook's declared 20 s timeout.
GH_BASE_REF_PROBE_TIMEOUT = 6

GH_PR_NUMBER_RE = re.compile(r"^[1-9][0-9]{0,9}$")

GH_PR_MERGE_METHOD_FLAGS = ("--squash", "--merge")

GH_DELIVERY_PR_COMMANDS = {
    ("pr", "merge"): ArgvSpec(flags=("--squash", "--merge", "--delete-branch")),
    ("pr", "ready"): ArgvSpec(),
    ("pr", "edit"): ArgvSpec(values=("--body-file",)),
}

GH_DELIVERY_HINT = (
    "the only Delivery-Controller grammars are `gh pr edit <number> "
    "--body-file <path>`, `gh pr ready <number>` and `gh pr merge <number> "
    "(--squash|--merge) [--delete-branch]`, each on a pull request whose base "
    "ref verifies as `develop`."
)

GH_ADMIN_FLAG_NOTE = (
    "`--admin` merges with administrator privileges, bypassing required status "
    "checks and required reviews. Those checks ARE the gate the Owner's "
    "decision preserves -- the Delivery Controller may merge only AFTER they "
    "pass, so a flag whose entire purpose is to skip them is denied "
    "unconditionally, including on a `develop` pull request and including "
    "with a verified identity."
)


def gh_family_denial(detail, alternative=None):
    return deny_reason(
        f"the `gh` family is DENY-BY-DEFAULT in this repository: {detail} "
        "Only explicitly enumerated read operations, four narrow write "
        "grammars and the Delivery-Controller PR class are allowed, so an "
        "unlisted command fails closed by construction "
        "(CLAUDE.md sections 3 and 9).",
        alternative,
    )


def verify_actor():
    """(ok, detail). Fails CLOSED: missing gh, unreachable API, unparseable
    answer and a wrong login are all 'not verified'."""
    def probe():
        gh_path = shutil.which("gh")
        if not gh_path:
            return False, "the `gh` CLI is not on PATH, so the acting identity cannot be checked"
        rc, out, err = run([gh_path, "api", "user", "--jq", ".login"], timeout=8)
        if rc != 0 or not out:
            detail = (err or "no output").splitlines()[0][:120] if (err or "") else "no output"
            return False, f"`gh api user` did not answer ({detail})"
        if out != EXPECTED_ACTOR:
            return False, f"the authenticated account is '{out}', not '{EXPECTED_ACTOR}'"
        return True, out
    return _cached(("actor",), probe)


def gh_identity_denial(verb_label, detail):
    return deny_reason(
        f"`gh {verb_label}` writes to GitHub, and the acting identity could not "
        f"be verified as the ACET machine account '{EXPECTED_ACTOR}': {detail}. "
        "An unverifiable identity is treated as the wrong identity, never as an "
        "acceptable one -- agent actions must be attributable "
        "(CLAUDE.md section 1).",
        "confirm the machine account is authenticated (`gh auth status`) and "
        "retry; do not re-point the identity with an environment override.",
    )


def gh_resolve_pr_base(number):
    """(base_ref_or_None, detail) for pull request `number`.

    Fails CLOSED on every uncertainty. The base ref is the ONLY thing that
    separates an authorized internal merge from an unauthorized production
    merge, so `None` is returned -- and denied by the caller -- whenever the
    answer is anything other than a well-formed, non-empty `baseRefName`
    string. Reuses the same subprocess/timeout/cache machinery as the identity
    probe, so a hung or missing `gh` cannot stall the hook past its budget.
    """
    def probe():
        gh_path = shutil.which("gh")
        if not gh_path:
            return None, ("the `gh` CLI is not on PATH, so the pull request's "
                          "base branch cannot be read at all")
        rc, out, err = run(
            [gh_path, "pr", "view", number, "--json", "baseRefName"],
            timeout=GH_BASE_REF_PROBE_TIMEOUT,
        )
        query = f"`gh pr view {number} --json baseRefName`"
        if rc != 0:
            detail = ((err or out or "no output").splitlines() or ["no output"])[0][:120]
            return None, f"{query} failed ({detail})"
        if not out:
            return None, f"{query} returned no output"
        try:
            data = json.loads(out)
        except (ValueError, TypeError):
            return None, f"{query} returned a response that is not valid JSON"
        if not isinstance(data, dict):
            return None, f"{query} returned JSON that is not an object"
        base = data.get("baseRefName")
        if not isinstance(base, str) or not base.strip():
            return None, f"{query} returned no usable `baseRefName` field"
        base = base.strip()
        return base, f"the pull request's base ref is '{base}'"
    return _cached(("gh-pr-base", number), probe)


def gh_delivery_denial(label, detail, alternative=None):
    return deny_reason(
        f"`gh {label}` was denied: {detail}", alternative or GH_DELIVERY_HINT
    )


def check_gh_delivery_pr(noun, verb, argv, start):
    """Return (denial_or_None, parsed_or_None) for the Delivery-Controller class."""
    label = f"{noun} {verb}"
    spec = GH_DELIVERY_PR_COMMANDS[(noun, verb)]

    # Checked on the RAW tokens, before anything else, so the message names the
    # real reason rather than "unknown option" -- and so that it fires on
    # `gh pr merge --admin` (no PR number) too. Abbreviations (`--adm`) are
    # already unreachable: they are unknown options in the table below.
    for token in argv[start:]:
        if token == "--admin" or token.startswith("--admin="):
            return deny_reason(
                f"`gh {label} --admin` is denied unconditionally. "
                f"{GH_ADMIN_FLAG_NOTE}",
                "merge without `--admin`, after the required checks and "
                "independent reviews have actually passed.",
            ), None

    parsed = parse_argv(argv, spec, start=start)
    if parsed.error_kind:
        return option_denial("gh", label, parsed, GH_DELIVERY_HINT), parsed

    if len(parsed.positionals) != 1:
        if not parsed.positionals:
            return gh_delivery_denial(
                label,
                "it names no pull request. A bare `gh pr merge` acts on "
                "whatever pull request the CURRENT BRANCH happens to have -- "
                "the same class of accident as a bare `git push` following an "
                "implicit upstream -- so the guard will not infer the target.",
            ), parsed
        return gh_delivery_denial(
            label,
            f"it supplies {len(parsed.positionals)} positional argument(s); "
            "exactly one explicit pull-request NUMBER is required so that the "
            "base ref can be verified for a single, named pull request.",
        ), parsed

    number = parsed.positionals[0]
    if not GH_PR_NUMBER_RE.match(number):
        return gh_delivery_denial(
            label,
            f"'{number}' is not a plain pull-request number. A URL or a branch "
            "name would make the guard resolve the target differently from the "
            "way it verifies the base ref, so only a decimal number is "
            "accepted.",
        ), parsed

    if verb == "merge":
        methods = [flag for flag in GH_PR_MERGE_METHOD_FLAGS if parsed.has(flag)]
        if len(methods) != 1:
            detail = (
                "it names no merge method, so the method would come from the "
                "repository default or an interactive prompt the guard cannot "
                "see"
                if not methods else
                f"it names {len(methods)} merge methods ({', '.join(methods)}), "
                "so which one would apply is ambiguous"
            )
            return gh_delivery_denial(
                label,
                f"{detail}. The repository-approved merge methods are "
                f"{' and '.join('`%s`' % f for f in GH_PR_MERGE_METHOD_FLAGS)}; "
                "`--rebase` rewrites the commits it lands and is not approved.",
            ), parsed

    if verb == "edit" and not parsed.has("--body-file"):
        return gh_delivery_denial(
            label,
            "`gh pr edit` is allowed only in its `--body-file <path>` form. "
            "Every other `pr edit` option changes something else about the "
            "pull request -- `--base` in particular RETARGETS it, which would "
            "move a verified `develop` pull request onto `main`.",
        ), parsed

    ok, detail = verify_actor()
    if not ok:
        return gh_identity_denial(label, detail), parsed

    base, base_detail = gh_resolve_pr_base(number)
    if base is None:
        return deny_reason(
            f"`gh {label} {number}` was denied because the pull request's base "
            f"ref could NOT be determined: {base_detail}. This class is allowed "
            f"only against a base ref positively verified as "
            f"`{GH_DELIVERY_BASE_REF}`, and an unverifiable base is treated "
            "exactly like a forbidden one. The guard does not infer the base, "
            "does not fall back to a default, and does not allow on doubt: a "
            "merge is irreversible from the agent's side, so 'unknown' must "
            "never mean 'allowed'.",
            "confirm `gh` is authenticated and reachable, then re-run; if the "
            "pull request number is wrong, correct it. Do not work around the "
            "check.",
        ), parsed
    if base != GH_DELIVERY_BASE_REF:
        production = ""
        if base in PROTECTED_BRANCHES:
            production = (
                " That is the PRODUCTION branch: only a release pull request "
                "from `develop` reaches `main`, and reviewing and merging it "
                "is the Human Owner's, never an agent's "
                "(CLAUDE.md sections 3 and 9)."
            )
        return deny_reason(
            f"`gh {label} {number}` targets a pull request whose base ref is "
            f"'{base}', not `{GH_DELIVERY_BASE_REF}` ({base_detail}).{production} "
            "The Owner's 2026-08-28 decision delegates to the Delivery "
            f"Controller exactly one merge target -- `{GH_DELIVERY_BASE_REF}` "
            "-- and nothing else in this family is waivable.",
            "leave this pull request to the Human Owner; the Delivery "
            f"Controller merges only pull requests based on "
            f"`{GH_DELIVERY_BASE_REF}`.",
        ), parsed
    return None, parsed


def normalize_api_endpoint(endpoint):
    """Collapse the spellings that used to slip past an endpoint pattern:
    an absolute api.github.com URL, `//`, `./` segments and a query string."""
    path = endpoint.strip().strip("'\"")
    path = re.sub(r"^https?://[^/]+/", "", path)
    path = path.split("?", 1)[0].split("#", 1)[0]
    segments = []
    for segment in path.split("/"):
        if segment in ("", "."):
            continue
        segments.append(segment)
    return "/".join(segments)


def check_gh_api(argv, start):
    parsed = parse_argv(argv, GH_API_SPEC, start=start)
    if parsed.error_kind:
        return option_denial(
            "gh", "api", parsed,
            "`gh api` is restricted to GET reads; an option outside that "
            "grammar needs an approved work order.",
        ), parsed
    if parsed.has("--hostname"):
        return deny_reason(
            "`gh api --hostname` re-selects which GitHub host (and therefore "
            "which credential) the call authenticates against.",
            "call the default host, or raise a decision request.",
        ), parsed
    if parsed.has("--input"):
        return deny_reason(
            "`gh api --input` sends a request body read from a file or stdin. "
            "The guard cannot inspect that body, so it cannot rule out a "
            "mutation -- and a body it cannot read is denied, not assumed safe.",
            "make the read with query parameters instead.",
        ), parsed
    method = (parsed.value_of("--method", "-X") or "GET").strip().strip("'\"").upper()
    if method != "GET":
        return deny_reason(
            f"`gh api -X {method}` is a WRITE through the REST API. Every "
            "Owner-only operation this guard denies at the command level -- "
            "merging a PR, editing repository settings, moving a ref, writing "
            "contents, creating a release, setting a secret, changing branch "
            "protection -- is reachable through a non-GET `gh api` call, so "
            "`gh api` is restricted to GET.",
            "read with GET; a write needs an approved work order and, for "
            "Owner-only settings, the Owner acting directly on GitHub.",
        ), parsed
    for key in ("-f", "--raw-field", "-F", "--field", "-p", "--preview"):
        for value in parsed.values.get(key, []):
            if value.startswith("@") or "=@" in value:
                return deny_reason(
                    f"`gh api {key} {value}` expands a FILE or stdin (`@path`, "
                    "`key=@path`, `@-`) into the request. The guard cannot read "
                    "what that file will contain at execution time, so the call "
                    "cannot be classified and is denied.",
                    "pass the value inline, or make the read without it.",
                ), parsed
    endpoint = parsed.positionals[0] if parsed.positionals else ""
    if endpoint.startswith("@"):
        return deny_reason(
            "`gh api @<file>` takes its endpoint from a file the guard cannot read.",
            "name the endpoint inline.",
        ), parsed
    normalized = normalize_api_endpoint(endpoint)
    if normalized.split("/", 1)[0].lower() == "graphql":
        return deny_reason(
            "`gh api graphql` executes a GraphQL document, and GraphQL "
            "execution is denied outright. A GraphQL endpoint reaches the same "
            "mutations as REST (`mergePullRequest` is the obvious one) through "
            "a single document whose read/write nature depends on text the "
            "guard would have to parse as a second language -- and which can "
            "arrive from a file, from stdin, or behind an alias. Distinguishing "
            "'query' from 'mutation' by inspection is the enumerate-badness "
            "mistake this architecture exists to avoid.",
            "use the REST endpoints, which this guard restricts to GET: "
            "`gh api repos/<owner>/<repo>/... --jq ...`.",
        ), parsed
    return None, parsed


def argv_index_sets(parsed):
    """(non-command indices, non-path indices) for a parsed family command."""
    return (set(parsed.data_indices) | set(parsed.positional_indices),
            set(parsed.text_indices))


def classify_gh(argv):
    """Return (denial_or_None, data_indices, text_indices)."""
    i = 1
    n = len(argv)
    while i < n and argv[i].startswith("-"):
        tok = argv[i]
        name = tok.split("=", 1)[0]
        if name in GH_GLOBAL_FLAGS or (
            not tok.startswith("--")
            and len(tok) > 1
            and all(ch in GH_GLOBAL_SHORT_FLAGS for ch in tok[1:])
        ):
            i += 1
            continue
        return deny_reason(
            f"`gh {tok}` is not a global option this guard accepts. "
            "`--config-dir` in particular re-selects the whole gh "
            "configuration -- including which account is authenticated -- for "
            "this invocation, and the guard verified identity against the "
            "configuration it can see.",
            "run gh without the global override.",
        ), set(), set()
    if i >= n:
        return None, set(), set()
    noun = argv[i]
    if noun == "api":
        denial, parsed = check_gh_api(argv, i + 1)
        data, text = argv_index_sets(parsed)
        return denial, data, text
    verb = argv[i + 1] if i + 1 < n else ""
    key = (noun, verb)
    if key in GH_READ_COMMANDS:
        parsed = parse_argv(argv, GH_READ_COMMANDS[key], start=i + 2)
        if parsed.error_kind:
            hint = None
            if key == ("auth", "status"):
                hint = ("`--show-token` and `--show-secrets` print live "
                        "credentials to the transcript and are denied "
                        "unconditionally, whatever the identity.")
            data, text = argv_index_sets(parsed)
            return option_denial("gh", f"{noun} {verb}", parsed, hint), data, text
        data, text = argv_index_sets(parsed)
        return None, data, text
    if key in GH_WRITE_COMMANDS:
        parsed = parse_argv(argv, GH_WRITE_COMMANDS[key], start=i + 2)
        data, text = argv_index_sets(parsed)
        if parsed.error_kind:
            return option_denial("gh", f"{noun} {verb}", parsed), data, text
        if key == ("pr", "create"):
            if not parsed.has("--draft", "-d"):
                return deny_reason(
                    "`gh pr create` is allowed only in its DRAFT form. Work "
                    "reaches `develop` through a draft pull request that "
                    "independent QA, security and failure review sign off on "
                    "before it is marked ready (CLAUDE.md sections 4 and 7).",
                    "add `--draft`.",
                ), data, text
            base = (parsed.value_of("--base", "-B") or "").strip().strip("'\"")
            if not base:
                return deny_reason(
                    "`gh pr create` was called without `--base`, so the pull "
                    "request would target the repository's default branch. "
                    "Internal work targets `develop`; only a release PR targets "
                    "`main`, and that is the Owner's to open.",
                    "pass `--base develop`.",
                ), data, text
            if base in PROTECTED_BRANCHES and base != "develop":
                return deny_reason(
                    f"`gh pr create --base {base}` opens a pull request against "
                    "the production branch. Only a release PR from `develop` "
                    "reaches `main`, and escalating a release is the Owner's "
                    "decision, not an agent's (CLAUDE.md sections 3 and 9).",
                    "target `develop` with `--base develop`.",
                ), data, text
        ok, detail = verify_actor()
        if not ok:
            return gh_identity_denial(f"{noun} {verb}", detail), data, text
        return None, data, text
    if key in GH_DELIVERY_PR_COMMANDS:
        denial, parsed = check_gh_delivery_pr(noun, verb, argv, i + 2)
        if parsed is None:
            return denial, set(), set()
        data, text = argv_index_sets(parsed)
        return denial, data, text
    if not verb:
        return gh_family_denial(
            f"`gh {noun}` was called without one of the enumerated read verbs."
        ), set(), set()
    if key in (("pr", "close"), ("pr", "reopen")):
        return deny_reason(
            f"`gh {noun} {verb}` is denied: {GH_MERGE_NOTE}",
            "report the evidence in the pull request and leave the state change "
            "to the Owner or to the Delivery Controller.",
        ), set(), set()
    return gh_family_denial(
        f"`gh {noun} {verb}` is not an enumerated operation.",
        "reads (`pr view/list/diff/checks`, `issue view/list`, `repo view`, "
        "`release view/list`, `label list`, `run/workflow view/list`, "
        "`auth status`, `config get/list`, `alias list`, `gh api` GET), the "
        "draft-PR / issue-creation / comment grammars, and the "
        "Delivery-Controller class (`pr edit --body-file`, `pr ready`, "
        "`pr merge`, each only against a base ref that verifies as "
        "`develop`) are the whole allowed surface. Repository administration "
        "-- visibility, collaborators, "
        "rulesets, default branch, security settings, secrets, workflows, "
        "releases -- is outside every agent's authority regardless of work "
        "order wording, and belongs to the Owner directly on GitHub.",
    ), set(), set()


# ===========================================================================
# FINORA_SECTION_DEPLOY
#
# Deployment, provisioning, publication and credential-material binaries are
# denied in COMMAND POSITION only. A path operand that merely contains the
# word (`git add infra/terraform`, `ls docs/aws`, `rm -rf build/vercel`) and a
# trailing mention (`which terraform`, `command -v aws`, `echo 'terraform'`)
# are not invocations and are allowed -- that distinction is structural, not a
# list of exceptions.
# ===========================================================================

def classify_deploy(argv):
    name = basename(argv[0])
    return deny_reason(
        f"`{name}` is a deployment / infrastructure-provisioning tool. No "
        "current work order authorizes a deployment, an environment, or any "
        "production action, and no agent may take one (CLAUDE.md section 9). "
        "The whole binary is denied in command position rather than a list of "
        "its dangerous subcommands, because `apply`, `up`, `deploy`, `sync` "
        "and their aliases are not enumerable across these tools.",
        "if infrastructure work is genuinely in scope, it needs an approved "
        "work order naming it, and the action belongs to the Owner.",
    )


def classify_publication(argv):
    name = basename(argv[0])
    return deny_reason(
        f"`{name}` publishes or builds distributable artifacts (images, "
        "packages, registries). No current work order authorizes building or "
        "publishing an artifact, and publication is a production action.",
        "raise a decision request if artifact publication is genuinely in "
        "scope for this work order.",
    )


def classify_credential(argv):
    name = basename(argv[0])
    return deny_reason(
        f"`{name}` reads or writes stored credential material. A guard that "
        "verifies identity cannot also hand out the credential that identity "
        "rests on, and a credential must never reach the transcript "
        "(docs/security/secrets-policy.md).",
        "ask the Owner for any value you need through a channel that is not "
        "the repository.",
    )


def classify_package_manager(argv):
    """Package managers stay usable (`npm test`); only publication and
    authentication verbs enter the restricted family."""
    name = basename(argv[0])
    for token in argv[1:]:
        if token.startswith("-"):
            continue
        if token in PACKAGE_PUBLICATION_VERBS:
            return deny_reason(
                f"`{name} {token}` publishes an artifact or changes registry "
                "authentication. Neither is authorized by any current work "
                "order, and both are production actions.",
                f"other `{name}` subcommands are unaffected; publication needs "
                "an approved work order.",
            )
        break
    return None


def classify_family_command(argv):
    """Classify one restricted-family simple command.

    Returns (denial_or_None, data_indices, text_indices) with indices relative
    to `argv`."""
    name = basename(argv[0])
    family = family_of(name)
    if family == FAMILY_GIT:
        return classify_git(argv)
    if family == FAMILY_GH:
        return classify_gh(argv)
    if family == FAMILY_DEPLOY:
        return classify_deploy(argv), set(), set()
    if family == FAMILY_PUBLICATION:
        return classify_publication(argv), set(), set()
    if family == FAMILY_CREDENTIAL:
        return classify_credential(argv), set(), set()
    return None, set(), set()


# ===========================================================================
# FINORA_SECTION_DISPATCH
#
# One simple command at a time: identity assignments, nested command strings,
# secret operands, and restricted-family classification at EVERY token
# position rather than only the first.
# ===========================================================================

SECRET_WRITE_HEADS = WRITE_ARG_COMMANDS | {"cp", "dd", "rsync", "scp"}


def is_identity_var(name):
    if name in IDENTITY_ENV_VARS:
        return True
    return any(pattern.match(name) for pattern in IDENTITY_ENV_VAR_PATTERNS)


def identity_denial(name, form):
    return deny_reason(
        f"{form} sets, clears or overrides `{name}`, which selects WHICH GitHub "
        "or Git identity -- and which configuration, credential helper or "
        "transport -- the following command runs as. The guard verifies "
        "identity in its OWN environment, so it cannot vouch for a command that "
        "replaces that environment; and agent actions must remain attributable "
        f"to '{EXPECTED_ACTOR}' (CLAUDE.md sections 1 and 6). This is denied "
        "whatever the wrapped command is, including a read-only one.",
        "run the command without the environment override.",
    )


def check_identity_assignment(name, token):
    if is_identity_var(name):
        return identity_denial(name, f"the assignment prefix `{token}`")
    return None


def check_identity_unset(name, form):
    if is_identity_var(name):
        return identity_denial(name, form)
    return None


def unparseable_denial(line):
    hint = ""
    for pattern, label in UNPARSEABLE_HIGH_CONFIDENCE:
        if pattern.search(line):
            hint = (f" The text that could not be parsed contains what looks "
                    f"like {label}, which raises rather than lowers the cost of "
                    "guessing.")
            break
    return deny_reason(
        "this command could not be tokenized safely (unbalanced quoting, or a "
        f"quoted string longer than the {MAX_ABSORB_LINES}-line absorption "
        f"bound), so the guard could not tell what it would run.{hint} "
        "Unparseable input is denied: 'I could not understand this, therefore "
        "it is safe' is the wrong direction.",
        "simplify the quoting -- write a long body to a file with the Write "
        "tool and pass the path -- or split the chain into separate tool calls.",
    )


def depth_denial():
    return deny_reason(
        f"this command nests command substitutions or shell payloads more "
        f"deeply than the guard will analyse ({MAX_PARSE_DEPTH} levels). "
        "Reaching the bound is treated exactly like failing to parse: denied. "
        "An analysis that stops early must not report 'allowed'.",
        "flatten the nesting into separate tool calls.",
    )


def command_position_name(token):
    """Binary name a NON-FIRST token invokes, or None if it is a mention.

    Bare names (`git`, `terraform`) and explicit executable paths (`/x`,
    `./x`, `../x`, `~/x`) are invocations when at least one more token
    follows -- that is the wrapper shape, recognised without naming a single
    wrapper. A word inside a path operand (`infra/terraform`, `docs/aws`,
    `build/vercel`, `src/renderer`) is a mention, and so is a trailing word
    (`which terraform`, `command -v aws`, `echo 'terraform'`).
    """
    if not token or token.startswith("-"):
        return None
    if any(ch.isspace() for ch in token):
        return None
    if "/" not in token:
        return token
    if token.startswith(("/", "./", "../", "~/")):
        return basename(token)
    return None


def analyze_shell_invocation(argv, depth):
    """`sh -c`, `bash -lc`, `bash -o pipefail -c`, `busybox sh -c`: the -c
    operand is a command LIST and is re-parsed."""
    i = 1
    n = len(argv)
    if basename(argv[0]) == "busybox" and i < n and basename(argv[i]) in SHELL_BINARIES:
        i += 1
    while i < n:
        token = argv[i]
        if token in SHELL_VALUE_OPTS:
            i += 2
            continue
        if token.startswith("--"):
            i += 1
            continue
        if token.startswith("-") and len(token) > 1:
            if "c" in token[1:] and i + 1 < n:
                denial = analyze_text(argv[i + 1], depth + 1)
                if denial:
                    return denial
                i += 2
                continue
            i += 1
            continue
        break
    return None


def analyze_env_invocation(argv, depth):
    """`env` re-selects the environment the next command inherits."""
    i = 1
    n = len(argv)
    while i < n:
        token = argv[i]
        if not token.startswith("-") or token == "-":
            break
        if token == "--":
            break
        if token in ("-i", "--ignore-environment", "-0", "--null"):
            if token in ("-i", "--ignore-environment"):
                return identity_denial(
                    "the whole environment",
                    "`env -i` starts the command with an EMPTY environment, which",
                )
            i += 1
            continue
        name = None
        if token in ("-u", "--unset"):
            if i + 1 >= n:
                break
            name, step = argv[i + 1], 2
        elif token.startswith("--unset="):
            name, step = token.split("=", 1)[1], 1
        elif token.startswith("-u") and len(token) > 2:
            name, step = token[2:], 1
        if name is not None:
            denial = check_identity_unset(name, f"`env` unsetting `{name}`")
            if denial:
                return denial
            i += step
            continue
        payload = None
        if token in ("-S", "--split-string"):
            if i + 1 < n:
                payload, step = argv[i + 1], 2
        elif token.startswith("--split-string="):
            payload, step = token.split("=", 1)[1], 1
        elif token.startswith("-S") and len(token) > 2:
            payload, step = token[2:], 1
        if payload is not None:
            denial = analyze_text(payload, depth + 1)
            if denial:
                return denial
            i += step
            continue
        if token in ("-C", "--chdir"):
            i += 2
            continue
        i += 1
    return None


def analyze_dash_c_invocation(argv, depth):
    """`script -qc '<cmd>'`, `su -c '<cmd>'`, `doas -c '<cmd>'`."""
    n = len(argv)
    for i in range(1, n - 1):
        token = argv[i]
        if token == "--command" or (
            token.startswith("-") and not token.startswith("--") and token.endswith("c")
        ):
            denial = analyze_text(argv[i + 1], depth + 1)
            if denial:
                return denial
    return None


def analyze_command_string_positional(argv, depth):
    """`watch '<cmd>'`, `eval '<cmd>'`: positionals are command strings."""
    for token in argv[1:]:
        if token.startswith("-"):
            continue
        denial = analyze_text(token, depth + 1)
        if denial:
            return denial
    return None


def analyze_alias_definition(argv, depth):
    for token in argv[1:]:
        if token.startswith("-"):
            continue
        match = ENV_ASSIGN_RE.match(token)
        if not match:
            continue
        denial = analyze_text(match.group(2), depth + 1)
        if denial:
            return denial
    return None


def analyze_env_builtin(argv):
    head = basename(argv[0])
    for token in argv[1:]:
        if token.startswith("-"):
            continue
        name = token.split("=", 1)[0]
        denial = check_identity_unset(name, f"`{head} {token}`")
        if denial:
            return denial
    return None


def analyze_special_head(head, argv, depth):
    if head in SHELL_BINARIES:
        return analyze_shell_invocation(argv, depth)
    if head == "env":
        return analyze_env_invocation(argv, depth)
    if head in DASH_C_COMMAND_BINARIES:
        return analyze_dash_c_invocation(argv, depth)
    if head in COMMAND_STRING_POSITIONAL_BINARIES:
        return analyze_command_string_positional(argv, depth)
    if head in ALIAS_DEFINING_BUILTINS:
        return analyze_alias_definition(argv, depth)
    if head in ENV_MUTATING_BUILTINS:
        return analyze_env_builtin(argv)
    return None


def analyze_simple_command(tokens, reads, writes, depth):
    if budget_exceeded():
        return budget_denial()
    tokens = normalize_tokens(tokens)
    if len(tokens) > MAX_TOKENS_PER_COMMAND:
        return oversize_denial("token-count", MAX_TOKENS_PER_COMMAND, len(tokens))

    for operand in reads:
        candidate = strip_value(operand)
        if matches_secret_path(candidate):
            return secret_read_denial(candidate)
    for operand in writes:
        candidate = strip_value(operand)
        if matches_secret_path(candidate):
            return secret_write_denial(candidate)
    if not tokens:
        return None

    offset = 0
    while offset < len(tokens):
        match = ENV_ASSIGN_RE.match(tokens[offset])
        if not match:
            break
        denial = check_identity_assignment(match.group(1), tokens[offset])
        if denial:
            return denial
        offset += 1
    argv = tokens[offset:]
    if not argv:
        return None

    head = basename(argv[0])
    denial = analyze_special_head(head, argv, depth)
    if denial:
        return denial

    pattern_data = data_operand_indices(argv)
    command_exempt = set(pattern_data)
    secret_exempt = set(pattern_data)

    if family_of(head):
        denial, data_indices, text_indices = classify_family_command(argv)
        if denial:
            return denial
        command_exempt |= data_indices
        secret_exempt |= text_indices
    elif head in PACKAGE_MANAGERS:
        denial = classify_package_manager(argv)
        if denial:
            return denial

    last = len(argv) - 1
    for index in range(1, len(argv)):
        if index in secret_exempt:
            continue
        candidate = strip_value(argv[index])
        if not candidate or candidate.startswith("-"):
            continue
        if matches_secret_path(candidate):
            if head in SECRET_WRITE_HEADS and index == last:
                return secret_write_denial(candidate)
            return secret_read_denial(candidate)

    slices = 0
    for index in range(1, len(argv) - 1):
        if budget_exceeded():
            return budget_denial()
        if index in command_exempt:
            continue
        name = command_position_name(argv[index])
        if not name:
            continue
        family = family_of(name)
        if not family and name not in PACKAGE_MANAGERS:
            continue
        slices += 1
        if slices > MAX_FAMILY_SLICES:
            return oversize_denial("restricted-family-slice", MAX_FAMILY_SLICES, slices)
        back = index - 1
        while back >= 0:
            match = ENV_ASSIGN_RE.match(argv[back])
            if not match:
                break
            denial = check_identity_assignment(match.group(1), argv[back])
            if denial:
                return denial
            back -= 1
        sub_argv = argv[index:]
        if family:
            denial, _, _ = classify_family_command(sub_argv)
        else:
            denial = classify_package_manager(sub_argv)
        if denial:
            return denial
    return None


# ===========================================================================
# FINORA_SECTION_LINES
# ===========================================================================

CONTINUATION_RE = re.compile(r"\\\n")

LITERAL_EMITTERS = {"echo", "printf"}


def is_bare_shell_reader(tokens):
    """True when this simple command is a shell that will read its command
    list from STDIN (`... | sh`), rather than from `-c` or a script file.

    A body fed to a shell through a heredoc is already re-parsed; leaving the
    pipeline spelling uninspected would make the guard's coverage depend on a
    formatting choice, which is the same argument that closed the heredoc case.
    """
    if not tokens:
        return False
    head = basename(tokens[0])
    if head not in SHELL_BINARIES:
        return False
    i = 1
    n = len(tokens)
    if head == "busybox":
        if i < n and basename(tokens[i]) in SHELL_BINARIES:
            i += 1
        else:
            return False
    while i < n:
        token = tokens[i]
        if token in SHELL_VALUE_OPTS:
            i += 2
            continue
        if token.startswith("-") and len(token) > 1:
            if not token.startswith("--") and "c" in token[1:]:
                return False        # `-c` payload: analysed on its own path
            i += 1
            continue
        return False                # a script FILE operand, not stdin
    return True


def analyze_piped_shell_input(parsed, depth):
    """`echo '<command>' | sh` and `printf ... | bash`: the literal text an
    emitter produces on the same line becomes the shell's command list."""
    if not any(is_bare_shell_reader(tokens) for tokens, _, _ in parsed):
        return None
    for tokens, _, _ in parsed:
        if not tokens or basename(tokens[0]) not in LITERAL_EMITTERS:
            continue
        for argument in tokens[1:]:
            if argument.startswith("-"):
                continue
            denial = analyze_text(argument, depth + 1)
            if denial:
                return denial
    return None


def analyze_lines(lines, depth):
    i = 0
    total = len(lines)
    while i < total:
        if budget_exceeded():
            return budget_denial()
        buffer = lines[i]
        j = i + 1
        absorbed = 0
        parsed = None
        inners = []
        while True:
            if len(buffer) > MAX_LINE_CHARS:
                return oversize_denial("line-length", MAX_LINE_CHARS, len(buffer))
            cleaned, inners = extract_command_substitutions(buffer)
            try:
                parsed = split_line_into_simple_commands(cleaned)
                break
            except ParseFailure:
                if (absorbed >= MAX_ABSORB_LINES
                        or len(buffer) >= MAX_ABSORB_CHARS
                        or j >= total):
                    return unparseable_denial(buffer)
                buffer = buffer + "\n" + lines[j]
                j += 1
                absorbed += 1
                if budget_exceeded():
                    return budget_denial()
        for inner in inners:
            denial = analyze_text(inner, depth + 1)
            if denial:
                return denial
        denial = analyze_piped_shell_input(parsed, depth)
        if denial:
            return denial
        for tokens, reads, writes in parsed:
            denial = analyze_simple_command(tokens, reads, writes, depth)
            if denial:
                return denial
        i = j
    return None


def analyze_text(text, depth):
    """Entry point for one command string, at nesting level `depth`."""
    if depth > MAX_PARSE_DEPTH:
        return depth_denial()
    if budget_exceeded():
        return budget_denial()
    if not text or not text.strip():
        return None
    if len(text) > MAX_COMMAND_CHARS:
        return oversize_denial("command-length", MAX_COMMAND_CHARS, len(text))
    text = CONTINUATION_RE.sub(" ", text)
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        return oversize_denial("line-count", MAX_LINES, len(lines))
    kept, shell_bodies, error = strip_heredoc_bodies(text)
    if error:
        return error
    for body in shell_bodies:
        denial = analyze_text(body, depth + 1)
        if denial:
            return denial
    return analyze_lines(kept, depth)


# ===========================================================================
# FINORA_SECTION_TOOLS
#
# Non-Bash tools. `Read`/`Grep`/`Glob` reach a secret file without a shell,
# and `Write`/`Edit`/`MultiEdit`/`NotebookEdit` create or overwrite one --
# a rule that denies `echo x > .env` while allowing `Write(".env")` is a rule
# contradicting itself. `.claude/settings.json` carries an independent
# `permissions.deny` block for the read side, so the two layers fail
# independently.
# ===========================================================================

READ_PATH_TOOLS = {"Read"}
WRITE_PATH_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
SEARCH_TOOLS = {"Grep", "Glob"}
PATH_TOOLS = READ_PATH_TOOLS | WRITE_PATH_TOOLS | SEARCH_TOOLS

GLOB_WILDCARDS = re.compile(r"\*\*/|[*?]|\[[^\]]*\]")


def matches_secret_glob(pattern):
    """A path GLOB is a secret-path match when the literal part of it is.

    `**/.env*` and `**/*.pem` name secret files as surely as `.env` does, and
    neither survives a plain path regex. `**/*.md` and `**/*.template` do not.
    """
    if not pattern:
        return False
    if matches_secret_path(pattern):
        return True
    literal = GLOB_WILDCARDS.sub("", pattern)
    literal = literal.strip()
    if not literal or literal in (".", "/", "./"):
        return False
    return matches_secret_path(literal)


def analyze_tool_paths(tool_name, tool_input):
    if tool_name in READ_PATH_TOOLS:
        for key in ("file_path", "notebook_path", "path"):
            candidate = tool_input.get(key)
            if isinstance(candidate, str) and matches_secret_path(candidate):
                return secret_read_denial(candidate)
        return None
    if tool_name in WRITE_PATH_TOOLS:
        for key in ("file_path", "notebook_path", "path"):
            candidate = tool_input.get(key)
            if isinstance(candidate, str) and matches_secret_path(candidate):
                return secret_write_denial(candidate)
        return None
    if tool_name in SEARCH_TOOLS:
        path = tool_input.get("path")
        if isinstance(path, str) and matches_secret_path(path):
            return secret_read_denial(path)
        # `Glob`'s pattern is a PATH pattern; `Grep`'s pattern is CONTENT and
        # is deliberately not matched (FR-29), but its `glob` path filter is.
        if tool_name == "Glob":
            pattern = tool_input.get("pattern")
            if isinstance(pattern, str) and matches_secret_glob(pattern):
                return secret_read_denial(pattern)
        else:
            for key in ("glob", "path_filter"):
                value = tool_input.get(key)
                if isinstance(value, str) and matches_secret_glob(value):
                    return secret_read_denial(value)
        return None
    return None


# ===========================================================================
# FINORA_SECTION_MAIN
# ===========================================================================

def emit_denial(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"{HOOK_TAG} {reason}",
        }
    }))


def internal_error_denial(exc):
    return deny_reason(
        "the guard raised an internal error while analysing this command "
        f"({type(exc).__name__}), so its rules were NOT all evaluated. A "
        "half-completed analysis is treated as an unfinished one: denied. "
        "This is a bug in the guard, not a policy statement about the command.",
        "report the failure (it is a hook defect) and split or simplify the "
        "command; tool calls that do not analyse a shell command are "
        "unaffected, so the repository stays editable.",
    )


def main():
    try:
        raw = sys.stdin.read()
    except Exception:  # noqa: BLE001 - stdin is not ours to trust
        return 0
    if not raw or not raw.strip():
        return 0
    try:
        payload = json.loads(raw)
    except (ValueError, TypeError):
        # Malformed stdin is produced by the harness, not by the agent:
        # denying every tool call over it would brick the session.
        return 0
    if not isinstance(payload, dict):
        return 0
    tool_name = payload.get("tool_name")
    tool_input = payload.get("tool_input")
    if not isinstance(tool_name, str):
        return 0
    if not isinstance(tool_input, dict):
        tool_input = {}

    start_budget()
    reason = None
    if tool_name == "Bash":
        command = tool_input.get("command")
        if isinstance(command, str) and command.strip():
            try:
                reason = analyze_text(command, 0)
            except Exception as exc:  # noqa: BLE001
                # Shell commands fail CLOSED on an internal error: this is the
                # surface the guard exists for.
                reason = internal_error_denial(exc)
    elif tool_name in PATH_TOOLS:
        try:
            reason = analyze_tool_paths(tool_name, tool_input)
        except Exception as exc:  # noqa: BLE001
            # The path surface fails OPEN with a visible note, deliberately:
            # denying every Write/Edit would remove the only way to repair a
            # broken guard from inside the session (FR-02, self-locking).
            sys.stderr.write(
                f"{HOOK_TAG} internal error in path analysis "
                f"({type(exc).__name__}); this tool call was NOT checked.\n"
            )
            reason = None

    if reason:
        emit_denial(reason)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(
            f"{HOOK_TAG} internal error ({type(exc).__name__}); the hook exited "
            "without a decision and this tool call was NOT checked.\n"
        )
        sys.exit(0)
