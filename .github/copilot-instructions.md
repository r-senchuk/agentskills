# Skill and agent authoring

This personal library keeps canonical skills in `.agents/skills/<name>/SKILL.md` and canonical agent briefings in `.github/agents/<name>.agent.md`. Codex is the primary client; OpenCode and Cursor are secondary clients. Follow the portable Agent Skills format and use client-specific metadata only when it is needed.

## Skill files

Every `SKILL.md` starts with YAML frontmatter containing `name` and `description`. The `name` is a safe kebab-case identifier matching the containing folder. The description says what the skill does and when it applies, and includes a clear negative boundary when useful. Use valid YAML; quote values containing YAML syntax.

Write the body around the task's actual workflow. There is no universal parser-mandated set of body headings. The library's default convention is five sections, in this order:

1. `## When To Use` — use cases and a `Do NOT use for` boundary
2. `## Inputs To Collect First` — numbered list of context to gather
3. `## Procedure` — actionable steps, commonly `### Step N — Title`
4. `## Completion Checks` — verifiable `- [ ]` checks
5. `## References` — relative links to supporting material

Treat this as a useful default, not a reason to remove a well-structured, domain-appropriate heading. A `standard` skill may use any clear body organization. Keep core instructions in the skill and supporting detail in relative references. See [the package template](../templates/skill-package/SKILL.md.template) and [authoring guide](../docs/authoring.md).

Optional frontmatter fields can vary by client. Avoid contradictory invocation settings. Do not claim behavioral effectiveness from a structural check.

## Agent briefings

Canonical agent briefings live in `.github/agents/`. Keep role boundaries, routing, workflow, constraints, and output expectations explicit. Use the smallest practical tool set and make skill dependencies clear. Related skills are not automatically required dependencies. Generated client artifacts are maintained by the library CLI; do not edit generated files directly.

## Check and maintain

Run `python3 scripts/skill_library.py check` for local validation and `python3 scripts/skill_library.py doctor` for repository and discovery diagnostics. Diagnostics distinguish standard conformance from style preferences. See [maintenance](../docs/maintenance.md) and [verification](../docs/verification.md) for the full workflow. Do not rely on old inline `grep` snippets as parsers for YAML frontmatter or Markdown structure.

## Upstream contribution

Before submitting a skill, review the current upstream contribution guide and validation requirements. The upstream target branch was verified as `main` on 2026-10-27; verify it again at submission time. Do not report local structural checks as successful domain or client behavior verification.
