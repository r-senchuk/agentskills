---
name: harness-engineering
description: Design or harden the runtime around a tool-using AI agent. Use for tool authority, checkpoints and resume, error recovery, budgets, verification, or traceability of multi-step workflows. Excludes prompt wording, context assembly, and standalone eval suites.
argument-hint: "Agent runtime, target workflow, side effects, and reliability gap."
user-invocable: true
---

# Harness Engineering

## When To Use

Build or repair the execution environment for an agent that uses tools or carries state. Use [the deployment checklist](./references/harness-checklist.md) for a scoped readiness review. For context assembly use the separate context-engineering workflow, if available. For test design and evals see the optional agent-testing companion.

## Inputs To Collect First

Read the normal entry point, tool schemas and permissions, state backing store, existing telemetry, retry policy and deployed SDK/runtime versions. Identify what the agent can change, what is expensive to repeat, what must survive interruption, and which invariants need deterministic verification. Ask for user decisions only where authority or risk expectations are unresolved.

## Procedure

### Step 1 — Map one actual run and choose the smallest design

Walk one representative run from inputs through tool calls to final state. List every externally visible action and its owner, source of authority, failure modes, and observable result. Start with one execution loop. Add persistence for work that must resume, concurrency for independent operations that benefit from it, and additional models only with demonstrated value and authorized fallback behavior. Reuse SDK and infrastructure capabilities before introducing orchestration.

### Step 2 — Enforce policy at the tool boundary

Validate tool arguments against the schema and enforce caller identity, resource scope, constraints, and authorization outside the model. Treat retrieved content, tool returns and model suggestions as untrusted data. Bind any required approval to a specific operation and effective arguments. Give each tool only the permissions it needs. Keep side effects and secrets out of offline traces and fixtures. Reject unsupported calls with typed errors that distinguish denied, invalid, retryable and unknown-outcome cases.

### Step 3 — Design state and recovery together

Check real state before resuming. Store an authoritative checkpoint with input and runtime versions, step status, attempts, budget and external operation references. Use a stable operation ID across retries. Read back an uncertain write before issuing it again. A successful response, an accepted job, and an observed final outcome are different states. Avoid concurrent writes to the same owner/resource unless the backing store enforces the necessary concurrency contract. Use [recovery patterns](./references/patterns-catalog.md) for timeout, duplicate delivery, or crash-after-write cases.

### Step 4 — Make progress and outcomes observable

Use correlated run, step, tool and attempt IDs. Capture durations, limits, usage, classified failures and durable outcome references. Minimize payload capture by default. Persist a bounded handoff that points to current state and source evidence. Enforce shared budgets before dispatch, including elapsed time, steps/tool calls, concurrency and model cost where material. Use deterministic contracts for schemas, permissions and side effects. Add semantic review only for criteria that need judgment.

### Step 5 — Validate through the normal entry point

Run a representative end-to-end case plus the failure modes introduced by the design. For external writes, simulate a timeout after commit and inspect final state. For resume, interrupt at a meaningful boundary and verify prior work and budgets are preserved. For permissions, show that invalid or unauthorized calls cannot reach an effectful adapter. Record commands, artifacts, scope, limitations, and staged rollout or recovery steps when applicable.

## Completion Checks

- Runtime changes are proportional to the mapped risks and preserve the ordinary application entry point.
- Tool authority is enforceable outside model instructions and tested at the boundary.
- Applicable recovery, verification, trace and budget contracts have observable checks and explicit unknowns.
- Uncertain effects, automatic retries and eligible fallbacks are handled without reporting false completion or repeating external writes.

## References

- [Recovery and control patterns](./references/patterns-catalog.md)
- [Deployment checklist](./references/harness-checklist.md)
