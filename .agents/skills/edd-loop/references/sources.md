# Sources and design rationale — 28 October 2026

Reviewed primary sources as available on this date. Model routing below is a user preference, not a published comparative benchmark. Official guidance evolves; recheck relevant client/model APIs before relying on capabilities in another environment.

| Source | Supported design decision | Limit |
| --- | --- | --- |
| [OpenAI: Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent) | Delegate independent bounded work with focused context; avoid parallel contention and extra agents for one slow external operation. | API guidance is not proof of this client's permissions, model exposure or runtime configuration. |
| [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills) | Focused instructions, explicit inputs/outputs and progressive disclosure; validate activation boundaries. | Does not require a new orchestration framework. |
| [OpenAI: Rethinking skills and prompts](https://learn.chatgpt.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra),11September2026 | Retain useful constraints and remove redundant accumulated scaffolding. | Not evidence that this task needs Astra or any model substitution. |
| [Agent Skills specification](https://agentskills.io/specification) | Portable metadata, package structure and selective references. | Client invocation controls/adapters are extensions, not universal fields. |
| [Anthropic: Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents),9January2026 | Evaluate actual outcomes/artifacts; inspect transcripts and grader failures; combine deterministic checks with judgment where appropriate. | A passing format check does not prove end-to-end agent behavior. |
| [OpenAI skill-creator example](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md) and [Codex sample](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md) | Keep the entrypoint concise and detailed conditional material in references. | Examples, not copied normative procedures or guaranteed client behavior. |

The user's staged project experience supplied additional failure cases: runtime/lock and remote-base drift discovered late; local versus CI build-mode mismatch; stale wording/HEAD-response test oracles; ambiguous device-versus-deployment acceptance; noisy unchanged waits; and stale statuses across handoffs. The smallest reusable responses are preflight, phase-scoped criteria with explicit amendments, artifact-bound reacceptance, original-failure preservation and one current status pointer. Private project details and transcripts are not required by this skill.

Preserved from the earlier loop: explicit-only activation, leading max=N, default three bounded rounds, deterministic checks before a fresh read-only verifier, compact briefs and no silent fallback. Expanded: substantive task planning/resumption and specialist selection. Kept out: automatic release/posting, global installation changes, fabricated cost/quality scores, a new evaluation framework and project-specific device obligations.
