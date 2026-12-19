# Codex verification

Codex subagents inherit the active session’s sandbox and approvals. The installed EDD role reduces selected tool capabilities and supplies verifier instructions. Establish the permission boundary at the session level.

## Route selection

- Use `edd_verifier` in an already read-only parent session only when the effective tool surface is appropriate. Shell, external write tools and delegation must be excluded or demonstrably unavailable if required by the EDD. Provide a fresh handoff without implementation conclusions.
- From a writable parent, use a separate verifier session in the built-in `:read-only` profile, with escalation disabled. The bundled launcher uses fresh temporary working state, skips personal config, disables shell, apps, plugins, hooks, web search, memory, permission requests and multi-agent tools, and receives only an inline evidence packet. Ignoring personal config keeps its MCP definitions out of this run. Check whether managed settings add capabilities or override the requested profile before any acceptance run. If policy or tool exposure cannot be established, report `BLOCKED`.
- For paths or artifacts the verifier cannot directly read, have the coordinator include immutable excerpts and relevant raw check outputs in the packet. Include candidate identity, phase, criteria, evidence provenance, coverage limits and original failures. Missing evidence stays missing; the verifier may request clarification.

## Local sandbox check

From the checkout run:

```bash
python3 .agents/skills/edd-loop/scripts/codex_verify.py --probe
```

The check uses installed Codex and Python to read a disposable file and require an independent write attempt to be denied. It applies the built-in profile with managed requirements included. It makes no model call. A host that refuses nested sandbox initialization has not passed the check; run from an environment where native sandboxing is available or report the blocker.

## Separate verifier run

When a model run is in scope, use the exact model and effort recorded in the EDD:

```bash
python3 .agents/skills/edd-loop/scripts/codex_verify.py \
  --packet "$edd_evidence_packet" --model "$edd_model" --effort "$edd_effort"
```

Use a private file containing only the evidence needed for the named acceptance criteria. The launcher checks the sandbox before submission. It reports `VERIFIED`, `INCOMPLETE` or `BLOCKED` with exit statuses 0, 1 or 2. Treat startup failures, missing verdicts and unavailable model access as blocked. Review the actual criterion findings and candidate identity before accepting or promoting work. The probe demonstrates the local filesystem boundary; confirmation of effective session configuration and observed verdict behavior remains separate.

See [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents#approvals-and-sandbox-controls), [permission profiles](https://learn.chatgpt.com/docs/permissions), and [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).
