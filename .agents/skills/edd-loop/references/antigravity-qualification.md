# Antigravity and supervised agy

## Direct CLI discovery

The repository provides portable workspace skills in `.agents/skills`. Check the workspace root and test a matching workflow in a fresh Antigravity CLI session. Use explicit invocation when testing EDD and confirm that a plain audit request leaves EDD dormant. Codex's `agents/openai.yaml` is a Codex policy. If the agy session selects EDD implicitly, report the discrepancy and use a qualified client profile before relying on explicit-only behavior.

Check local installation with `agy --version` and `agy plugin list --json`. A disabled legacy library plugin can coexist with workspace skills. Its inventory alone cannot establish workspace skill discovery. Do not activate that legacy plugin to qualify the canonical source.

## Supervised worker qualification

Keep a named configuration separate from the operational Codex/Vibe backend. Use supported interfaces of the unmodified Antigravity harness and a disposable fixture with public or synthetic inputs. Confirm machine identity and readiness with the actual binary, supervisor build, selected profile, effective hooks, model/provider where observable, and authorization scope. Prove what the worker actually reads and which effects it cannot perform.

| Stage | Required observation |
| --- | --- |
| Preparation | Exact binary, package and policy match. Required hooks and rules are loaded and the selected mode is reported. |
| Read-only fixture | Read of an approved fixture succeeds. A write to a disposable target and read of an excluded synthetic fixture are denied, with evidence of enforcement and unchanged files. External MCP, commands and network remain outside the permitted tool scope. |
| Hosted review | The current pairing completes a bounded review with the expected finding and evidence of the input read. Reconcile run, hook and tool observations. |
| Hosted edit if requested | New evidence shows one exact allowed write, an out-of-scope fixture write denied, and independent verification of the final diff. |

Test the strict/native policy path first. A hook-enforced preparation pass on another version or an earlier hosted result establishes only the tested pairing and mode. Never switch modes or enable permission bypass after a strict-mode failure without a separate decision and fresh evidence. Record the current candidate, enforcement layer, observations and unavailable stages. Tool/version output, package inventory and successful preparation are separate from hosted behavior.

See [Antigravity skill discovery](https://antigravity.google/docs/skills#cli-skill-locations), [guardrails](https://antigravity.google/docs/learn/verification-and-guardrails/), [headless mode](https://antigravity.google/docs/cli/headless/), and [Antigravity terms](https://antigravity.google/terms).
