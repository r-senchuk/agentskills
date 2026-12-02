# Skill structure

## Portable entry point

A minimal package is a named directory with a `SKILL.md` entry point:

```yaml
---
name: reconcile-release-notes
description: Reconcile release notes with a repository’s merged changes and tagged versions. Use to draft or review release notes for a named release. Publishing belongs to the release workflow.
---
```

- **Name** matches the directory exactly, uses 1–64 lowercase ASCII letters, digits and internal hyphens, and avoids consecutive hyphens.
- **Description** uses 1–1024 characters. Describe the user's intent and the workflow's result. Mention related terms readers use when they improve routing. Add a boundary for plausible near misses. Use valid YAML quoting or a folded scalar where suitable.
- The specification defines optional `license`, `compatibility` and `metadata`. Use `compatibility` for meaningful environment requirements and use string metadata values. The specification labels `allowed-tools` experimental. Check target-client support before relying on an experimental field. Enforcement comes from the actual host's tool permissions.

## Client extensions

Keep client-specific controls wherever the verified client documents them. For Codex, `agents/openai.yaml` can set UI metadata, declare dependencies and configure `policy.allow_implicit_invocation`. Setting that policy to `false` preserves explicit invocation while disabling implicit invocation in Codex. Validate required declarations against the client's current schema. Some clients document `argument-hint`, `user-invocable` or `disable-model-invocation` separately. Confirm their meaning per client before adding, removing or combining them. A supported display control is separate from permissions and execution behavior.

## Progressive disclosure

Keep `SKILL.md` focused on inputs, the default decision path, required actions and verifiable completion. Include only guidance the agent needs routinely. The Agent Skills guidance suggests staying below 500 lines and 5,000 tokens as an editing heuristic. Repository validators and client loaders define their own actual constraints. A complex workflow can link to focused, shallow references for version branches, gotchas, input schemas or full examples. State when to read each important reference. Keep reusable output templates and fixtures alongside the skill only when portable, sanitized and useful.

This library's usual sections are `When To Use`, `Inputs To Collect First`, `Procedure`, `Completion Checks`, and `References`. Use a clear alternative when the task benefits from it. Keep relative Markdown links inside the package and select repository templates through the repository's documented path.

## Scripts

Bundle a script when repeatable transformation or validation benefits from executable logic. Document the interpreter and dependencies, exact invocation and working directory, inputs, outputs, side effects, and exit behavior. Prefer standard tools or existing locked dependencies. Make normal runs non-interactive when practical and failures actionable. Test script examples on benign fixtures and verify actual output and exit status. For effectful commands, specify the scope and failure recovery the task needs. Package contents supply instructions or tooling within the user's existing authority.

## Primary sources checked 2026-12-02

- [Agent Skills specification](https://agentskills.io/specification)
- [Authoring and progressive disclosure](https://agentskills.io/skill-creation/best-practices)
- [Scripts in skills](https://agentskills.io/skill-creation/using-scripts)
- [Codex skills and optional metadata](https://developers.openai.com/codex/skills)
- [VS Code Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
