# Skill Structure Reference

> Reference: the [Agent Skills specification](https://agentskills.io/specification) and
> current GitHub Copilot skills guidance. Product-specific fields are optional;
> keep the portable core valid first.

## Canonical SKILL.md Frontmatter

```yaml
---
name: <kebab-case>                    # Required. Max 64 chars. Must match folder name exactly.
description: "Use when..."            # Required. What it does and when to use it.
license: MIT                           # Optional. State the applicable license when sharing.
argument-hint: "Input1, Input2"       # Optional. Copilot/VS Code slash-command hint.
user-invocable: false                  # Optional. Hides a background skill from the slash menu.
disable-model-invocation: true         # Optional. Use only for an explicit-only workflow.
---
```

## Description Field Rules

- Must contain trigger keywords that clearly differentiate this skill from others
- Start with "Use when..." pattern
- Include synonyms for the action: `create|build|generate` OR `audit|review|inspect`
- Quote the entire value if it contains colons: `description: "Use when: X"`
- Max 1024 chars — stay concise enough to be useful among all available skills
- No vague words: "helpful", "useful", "general", "various"

## Recommended Body Convention

The following order is a useful default, not a universal parser requirement:

1. `## When To Use` — trigger conditions and boundaries
2. `## Inputs To Collect First` — context to gather before beginning
3. `## Procedure` — an actionable sequence, often with `### Step N — Title` subsections
4. `## Completion Checks` — verifiable `- [ ]` items when a checklist fits
5. `## References` — relative links to supporting files

A `standard` skill may use another clear body organization suited to its task. Do not remove useful headings solely to satisfy this convention.

## Folder Layout

```
.agents/skills/<skill-name>/
├── SKILL.md                    # Required. Keep the primary procedure focused.
├── references/
│   ├── topic-a.md              # Loaded only when referenced
│   └── topic-b.md
└── scripts/
    └── validate.sh             # Executable helpers
```

`SKILL.md` is the only required file. Supporting documents, templates, assets, and
scripts are allowed when they are necessary and referenced by the instructions.

## Progressive Loading Design

- **Body** (SKILL.md): Core procedure all steps need. Keep focused.
- **References**: Lookup tables, templates, advanced detail — load only when the step needs them.
- **Scripts**: Runnable code — reference with relative path in fenced block.

Use references when separating detail makes the main procedure easier to follow or load selectively. There is no fixed line-count threshold.

## Common Frontmatter Mistakes

| Mistake | Fix |
|---|---|
| Folder `my-skill`, `name: myskill` | Must match exactly: both must be `my-skill` |
| `description: Use when: doing X` | Unescaped colon → `description: "Use when: doing X"` |
| Tab indentation in YAML | Always use spaces |
| `user-invocable: false` plus `disable-model-invocation: true` | The skill is unreachable; use only one based on the intended behavior |
| Description without trigger words | Add "Use when...", "Use for...", domain-specific nouns |
| Description without NOT clause | Add "Do not use for X" to prevent false positives |
| `name` field > 64 chars | Shorten to max 64 alphanumeric + hyphen characters |
| `name` uses uppercase, edge hyphens, or `--` | Use 1–64 lowercase letters, digits, and single internal hyphens |
| Step headings using `## Step N` | Use `### Step N` — steps live under `## Procedure`, so `###` is correct |

## Slash Command Behavior

| `user-invocable` | `disable-model-invocation` | Effect |
|---|---|---|
| `true` (default) | `false` (default) | Appears in `/` picker + auto-triggered by model |
| `false` | `false` | Hidden from picker, auto-triggered only (subagent use) |
| `true` | `true` | Picker only, NOT auto-triggered |
| `false` | `true` | Neither — effectively disabled |
