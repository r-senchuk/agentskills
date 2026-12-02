---
name: agent-testing
description: Test AI agents with offline model and tool doubles, controlled integration trials, and outcome-based evals. Use for tool choice and arguments, handoffs, agent regressions, or prompt, model and harness changes. Excludes tests for non-agent apps and production monitoring.
argument-hint: "Agent workflow, target behavior, existing tests, and whether live trials are in scope."
user-invocable: true
license: MIT
metadata:
  author: "Roman Senchuk"
  version: "1.2.0"
  last-updated: "2026-12-02"
---

# Agent Testing

## When To Use

Add or repair tests for a tool-using agent, compare an agent change with a baseline, or investigate why an eval disagrees with observed behavior. Use the existing test runner and agent entry point.

## Inputs To Collect First

Read the agent contract, supported tools and permissions, state store, framework and lockfile, existing fixtures, and budget for model calls. Get a representative success, boundary case, and known failure. Identify the observable final state or artifact and which requirements need trace evidence. Discover existing rules before introducing external services, paid runs, or CI changes.

## Procedure

### Step 1 — Select the smallest useful test tier

| Tier | Use when | Pass evidence |
| --- | --- | --- |
| Offline, default | Deterministic routing, schemas, tool permissions, state transitions, retries and handoffs | Assertions against returned data, traces and fixture state from the real agent entry point |
| Controlled integration | Real SDK serialization, sandbox tool wiring or actual model behavior matters | Sandbox trace and checked outcome, with environment and model identity |
| Evaluation | Prompt, model or harness quality varies across realistic tasks | Baseline and candidate distributions, with explicit grader criteria and budget |

A mock validates the application behavior exercised by the mock. Select higher tiers when their evidence is necessary or requested. Use [test double patterns](./references/mock-patterns.md) for protocol boundaries and [eval design](./references/eval-framework-comparison.md) for controlled comparisons.

### Step 2 — Build tests around outcomes

Use fake model responses or stub tool adapters at the smallest external seam. Drive the normal entry point with disposable state. Assert the real tool arguments, scope propagation, final state and absence of forbidden effects. Check order, exact wording or number of calls when it is contractual. For actions with retries, simulate timeout after commit and verify reconciliation or deduplication. For handoffs, check delegated task scope, consumed inputs, missing permissions and return of usable evidence.

Keep fixture state fresh on every trial. If the test depends on a provider shape, use a sanitized fixture from the installed SDK or exercise that SDK separately. Block unintentional network access in the offline tier. Test a known-bad artifact or trace to check that each consequential assertion can fail.

### Step 3 — Grade variable behavior when needed

Define representative and difficult cases before comparing versions. Record the expected outcome, forbidden effects, and exact observations that establish success. Use deterministic state, schema and invariant checks first; use a calibrated rubric for semantic quality. Grade the final state independently of the agent’s completion claim. Inspect output and trace when a case fails, and distinguish product, grader, fixture, and provider failures.

Compare baseline and candidate under matched fixtures, permissions and budgets. Repeat cases where variability matters and report pass counts, trial counts and failure categories. Preserve distinct major variants, such as a tool being unavailable or a task legitimately needing no tool. Model-based graders should be calibrated on known positives, negatives and boundary cases, receive only the needed evidence, and have their disagreement sampled.

### Step 4 — Run and report the selected coverage

Run offline tests first and keep them usable without API keys. For authorized model trials, limit concurrency, tokens and cost. Capture test commands, versions, configuration, selected cases, attempts and gaps. Store redacted artifacts and avoid putting raw prompts, credentials, or customer data in shared fixtures. Report behavior coverage and reasons for any skipped tiers.

## Completion Checks

- At least one representative test drives the normal entry point for the changed behavior, or a concrete blocker is reported.
- Critical assertions are tied to observable state or contractual trace details and can detect a known-bad case.
- Offline tests make no real model or tool calls. Authorized integration and eval results identify the actual environment, configurations and limits.
- A quality claim is supported by its selected evidence, including baseline and sample size when used.

## References

- [Test double patterns](./references/mock-patterns.md)
- [Evaluation design, execution and tool selection](./references/eval-framework-comparison.md)
