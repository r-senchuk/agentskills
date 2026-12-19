# agentskills

A personal library for agent skills and specialist briefings. Canonical skills live in `.agents/skills/<name>/SKILL.md`; `.github/skills` and `skills` remain compatibility aliases. Canonical agent briefings live in `.github/agents/`.

Codex is the primary client for this personal library. OpenCode and Cursor are supported secondary clients. Antigravity can discover the portable workspace skills directly. See [client support](docs/client-support.md) for the read-only Codex verifier and the separate supervised `agy` qualification path.

For a fresh checkout, create a virtual environment and install the pinned local maintenance dependency as described in [maintenance](docs/maintenance.md) before using the CLI.

## Start here

```bash
python3 scripts/skill_library.py list
python3 scripts/skill_library.py check
python3 scripts/skill_library.py doctor
```

Use `check` for repository structure and authoring diagnostics. Use `doctor` to inspect local skill discovery and links. Installation is explicit and preview-first; see [client support](docs/client-support.md) and [maintenance](docs/maintenance.md).

## Guides

- [Authoring skills and agents](docs/authoring.md)
- [Verification and evidence](docs/verification.md)
- [Client support and installation](docs/client-support.md)
- [Maintenance](docs/maintenance.md)
- [Contributing and upstream submission](docs/contributing.md)

The inventory and applicability notes are in [`catalog.json`](catalog.json). See [the Agent Skills specification](https://agentskills.io/specification) and [awesome-copilot contribution guidance](https://github.com/github/awesome-copilot/blob/main/CONTRIBUTING.md) when preparing upstream contributions. The upstream target branch was verified as `main` on 2026-10-27; check current upstream guidance before submitting.
