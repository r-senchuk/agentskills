# Models and client bindings

## Selection policy

These defaults reflect the user's chosen workflow as of 28 October 2026, not a benchmark or promise of model availability/cost. An explicit task selection takes precedence. Record the exact selection per assignment before dispatch; do not use an unqualified `latest` alias or silently substitute when unavailable.

| Assignment | Default model | Default reasoning |
| --- | --- | --- |
| Architecture, ambiguous integration, complex implementation, release engineering | `gpt-6.1-sol` | high |
| Bounded technical implementation, research synthesis, design artifact production | `gpt-6.1-terra` | high |
| Simple inventory, formatting, straightforward bounded edits | `gpt-6-luna` | medium |
| Independent EDD acceptance verifier | `gpt-6.1-sol` | high |

Select expertise before model. For routine tasks medium reasoning may suffice; an explicit user or EDD override must be recorded. Do not assume all agents need high reasoning. If a task outgrows its brief, return a replan recommendation; do not change model, scope or retry budget mid-run without an authorized amendment. Prefer coordinator execution for tiny dependent steps rather than dispatch overhead. Never use implementation-worker self-review as the independent verifier.

Resolve roles from the active host's exposed capabilities before fixing assignments. A named implementation adapter is optional unless its configuration supplies a required tool, permission or behavior. If absent, record an available worker with the same expertise, model/reasoning and enforceable constraints when those capabilities suffice; no extra user approval is needed for a routine equivalent assignment. If capability/model equivalence is unavailable, stop that assignment. This never permits replacing the enforced read-only acceptance verifier with a generic writer or treating an on-disk adapter as loaded in the current session.

For the selected model/reasoning, no fallback, model substitution, or automatic retry on another model is allowed. An unavailable exact model is `BLOCKED` for that dispatch. Offer an explicit alternative or continue independent unaffected stages; do not call infrastructure refusal an implementation failure. A user-authorized alternative is a new recorded selection, not evidence the original attempt succeeded.

## Codex

Use built-in workers for disjoint implementation, with the EDD's exact model/reasoning and fresh/minimal context. The `edd_verifier` adapter enforces filesystem read-only sandbox permissions; its role instructions prohibit shell execution and delegation. Record which restrictions the host enforces and which are instruction-based. If the EDD/project requires stronger enforcement than available, block dispatch. The caller supplies the exact EDD-selected verifier model/reasoning. The adapter does not pin the old model family. If custom roles are unavailable, a generic worker is not an automatic substitute for an enforced read-only verifier.

Respect host requirements for model overrides and history isolation. The canonical source skill can be invoked directly from a repository or through an installed link: record its resolved path and provenance instead of demanding a nonexistent global directory. The library's shared installation root remains `~/.agents/skills`; legacy client links do not authorize migrating or duplicating an installation. Preflight the actual active adapter instructions, not just the repository copy. An already-running session may retain an earlier adapter revision; do not claim hot reload or change home settings to conceal that mismatch.

## OpenCode

The retained implementation adapter `edd-luna-worker` pins `openrouter/openai/gpt-6-luna`, medium reasoning; `edd-sol-verifier` pins `openrouter/openai/gpt-6.1-sol`, high reasoning, with bash/edit/task disabled. A provider prefix is a client-specific model binding, not proof that the provider exposes it or that a model call occurred. Confirm installed identities and permissions before dispatch.

The packaged OpenCode worker supports the simple Luna profile only. For a Terra/Sol implementation assignment, require an already configured matching adapter or a documented, supported per-dispatch model/reasoning override whose effective identity is verified. If neither exists, mark that assignment `BLOCKED` and propose separately authorized adapter preparation. Do not run a complex assignment on Luna as a silent downgrade, edit installed configuration, or claim all model profiles were runtime-tested. The `/edd-loop` command is a thin invocation adapter, not a second procedure.

## Capability preflight

Record client and invocation mode; resolved skill/contract path; task-stage selection; model/reasoning source; actual read/edit tool availability and verifier restrictions (enforced versus instruction-based); input visibility; host concurrency and budget. Repeat when those conditions change and before each fresh verifier, reusing unchanged verified fields. Report requested versus reported identity distinctly. No inspection of credentials, opaque private histories or raw reasoning is needed.

## Optional tool roles

- **Vibe** can perform a bounded review or produce an isolated edit through its supervisor. Check preparation for the selected candidate and use a fresh grant for the exact request. Record the supplied context and observed reads when available. Independently validate the exported result against the EDD.
- **agy** can perform a bounded review through the experimental supervisor backend when the selected configuration passes preparation. The live stock-review evidence covers the configuration with the supervisor hook enforcing tool policy. Hosted edits and strict-mode preparation require their own evidence.
- **Jev** can answer a bounded semantic question with defined choices, such as classifying a finding against the EDD criteria. Record the question, choices and judgment. The coordinator retains acceptance responsibility. Required deterministic checks and fresh verification still apply.

Choose only roles that advance the task. Preserve the EDD's resolved permissions, model requirements and evidence scope.
