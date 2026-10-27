# Repository guidance

This repository is a personal library of agent skills and briefings. Codex is the primary client; OpenCode and Cursor are secondary. Read [maintenance](docs/maintenance.md), [authoring](docs/authoring.md), and [client support](docs/client-support.md) for the relevant workflow.

## Canonical sources

- Skills: `.agents/skills/<name>/SKILL.md`
- Agent briefings: `.github/agents/<name>.agent.md`
- OpenCode adapters: `.opencode/`
- Compatibility aliases: `.github/skills -> ../.agents/skills`, `skills -> .agents/skills`, `agents -> .github/agents`

Edit canonical sources. `.cursor/` agent artifacts and the Codex Nexter artifact are generated; the established `.codex/agents/edd_verifier.toml` is a retained hand-authored adapter. Do not edit generated files directly. After changing a canonical agent briefing, regenerate its applicable client artifacts using the documented CLI.

## Local workflow

Use the single repository CLI, `python3 scripts/skill_library.py`, for inventory, checks, diagnostics, installation previews, and explicit client artifact generation. Read [client support](docs/client-support.md) before installing. Previews do not write; installation does not replace conflicts. No CI or remote checks are part of this repository's local workflow.

## Scope and preservation

Keep project-bound skills labeled as such in `catalog.json`. Do not invent domain verification: unknown evidence remains `null`. Keep private run records outside the repository. Preserve compatibility aliases and frozen legacy files unless an explicit change authorizes otherwise. Do not make real home-directory changes as part of routine repository work.
