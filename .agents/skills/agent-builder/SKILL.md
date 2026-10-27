---
name: agent-builder
description: "Use when creating a new .agent.md file or improving an existing agent: define scope and persona, identify and create required skills, select minimal tools, write constraints and workflow. Use for: agent creation, agent design, custom agent, subagent, agent.md, tool restrictions, persona, handoffs, agent improvement. Do NOT use for coding tasks, debugging, or feature implementation — those belong to the default agent."
argument-hint: "Agent name, purpose, tool preferences, and known skills to assign."
user-invocable: false
---

# Agent Builder

## When To Use

- **Create**: Designing a new `.agent.md` for a specialized workflow, subagent role, or tool-restricted persona.
- **Improve**: Auditing an existing agent for vague description, Swiss-army tool list, missing constraints, or weak persona.
- **Orchestration design**: Planning a multi-agent system where one agent delegates to others.

Do NOT use for general coding tasks. Use when the output is an `.agent.md` file.

## Inputs To Collect First

1. **Agent name** (kebab-case, maps to `<name>.agent.md`)
2. **Purpose** — one sentence: what job does this agent do that the default agent cannot?
3. **Invocability** — user-facing picker agent or behind-the-scenes subagent (`user-invocable: true/false`)?
4. **Tool requirements** — what operations must it perform? (`read`, `edit`, `execute`, `web`, `search`, `agent`)
5. **Skills to assign** — which `SKILL.md` skills does this agent rely on?
6. **Location** — canonical repository agent briefings live in `.github/agents/`.

## Procedure

### Step 1 — Define Agent Scope

Answer these before writing anything:
- **Single role**: What is the ONE thing this agent is best at?
- **Exclusions**: What should it never do? (prevents scope creep)
- **Delegation**: Which tasks should it hand off to subagents or invoke via skills?
- **Output**: What exactly does it return to the caller?

If the scope is unclear, narrow it — broad agents underperform specialists.

### Step 2 — Identify Required Skills

List the skills this agent needs. For each skill:
1. Check the canonical inventory: `python3 scripts/skill_library.py list`
2. If missing, create it first using the `skill-builder` skill before proceeding
3. Document the trigger condition that tells the agent when to load each skill. Keep related-but-not-required skills as optional companions.

**Dependency rule**: Never write the `.agent.md` until all required skills exist and are validated.

### Step 3 — Select Tools (Minimal Set)

Use only the tools the agent's role requires. Each extra tool broadens the attack surface and dilutes focus:

| Tool alias | Include when | Exclude when |
|---|---|---|
| `read` | Agent reads files from the workspace | Agent output is text-only with no file access |
| `edit` | Agent writes or modifies files | Agent is read-only (research, reporting) |
| `search` | Agent must locate code or config in the workspace | Agent works only with known, hardcoded paths |
| `execute` | Agent runs shell validation, tests, or build commands | Agent is pure authoring — no terminal needed |
| `web` | Agent fetches external docs or searches the web | Agent works exclusively within the local workspace |
| `agent` | Agent delegates tasks to specialised subagents | Agent is a leaf node that never delegates |
| `todo` | Agent manages multi-step work items explicitly | Agent workflow is simple and fully sequential |

**Red flag**: If your list includes `execute`, `web`, AND `agent` simultaneously, ask whether the agent is doing too much — split it.

Common minimal sets:
- **Read-only research**: `[read, search, web]`
- **File authoring**: `[read, edit, search]`
- **Full orchestration**: `[read, edit, search, execute, web, agent]` — only valid for top-level orchestrators

### Step 4 — Write `.agent.md`

Place at: `.github/agents/<name>.agent.md`

Required frontmatter:
```yaml
---
name: "Agent Display Name"
description: "Use when..."    # Keyword-rich; critical for subagent discovery
tools: [read, edit, search]   # Minimal set from Step 3
user-invocable: false         # false for subagents, true for picker agents
---
```

Recommended body structure:
1. **Identity statement** — "You are a specialist at X. Your job is to Y."
2. **Skill Routing** (if multiple skills) — table mapping task type → skill file path to read
3. **Core Workflow** — numbered steps for how the agent operates
4. **Constraints** — explicit DO NOT rules
5. **Output Format** — exactly what the agent returns

Load `./references/agent-structure.md` for the full annotated template with tool aliases, invocation control, and anti-patterns.

After writing `.github/agents/<name>.agent.md`, validate it and explicitly regenerate selected client artifacts:

```bash
python3 scripts/skill_library.py check
python3 scripts/skill_library.py generate --client cursor
```

### Step 5 — Validate

```bash
python3 scripts/skill_library.py check
```

### Step 6 — Review Client Artifacts

Generate only the client artifacts you intend to use. A check reports missing or stale artifacts without writing; installation is a separate selected operation documented in `docs/client-support.md`.

```bash
python3 scripts/skill_library.py generate --client codex --check
python3 scripts/skill_library.py generate --client cursor --check
```

### Step 7 — Troubleshoot Common Issues

**Agent skill not loading — "failed to load" error**
- Check that the `.agent.md` filename exactly matches the `name:` field in frontmatter (kebab-case, no extension).
- Ensure `---` delimiters are present at lines 1 and N, with no leading spaces.

**Agent triggers for unrelated queries**
- Tighten the `description` field. Add an explicit `Do NOT use for:` clause with specific exclusions.
- Check that `user-invocable: false` is set for subagents not meant to be directly invoked.

**Agent ignores skill routing instructions**
- The skill referenced in the routing table must be discoverable from the selected client's skill root; inspect with the repository CLI.
- Use the exact skill name as it appears in the skill's `name:` frontmatter field.

**Agent runs sub-agent but never returns a result**
- Sub-agent handoff requires the parent agent to await and surface results. Add an explicit step: "Return the sub-agent output to the user."

**Tool calls blocked**
- The tool is not in the agent's `tools:` list. Add it. Prefer the minimal set — only add what the agent actively uses.

## Completion Checks

- [ ] Agent name is kebab-case and matches the filename (without `.agent.md`)
- [ ] `description` contains ≥3 trigger keywords for subagent discovery
- [ ] `tools` list is minimal — no tools included "just in case"
- [ ] `user-invocable` is set explicitly
- [ ] All referenced skills exist in `.agents/skills/`
- [ ] Selected client artifacts are current (`python3 scripts/skill_library.py generate --client <client> --check`)
- [ ] Body has: identity statement, constraints (DO NOT rules), output format
- [ ] Identity statement names a specific, bounded role (not "helpful assistant", "assistant", or "agent")
- [ ] At least one adjacent task is explicitly excluded in the Constraints section (scope boundary is documented)

## References

- [Agent Structure Template](./references/agent-structure.md)
