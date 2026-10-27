# Authoring skills and agents

## Canonical files

Create skills under `.agents/skills/<name>/`. Each folder intended as a skill contains one `SKILL.md`; do not add an empty placeholder skill to represent a future idea. Skill names and descriptions come from each file's YAML frontmatter. Keep `.github/skills` and `skills` aliases intact.

Create canonical agent briefings under `.github/agents/<name>.agent.md`. OpenCode adapters live in `.opencode/`; generated Cursor and Codex artifacts are outputs and should not be edited directly. After a briefing change, regenerate the corresponding artifact using the CLI documented in [client support](client-support.md).

## Skill structure

Frontmatter requires `name` and `description`; use valid YAML and a directory-matching, safe kebab-case name. Keep the description specific enough to select the skill for the intended work and to avoid unrelated activation. Optional fields are client-specific extensions; use them only when the target client defines the field and the skill needs that behavior. Do not assume a field is portable merely because one client accepts it. Avoid contradictory invocation settings.

Organize the body for the task. The portable Agent Skills specification defines the `SKILL.md` format and required metadata but does not require this repository's five body headings. The library's recommended default is `When To Use`, `Inputs To Collect First`, `Procedure`, `Completion Checks`, and `References`, in that order. `standard` skills may use other clear structures. Style diagnostics are advisory and should not be treated as parser failures. See the [Agent Skills specification](https://agentskills.io/specification).

Use relative Markdown links for local references. Keep the primary procedure self-contained enough to use without reading every reference. Avoid arbitrary line-count limits; split content when doing so improves navigation and selective loading.

## Agent structure

An agent briefing should state its role, triggers and boundaries, relevant skill routing, operating steps, constraints, and expected output. Name actual functional prerequisites in the catalog as required peers. Use optional companions for adjacent workflows that may help but are not necessary. Avoid dependency cycles.

## Workflow

1. Inspect current skills and agent briefings with `python3 scripts/skill_library.py list`.
2. Read the relevant domain procedures and identify whether the work is general or project-bound.
3. Draft or edit canonical files and keep project-specific scope explicit.
4. Update `catalog.json` if the inventory or applicability changes. Leave verification evidence `null` until a specific evidence item has been reviewed and recorded.
5. Run `python3 scripts/skill_library.py check` and address actual errors. Review style warnings in context.
6. Run `python3 scripts/skill_library.py doctor` when checking local discovery or links.
7. Regenerate explicitly selected client artifacts when canonical agent briefings change; inspect generated diffs.

Use [the skill package template](../templates/skill-package/SKILL.md.template) as a starting point. See [verification](verification.md) for what checks can and cannot establish.
