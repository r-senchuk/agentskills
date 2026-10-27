# Contributing

Keep changes focused on canonical library content and its catalog. Before editing, inspect repository status and preserve unrelated work. Update canonical sources, not generated client artifacts. Run the local CLI check and unit suite described in [verification](verification.md); report their actual scope and any dependency or environment limitations.

## Prepare an upstream skill

When a skill is ready for [github/awesome-copilot](https://github.com/github/awesome-copilot):

1. Recheck the current [contribution guide](https://github.com/github/awesome-copilot/blob/main/CONTRIBUTING.md), target branch, and package validation commands in the upstream repository.
2. Copy the selected canonical skill folder from `.agents/skills/<name>/` into the upstream repository's `skills/` directory. Include all files it needs to run as a self-contained package; preserve required relative references, assets, and scripts.
3. Review dependencies and client-specific fields. Record provenance for external requirements and distinguish the portable skill content from client extensions.
4. Run the upstream repository's skill validation command against that package.
5. Include `🤖🤖🤖` in the pull request title when the submission is made by an AI agent.
6. Keep claims about client behavior bounded to the client and revision actually reviewed.

The upstream target branch was verified as `main` on 2026-10-27. Treat that as a dated observation; verify it again when preparing a contribution. Do not use the historical `staged` branch instruction.
