---
name: skill-builder
description: "Use when creating a new SKILL.md from scratch, auditing an existing skill for gaps or stale content, or refactoring a skill to meet quality standards. Covers web and GitHub research, structure, frontmatter validation, and completion checks. Use when user asks to 'create new skill', 'audit existing skill', 'refactor skill structure', or 'improve skill quality'. Do not use for coding tasks, application debugging, or feature implementation."
argument-hint: "Skill name or domain, goal (create|audit|refactor), and any constraints or quality bar."
user-invocable: false
license: MIT
compatibility: "Works with any text editor, requires web access for research and YAML validation tools."
metadata:
  author: "Roman Senchuk"
  version: "1.2.0"
  last-updated: "2026-04-08"
---

# Skill Builder

## When To Use

- **Create**: Building a new `SKILL.md` for a domain or workflow not covered by existing skills.
- **Audit**: Reviewing an existing skill — checking for missing sections, weak triggers, stale API references, or incomplete procedures.
- **Refactor**: Restructuring a skill that works but violates quality standards (vague description, monolithic body, name/folder mismatch, broken references).

Do NOT use for general coding tasks. Use when the output is a `SKILL.md` file.

## Inputs To Collect First

1. **Skill name** (kebab-case, 1–64 chars, matches folder name exactly)
2. **Goal**: `create`, `audit`, or `refactor`
3. **Domain summary**: One sentence describing what the skill enables agents to do
4. **Quality bar**: Target repo (this repo vs. awesome-copilot upstream) — upstream requires evidence of a real gap and current validation

## Procedure

### Step 1 — Inventory Existing Skills

Before creating or refactoring, inspect the canonical inventory to avoid duplication:

```bash
python3 scripts/skill_library.py list
```

For each existing skill relevant to the domain, read its `SKILL.md`:

```bash
cat .agents/skills/<related-skill>/SKILL.md
```

Identify: gaps the new skill fills, overlap to avoid, related skills to link.

### Step 2 — Research Domain

Use the `web` tool to gather domain knowledge:
- Best practices and common patterns
- Anti-patterns and failure modes
- Authoritative references (official docs, RFCs, widely-used guides)

Then search GitHub for comparable skills using these strategies:
1. Code search: `filename:SKILL.md <domain-keyword>` across GitHub
2. Repo search: `"agent skill" <domain-keyword> copilot`
3. Browse [awesome-copilot.github.com/skills](https://awesome-copilot.github.com/skills) for overlap

Read top 2–3 results for structure and content patterns. Record:
- **What to include**: practices with evidence of real uplift
- **What NOT to include**: rules the model handles well by default, vague generic advice
- **References to cite**: official docs, authoritative guides

Load `./references/research-queries.md` for GitHub query templates.

### Step 3 — Design Structure

Organize the body around the task. The default convention is this section order:
1. When To Use
2. Inputs To Collect First
3. Procedure (numbered steps, each with its own `### Step N` subsection)
4. Completion Checks
5. References

This is a recommended default, not a universal fixed-heading parser contract. A `standard` skill may use another clear structure. Split references when that improves selective loading; there is no arbitrary line-count cutoff.

Load `./references/skill-structure.md` for the canonical frontmatter schema and body template.

### Step 4 — Write or Update SKILL.md

**Creating new:**
1. Create folder: `.agents/skills/<skill-name>/`
2. Write `SKILL.md` with valid frontmatter and a clear, task-appropriate body organization
3. Create reference files under `./references/` if needed

**Auditing existing:**
1. Read the current `SKILL.md` fully
2. Check against `./references/quality-checklist.md` and the current Agent Skills specification
3. Write a gap report using this format:

| # | Check | Finding | Fix Required |
|---|---|---|---|
| G1 | <check name> | <what failed> | <concrete change> |

4. Apply all fixes directly to the file — do not leave gaps unresolved

**Refactoring existing:**
1. Apply all gap-report fixes
2. Preserve all content that passes the checklist — do not delete working sections
3. Update references if files were added or renamed
4. Re-run the repository check and review diagnostics after edits

### Step 5 — Validate

Run the repository's local structural and catalog checks:

```bash
python3 scripts/skill_library.py check
```

### Step 6 — Troubleshoot Common Issues

**Skill fails to load — "missing or malformed YAML frontmatter"**
- Open the file and verify `---` appears on lines 1 and N with no leading spaces or BOM characters.
- Do not remove a clear, task-appropriate heading solely because it differs from the default convention. The library reports heading style separately from actual parse or structure errors.
- Run `python3 -c "import yaml; yaml.safe_load(open('SKILL.md').read().split('---')[1])"` to surface YAML parse errors.

**Skill never auto-triggers**
- The `description` field is too generic. Add domain-specific nouns and the exact phrase pattern users say.
- Review the description against the intended user requests and boundaries; client-specific behavior requires a client-level check.

**Skill triggers for unrelated queries (overtriggering)**
- Add or strengthen the "Do NOT use for" clause in both `description` and `## When To Use`.
- Make the trigger more specific — replace broad verbs ("help", "build") with domain-specific ones.

**`./references/<file>` not found**
- The reference file doesn't exist or is misnamed. Create it or fix the path.
- Paths are relative to the `SKILL.md` file, not the repo root.

**The local check reports a malformed YAML frontmatter block**
- Correct the YAML syntax and rerun `python3 scripts/skill_library.py check`.

## Completion Checks

- [ ] Folder name exactly matches `name:` frontmatter field
- [ ] `name` is valid Agent Skills syntax and matches the folder
- [ ] `description` is non-empty, ≤ 1024 chars, and states what the skill does and when to use it
- [ ] `description` includes a negative boundary when it helps prevent overlap
- [ ] Any `argument-hint` lists concrete inputs
- [ ] The body uses a clear organization suited to the procedure; the five-section convention is followed where it fits
- [ ] The trigger and boundary are clear in the description and body where useful
- [ ] Procedure steps are actionable and consistently organized
- [ ] All `./references/<file>` paths resolve to real files
- [ ] No hardcoded personal paths, API keys, or user-specific values
- [ ] Skills that duplicate existing model defaults have been removed or strengthened with specific workflow
- [ ] Invocation fields are intentional; background skills are not disabled by setting both controls
- [ ] Relevant failure handling or limitations are documented when the procedure needs them

## References

- [Skill Structure Template](./references/skill-structure.md)
- [Quality Checklist](./references/quality-checklist.md)
- [Research Query Playbook](./references/research-queries.md)
