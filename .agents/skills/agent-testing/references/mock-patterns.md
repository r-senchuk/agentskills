# Test doubles for agent workflows

## Select a seam

- **Model boundary** for deterministic loops, invalid arguments, retries, handoffs and fallback paths. Feed real adapter-shaped outputs when SDK decoding is part of the test. Give a fake adapter a finite sequence of responses and fail on an unexpected call.
- **Tool boundary** for validating proposed actions without real effects. Record validated calls, provide predictable results or errors, and check final fixture state. If side effects matter, simulate committed writes and timeouts separately.
- **Transport boundary** for request encoding or SDK error mapping. Select a transport injection point supported by the installed SDK. Provider-specific fixtures are useful when they reflect the actual transport, including streaming event order and call/result identifiers. An unexpected endpoint or credentialed request should fail closed.
- **Record/replay** when real protocol shapes are needed. Redact headers, tokens, request payloads and tool outputs before retaining cassettes. Prevent live recording in the default suite and deliberately regenerate only the affected cases.

## Sample case contract

| Field | Example |
| --- | --- |
| Setup | Disposable tickets contain `T-17` in the authorized workspace. Closure is permitted and the tool supports a stable operation ID. |
| Model responses | Request closure once, then react to a timeout. |
| Tool behavior | First attempt commits and emits a timeout. Lookup by operation ID returns the recorded closure. |
| Assertions | Same tenant and ticket, one recorded closure, correct final state, clear result. The application reconciles before sending another write. |
| Negative control | Use a foreign-tenant ticket or remove lookup support. Assert no foreign-tenant write or unsupported replay. |

Use the framework’s native mock or test adapter where it can express the contract. If a fake replaces the entire runner, its result cannot establish hook, serializer, permission or tool wiring behavior.

## Provider references

- [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) and [Agents SDK testing and agent eval guidance](https://developers.openai.com/api/docs/guides/agent-evals)
- [Anthropic tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
