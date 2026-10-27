# Skill Quality Checklist

Use this checklist for judgment-based review after running the repository CLI. The CLI separates errors that violate structural rules from advisory style diagnostics; review warnings in context.

## Structural review

From the repository root, run:

```bash
python3 scripts/skill_library.py check
```

Review any diagnostics for frontmatter parsing and types, the skill name and directory, local Markdown references, catalog membership, and declared peer relationships. Use `python3 scripts/skill_library.py list` to confirm the discovered inventory. Do not parse YAML with `grep` or use shell text matching as a substitute for the CLI.

## Content review

### Description and applicability

- [ ] Says what the skill does and when it applies
- [ ] Identifies an important boundary when that prevents likely overlap
- [ ] Uses domain-specific terms rather than vague claims
- [ ] Catalog applicability distinguishes general use from project-bound use

### Procedure

- [ ] The workflow is actionable and complete for its stated scope
- [ ] Each input or prerequisite is collected before it is needed
- [ ] Commands and code examples are clear and tagged with their language
- [ ] Failure handling and limitations are included where relevant
- [ ] Local references are relative, resolve, and add useful detail
- [ ] The organization supports selective reading without unnecessary duplication

### Completion and evidence

- [ ] Completion checks, if used, are observable and verifiable
- [ ] Claims are bounded to the evidence actually collected
- [ ] Unknown evidence remains unknown; no behavioral success is inferred from structural validation
- [ ] Private prompts, transcripts, and analytics are not placed in public skill files or catalog records

## Recommended body convention

The repository's recommended default headings, in order, are `When To Use`, `Inputs To Collect First`, `Procedure`, `Completion Checks`, and `References`. They are a convention rather than a universal parser requirement. A `standard` skill may use another clear organization that fits its task.

## Upstream contribution review

Before submitting to [github/awesome-copilot](https://github.com/github/awesome-copilot), use its current contribution guide and validation instructions. Check for a concrete gap and meaningful uplift, review overlap, and record actual client behavior evidence when available. Upstream validation is separate from this repository's local checks.
