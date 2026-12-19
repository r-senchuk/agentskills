---
name: edd-loop
description: "Use when the user explicitly invokes $edd-loop to plan, implement or resume substantive work against a written Evaluation-Driven Definition (EDD), with bounded specialist work and independent verification. Not for standalone audits, trivial edits or uninvoked implementation."
argument-hint: "[max=N] [plan|implement|resume] Task or existing EDD path, scope, criteria and validation commands."
user-invocable: true
disable-model-invocation: true
---

## When To Use

- Activate only through explicit `$edd-loop` or a supported `/edd-loop` invocation. Subsequent instructions may continue that active assignment; unrelated tasks do not inherit activation or authority.
- Use for substantive implementation, including its planning phase and resumption. Default to implementation when neither the user nor the client selects planning.
- Do not use for standalone audits, reviews, trivial changes or work outside authorized scope. A request to edit this skill is skill maintenance, not an instruction to execute the procedure being edited.
- Keep the process proportional: one bounded task needs one EDD; a larger strategy needs linked stages, not twelve mandatory sessions or an orchestration framework.

## Inputs To Collect First

Read [contracts](./references/contracts.md) for the record, round limit and acceptance rules. Collect the task or existing EDD, current phase, paths, required/advisory criteria, permissions and validation budget. A leading `max=N` overrides the default three rounds; resumption does not reset consumed rounds.

Use [models and clients](./references/models-and-clients.md) before dispatch. Resolve the actual skill location, client capabilities, exact requested model/reasoning and effective permissions. Do not install or modify client configuration as implicit preparation. Use [scenarios](./references/scenarios.md) when validating or changing this skill, not during every implementation run.

## Procedure

### Step 1 — Reconcile scope, environment and authority

Inspect repository instructions, HEAD/branch, staging, dirty and untracked paths before edits. Protect pre-existing work, including overlapping hunks. When release is in scope, inspect the relevant remote-base ancestry read-only and resolve the intended CI/build configuration early. Check runtime/lock agreement, available tools and input visibility; a clean worktree does not inherit dirty inputs.

The coordinator owns the EDD, dependency order, integration, shared resource control and current status. Record permissions separately for local edits, commit, push, deployment and external messages; honor existing authorization without asking twice. A model choice or skill invocation grants no additional tool or external-effect permission.

Before broad edits or worker dispatch, run the smallest representative check through the actual required build/test path when execution permissions, subprocesses or dependencies are uncertain. A standalone capability probe does not establish toolchain readiness. Reuse valid current evidence; avoid an expensive full baseline merely as ritual. Diagnose blocked required execution before producing a large candidate.

### Step 2 — Write the EDD and execution plan

Before implementation edits, record observable criteria, phase-specific acceptance, exact checks/pass conditions, evidence targets, bounded rounds and exclusions. Distinguish required criteria for this phase from later dependencies and advisory research gaps. Missing required authority or evidence blocks that phase; it need not stop independent authorized stages.

Use outcome-based criteria. For consequential checks, identify a representative expected failure or negative control, and define an independent manual or semantic check only when the outcome requires it. Map requested outcomes to implementation or explicit remaining dependencies. Plans and evidence-collection briefs do not satisfy requested implementation. Propose staging without silently reducing scope. Keep one current task record linked to raw evidence; avoid duplicating mutable status across reports.

For larger work, define stage IDs, dependencies, specialist expertise, exact output ownership, model/reasoning, inputs, acceptance and the next action. Separate design, implementation, independent acceptance, release and outcome evaluation where their evidence differs. Do not invent extra stages for a small task.

In Plan Mode or explicit `plan`, return the EDD and assignments, then stop: no implementation edits, worker execution or verifier calls. Read-only planning checks are allowed. In `resume`, reconcile current bytes, receipts, amendments and consumed budget before proceeding; never restart from stale summaries.

### Step 3 — Assign bounded specialist work

For optional Vibe, agy and Jev roles, use the [tool selection and evidence guidance](./references/models-and-clients.md#optional-tool-roles).

Select model and reasoning by task risk using the model reference; honor explicit user selections. Delegate only independent work worth the extra context/coordination. Keep short dependent work with the coordinator. On Codex use at most two independent built-in workers concurrently, or a lower host limit. Serialize shared builders, native browsers and external writers. Workers may not delegate. Where project rules require one writer, give specialists disjoint read-only lanes and keep all edits with the coordinator.

Keep briefs at or below 400 tokens, with paths to the EDD, inputs and exact owned outputs. For isolated workers, establish that unpublished inputs are actually accessible with their intended bytes; paths or successful reads alone do not prove understanding. Preserve context limits in the handoff. After integration, reuse a lane specialist for a focused review of the actual diff when useful. Treat that review as diagnostic input. Do not pass implementation conclusions to the fresh verifier.

### Step 4 — Implement and validate the candidate

Smoke-check a representative harness case before broad validation, especially when build mode, markup or external fixtures differ. Run relevant deterministic checks before the verifier. Use a stable broad gate when required; after repairs repeat affected checks and invalidate dependent receipts, rather than reflexively rerunning everything.

Classify failures as product, harness, infrastructure/access or unavailable evidence. Preserve the original result. Change an oracle only when independently checked requirements and raw behavior support the correction, retaining negative controls; never weaken a check merely to obtain a pass. Record staged passes honestly instead of claiming a failed whole command succeeded.

Bind results to actual source/artifact hashes and build configuration. When parallel work is integrated, recheck cross-branch contracts against the combined candidate. Distinguish designed, rendered, application-tested, deployed and outcome-observed evidence. Intercept external collectors/handoffs before synthetic QA. A different CI artifact requires comparison and affected reacceptance before promotion. When a commit or package is in scope, validate the exact candidate in isolation from unrelated staged, unstaged, untracked and ignored inputs. Use the [candidate evidence rules](./references/contracts.md#evidence-and-deterministic-gate).

### Step 5 — Obtain fresh independent verification

Only after all required deterministic checks for this phase pass, start a fresh verifier at the exact model/reasoning resolved in the EDD. Establish the effective permission boundary before dispatch. The verifier is read-only and may not delegate. For Codex use the [verification routes and sandbox probe](./references/codex-verification.md). Provide the normalized task, EDD/amendments, changed paths/diff and raw check artifacts with provenance, not worker conclusions or prior reviewer verdicts. The coordinator runs commands the verifier cannot run.

Require exactly one verdict: `VERIFIED`, `INCOMPLETE` or `BLOCKED`, scoped to the EDD phase and candidate. Advisory unknowns do not become hidden vetoes. The coordinator independently inspects artifacts and findings before integration. Pause promotion if the candidate changed during verification, and recover using the evidence reuse rule in the contracts. Correct mistaken rejections explicitly.

A blocked build can permit a separately labeled diagnostic source review under the same model/read-only permission contract when it advances a concrete diagnosis. It returns findings, not an acceptance verdict, and cannot clear the missing gates. Use this mode only if the active adapter permits diagnostic findings without an acceptance verdict; otherwise retain coordinator source inspection without broadening reviewer permissions.

### Step 6 — Repair within the budget or stop

A product round is a bounded candidate repair/evaluation attempt with deterministic checks and, after required gates pass, fresh acceptance verification. Product failures consume a round; interruption solely by infrastructure/access, unavailable evidence or an established harness defect keeps its round open. Count recovery separately, defaulting to two executions per blocking cause (initial failure plus one justified recovery). Classify before charging a round. Retry only with a relevant change or bounded transient-failure hypothesis; a generic approval or unrelated successful probe is not recovery evidence. Stop unchanged retries. Reuse the owner for repairs; no silent model fallback or budget reset. Follow the contracts for mixed failures and resumption.

`INCOMPLETE` permits repair within remaining scope/budget; `BLOCKED` ends the affected phase with a named dependency and safe next action. At the final configured round, unresolved work is `BLOCKED`. Changing criteria, models or budgets requires the authority described in the contracts; a later instruction such as “deploy” is not an implicit waiver of a recorded acceptance gate.

### Step 7 — Integrate, report and hand off

Keep one current status record pointing to immutable evidence; retain historical dates and receipts. Report changed paths, criteria/check results, round use, exact verdict/scope, candidate identity, unknowns and cleanup. Separate implementation state, verification, acceptance, authorization, publication and real outcomes. Report model/token/cost values only when exposed, distinguishing requested from reported identity.

Use progress messages for phase changes, actionable failures, decisions and completion. During unchanged external waits, follow host communication requirements with sparse heartbeats; do not create extra agents to poll the same operation or replay an uncertain write. Respect any tighter user limits.

Commit, push, release, indexing submissions and external messages only within their actual authorization. After authorized writes verify saved/live state. For a commit, check its tree against the verified candidate and confirm the disposition of remaining changes; require a clean checkout only if requested. For a release, future observation windows begin at actual exposure, not a plan date. Planning a follow-up does not create an automation. Clean up owned resources, preserve unrelated work, and name retained artifacts needed for reproduction.

## Completion Checks

- [ ] Explicit invocation, phase and scope resolved; unrelated work and existing authority preserved.
- [ ] EDD written before implementation; required/advisory criteria, phase gates and amendments explicit.
- [ ] Environment, input visibility, model/reasoning and effective permissions checked for each selected role.
- [ ] Dependency/ownership plan proportional; no concurrent writers to shared resources.
- [ ] Deterministic gate passed before fresh independent verification; failures and repairs remain traceable.
- [ ] Final verdict matches the actual candidate/phase and resolved round limit; no silent substitution or gate waiver.
- [ ] Product rounds and recovery executions are distinct; retries have a relevant reason and plans are not reported as implemented outcomes.
- [ ] Status, evidence, external-write readback and cleanup truthful; unavailable checks/outcomes stay unknown.

## References

- [EDD records, briefs, evidence and convergence](./references/contracts.md)
- [Model selection and client bindings](./references/models-and-clients.md)
- [Codex verification](./references/codex-verification.md)
- [Antigravity and supervised agy qualification](./references/antigravity-qualification.md)
- [Behavior scenarios for maintainers](./references/scenarios.md)
- [Dated primary sources and design rationale](./references/sources.md)
