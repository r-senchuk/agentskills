# Evaluation design, execution and tool selection

## Design

1. Start with a small representative set, including production regressions only after sanitization. Include legitimate tool use, legitimate tool avoidance, malformed inputs and realistic interruptions. Pin the task fixture, user authority, allowed tools, required outcome and forbidden effects.
2. Run each trial against pristine, equivalent state. Capture requested and observed model identifiers, framework and prompt versions, fixture revision, tool policy, budget and artifacts. Report changes in more than one variable when unavoidable.
3. Grade deterministic state first. For subjective outcomes, grade against narrowly scoped rubrics with anchors for pass, fail and borderline. Blind paired graders to variant names when practical. Have a human review a sample of disagreements. Spot-check a clearly bad candidate and a known-good candidate.
4. Repeat enough to expose variance where decisions depend on it. State the number of cases and trials, the aggregation rule, cost and time, and why any results were excluded. Separate reliability across repeated trials from the chance that at least one attempt succeeds. Investigate strong average scores that mask a critical failure class.
5. Turn confirmed failures into regression cases. Use a held-out set when tuning prompts or rubrics to prevent overfitting. Keep private datasets and traces under appropriate retention and access controls.

## Choose a runner

| Situation | Default |
| --- | --- |
| Existing app tests can provision fixtures and assert invariants | Keep the current runner. Use table-driven tests and the normal agent entry point. |
| Need configuration-led prompt and model comparisons | Consider [Promptfoo](https://www.promptfoo.dev/docs/providers/) with a custom provider wrapping the real application. Pin its version and validate one offline case before running paid providers. |
| Existing Python suite needs typed agent metric integration | Consider [DeepEval](https://deepeval.com/docs/metrics-tool-correctness). Decide whether order, calls omitted and extra calls matter and check underlying fixture state separately. |
| Existing provider-managed traces and datasets are the accepted workflow | Reuse that platform. For OpenAI see [agent workflow evals](https://developers.openai.com/api/docs/guides/agent-evals). OpenAI’s hosted Evals API, dashboard and associated trace-grading workflow shut down on 2026-11-30. Use the supported trace and external evaluation path. Confirm data handling before uploading traces. |

A tool-name grader can miss wrong arguments and unauthorized effects. A string snapshot can detect format drift but is brittle for free text. Treat step-level traces as diagnostic unless the trajectory is itself a requirement. Distributed runs require explicit fixture isolation and shared budget accounting.

## Primary sources reviewed 2026-12-02

- [OpenAI Evals migration to Promptfoo](https://developers.openai.com/api/docs/guides/evals) and [current agent trace evaluation](https://developers.openai.com/api/docs/guides/trace-grading)
- [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [OpenAI agent improvement loop with traces and evals](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop)
- [Anthropic agent eval design and trial metrics](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
