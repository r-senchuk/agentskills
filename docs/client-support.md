# Client support

Codex is the primary client for this personal library. OpenCode and Cursor are supported secondary clients. The canonical skill root is shared at `~/.agents/skills`; agent artifacts use the selected client's own root. Copilot compatibility follows the portable Agent Skills format where supported. Client-specific metadata and agent formats are extensions; consult the selected client's current documentation before relying on them. Claude Code and Mistral Vibe remain retired installation targets. Antigravity supports native workspace discovery. Its legacy library plugin remains retired, and supervised `agy` is a separately qualified experimental worker.

## Discovery roots

The default shared skills directory is `~/.agents/skills`. When resolving skills from an installed library, search roots in this order: paths in `AGENT_SKILL_ROOTS` (split using the platform path separator), then `~/.agents/skills`. Do not resolve required peer skills from the current working directory. Use the repository CLI's `--repo` option to inspect another source checkout.

## Agent artifacts

Select clients explicitly when generating or installing artifacts:

- Codex agents: `~/.codex/agents/*.toml`
- Cursor agents: `~/.cursor/agents/*.md`
- OpenCode agents: `~/.config/opencode/agents/*.md`

Use `python3 scripts/skill_library.py generate --client codex|cursor|opencode` to generate a selected client artifact. Add `--check` to report missing or stale outputs without writing. There is no implicit OpenCode-to-Cursor dependency. OpenCode's skill discovery remains configured independently.

Check client-specific format and behavior in the current [Codex skills documentation](https://developers.openai.com/codex/skills/), [Cursor skills documentation](https://cursor.com/docs/skills), [Cursor subagents documentation](https://cursor.com/docs/subagents), and [OpenCode skills documentation](https://docs.opencode.ai/docs/skills/) / [OpenCode agents documentation](https://docs.opencode.ai/docs/agents/). These extensions evolve independently of the portable [Agent Skills specification](https://agentskills.io/specification).

## Preview-first installation

The CLI plans only named skills and their required peers. Optional companions are never installed automatically. Inspect conflicts before applying a plan; conflicts are preserved and cause application to stop without partial writes. The preview performs no filesystem writes. Do not run old broad installers or force-replacement options.

Migration inspection is read-only. It may report live or dangling symlinks, duplicates, and legacy paths with proposed actions, but does not unlink or modify them. See [maintenance](maintenance.md) for the local workflow.

The generated OpenCode Nexter adapter is `.opencode/agents/nexter.md`; regenerate it from the canonical briefing rather than editing it. The EDD worker/verifier and command adapters remain hand-authored projections of the canonical EDD contract; their permissions remain enforced and their explicit model bindings follow the EDD model reference. The packaged OpenCode implementation adapter supports Luna only; other selected models require a matching installed adapter or a verified supported override, otherwise dispatch is blocked. Skill-source changes do not install adapters or prove that an existing session reloads them.

## Codex independent verification

The EDD role inherits the parent sandbox and approvals. A writable parent needs a separate verifier session whose read-only policy and tools are checked. Use the [Codex verification route and local probe](../.agents/skills/edd-loop/references/codex-verification.md). Normal project sessions keep their own configuration. Access to external MCP tools belongs in the calling workflow; the separate verifier starts without the personal MCP configuration.

## Antigravity workspace use

Open the repository root in `agy` to use the portable `.agents/skills` packages through native discovery. No installation or legacy plugin activation is required. Check discovery in a fresh CLI session and test both explicit EDD invocation and a nearby task that should leave EDD inactive. See [Antigravity skill discovery](https://antigravity.google/docs/skills#cli-skill-locations) and the [supervised-worker qualification procedure](../.agents/skills/edd-loop/references/antigravity-qualification.md). A local CLI or plugin listing is distinct from a hosted worker acceptance check.
