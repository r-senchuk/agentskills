# Runtime patterns

## Tool execution and approval

Decide on verified identity, effective permissions, normalized arguments and resource identity before calling the external adapter. Recheck approval or policy bindings after a pause and before execution. Use typed decisions for denied, awaiting approval, invalid, allowed and unknown outcomes. Log references and status without logging credentials or unrelated inputs.

## Durable progress and resume

Use the existing durable store, with a run record, bounded step attempts and immutable outcome references. A step typically moves through `pending`, `running`, and `confirmed`, with explicit `failed` and `outcome_unknown` paths. Record a stable operation ID before effectful dispatch. Use a state version, conditional update, lease or transactional mechanism where multiple workers can pick up a step. An expired lease alone cannot prove a prior worker applied no effect. Keep the durable state authoritative when a context window is compacted or reset.

| Failure | Recovery |
| --- | --- |
| Transient read or service overload | Retry only with bounded attempts, jitter, deadline and provider guidance. Avoid nested uncoordinated retry loops. |
| Write timed out or worker crashed after dispatch | Look up by transaction ID or stable operation key and reconcile. Reuse an idempotency key with the same operation semantics if supported. Without a reliable lookup or deduplication contract, expose the ambiguity and use an authorized recovery path. |
| Deterministic validation or policy failure | Fix the cause or return a typed failure. Repeating the same request cannot turn it into valid authority or input. |
| Candidate result rejected | Preserve the outcome and raw verification details. Retry only when a specific change or new evidence can address the failure. |
| Budget exhausted or user cancels | Stop issuing new work, attempt supported cancellation, reconcile effects already in flight, and persist the last confirmed state. |

## Bounded concurrency and model routing

Parallelize independent work with an explicit concurrency cap and a shared budget. Serialize external writes that share resources unless the resource-level contract makes them safe. Use circuit breakers for repeated failures where downstream overload is a real risk. Select model fallbacks only within the configured authority, disclosure and capability contract. An alternate model or tool must preserve required schema, policy, verification and data handling. Record the model actually reported by the provider. A fallback follows the same checks as the primary route.

## Signals and verification

Record run/step/tool spans with outcome classification, operation/attempt IDs, timings, tokens where exposed and a pointer to verified state. Configure logging and trace storage for redaction, access and retention. Treat OpenTelemetry GenAI attributes according to the stability of the specific version in use. Prefer redacted inputs or opt-in capture and recheck which fields the SDK sends. Budget thresholds should apply across delegated work and retries, not only to completed model calls.

Use a layered verifier only as needed: validate machine-checkable invariants first, then use an independent evaluator or a human for consequential semantic questions. Exercise timeout-after-commit, duplicate delivery, expired leases, missing permissions or stale state as applicable. A replay uses stubs or isolated state unless an explicit external effect is intended. Record differences in runtime, fixtures or configuration that limit what replay establishes.

## Primary sources reviewed 2026-12-02

- [OpenAI harness engineering](https://openai.com/index/harness-engineering/)
- [Anthropic effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)
- [Anthropic harness design and independent evaluation](https://www.anthropic.com/research/harness-design-long-running-apps)
- [Temporal activity idempotency and retries](https://docs.temporal.io/activity-definition)
- [OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
