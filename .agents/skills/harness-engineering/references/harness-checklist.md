# Harness deployment checklist

Before reviewing, state the runtime, phase, workflow and risk class. For each applicable item, record the check and result as pass, fail or unknown. Explain why an item is outside the reviewed design when its absence could surprise a reader.

| Apply when | Check | Example evidence |
| --- | --- | --- |
| Any tool use | Validated arguments and permissions at the actual adapter boundary | A request for an unauthorized resource is denied before adapter execution |
| Any production run | Bounded calls and classified failures; private inputs stay out of default telemetry | Forced tool error yields typed status, correlated trace and no sensitive payload |
| External writes | Verified operation identity, deduplication or explicit unknown-outcome handling | Simulated timeout after commit results in one effect and accurate final state |
| Persistent workflow | Versioned checkpoint, restart path, attempt and budget continuity | Restart from an interrupted run and observe no duplicate confirmed step |
| Concurrent dispatch | Enforced ownership, shared budget and race-safe state transitions | Two contenders for one step lead to one committed operation |
| Paid model or tool use | Enforcement before dispatch, measured cost and evaluated fallbacks when configured | Exhausted remaining budget prevents starting the next effectful step |
| High-consequence result | Required deterministic checks and appropriate independent review | Deliberately bad artifact fails and good artifact passes on equivalent input |
| Production rollout | Observable success and error measures, actionable alerts and a recovery owner | Bounded trial separates tool errors, partial execution and verified outcome |

A single read-only loop may need only a few rows. A resumed or write-capable workflow should include the corresponding failure injection. Test the production-shaped entry point with disposable state.
