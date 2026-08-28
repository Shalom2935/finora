# Project subagents

Role definitions for Finora's Claude Code project subagents. Each file is
one focused role with least-privilege tools — see `CLAUDE.md` section 1 for
the authority table these implement, and
`docs/governance/raci.md` for who is responsible/accountable for what.

**Do not start all of these by default.** The Engineering Lead selects only
the minimum set a given work order actually needs. Review roles
(QA/security/failure) stay independent of the implementation they assess.

> **What "least privilege" does and does not deliver here.** The `tools:`
> grants restrict *which tool types* a role may call, not which files or
> paths it may touch. Eleven of the thirteen roles hold `Bash`, and `Bash`
> (like `Write`) can modify any file — so for file mutation the grants
> separate nothing. Only `solution-architect` and `ux-designer`, which hold
> no `Bash`, are genuinely constrained by their grants. **Reviewer
> independence is a prompt-level and human-review-level control, not a
> technical one.** Treat the diff a human reads as the real boundary.

> This is the **first** `.claude/agents/` directory created in this
> repository. Per the BOOT-001 work order, restart Claude Code before
> relying on these as invokable project subagents — the session that
> created them keeps using built-in delegation until then.

## Roles

| File | Role | Summary |
|---|---|---|
| [`engineering-lead.md`](engineering-lead.md) | Engineering Lead | Plans/coordinates execution of one work order; selects the minimum subagents needed. |
| [`project-scribe.md`](project-scribe.md) | Project Scribe | Owns status, decisions, requirement deltas, and traceability in Git. |
| [`requirements-engineer.md`](requirements-engineer.md) | Requirements Engineer | Turns owner intent into traceable, certainty-labeled requirements. |
| [`financial-domain-analyst.md`](financial-domain-analyst.md) | Financial Domain Analyst | Researches personal-finance domain concepts to inform requirements. |
| [`solution-architect.md`](solution-architect.md) | Solution Architect | Records authorized architecture-boundary decisions as ADRs. |
| [`ux-designer.md`](ux-designer.md) | UX Designer | Defines UX principles/flows at the requirements level. |
| [`backend-engineer.md`](backend-engineer.md) | Backend Engineer | Implements `apps/api`, once a work order authorizes it (not BOOT-001). |
| [`frontend-engineer.md`](frontend-engineer.md) | Frontend Engineer | Implements `apps/client`, once a work order authorizes it (not BOOT-001). |
| [`sync-reliability-engineer.md`](sync-reliability-engineer.md) | Sync / Reliability Engineer | Implements offline/sync consistency, once authorized (not BOOT-001). |
| [`platform-engineer.md`](platform-engineer.md) | Platform Engineer | Repository tooling and (once separately approved) CI bootstrapping. |
| [`qa-engineer.md`](qa-engineer.md) | QA Engineer | Independent verification of a work order against its acceptance criteria. |
| [`security-reviewer.md`](security-reviewer.md) | Security Reviewer | Independent review for secrets exposure, privilege creep, unsafe hooks. |
| [`failure-reviewer.md`](failure-reviewer.md) | Failure Reviewer | Independent reasoning about how a change could fail. |

## Validating a subagent file

Each file needs valid YAML frontmatter (`name`, `description`, `tools`), a
unique lowercase-hyphenated `name` matching its filename, and the sections
listed in `docs/quality/evidence-policy.md`'s subagent-definition row
(mission, in/out of scope, required inputs/outputs, prohibitions, handoff
rules, evidence requirements, escalation triggers). `engineering-lead.md`
additionally carries an explicit `Agent(...)` delegation allowlist on its
`tools:` line, naming exactly the 12 subordinate roles above (never itself);
the three independent-review roles (`qa-engineer`, `security-reviewer`,
`failure-reviewer`) must hold no such grant and no `Edit` tool.

Be precise about what that last rule buys. Withholding `Agent(...)` is a real
technical control: it prevents a reviewer from sub-delegating the work it is
reviewing. Withholding `Edit` is **not** a technical control over file
modification — those roles still hold `Write` and `Bash`, and each of those
is a superset of `Edit` (`Write` overwrites a file wholesale; `Bash` can
`tee`, `sed -i`, or redirect into any path), and the `PreToolUse` guard does
not inspect `Write`/`Edit` at all. A reviewer that ignores its own role
prompt can edit the implementation it is reviewing and the validator will
still pass. The `Edit` rule is a clarity/intent signal; the enforcement is
the role prompt plus a human reading the diff.

Run the validator (standard-library only, resolves the repository relative
to its own location, exits nonzero on any failure):

```bash
python3 .claude/agents/tests/validate_agents.py
```

The validator asserts that **all 13 required role files actually exist** —
deleting one now fails loudly instead of quietly passing with a smaller set
— and it prints each "OK" line only when the assertion behind it actually
ran.
