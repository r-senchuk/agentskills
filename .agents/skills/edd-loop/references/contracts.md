# EDD loop contracts

Use this record for the current task, not as a requirement to build a tracking system. Keep detailed evidence in the project's established location; private payloads and raw transcripts stay out of public skill packages.

## Contents

- [Invocation and budget](#invocation-and-budget)
- [EDD and stage record](#edd-and-stage-record)
- [Criteria, authority and amendments](#criteria-authority-and-amendments)
- [Worker and verifier briefs](#worker-and-verifier-briefs)
- [Evidence and deterministic gate](#evidence-and-deterministic-gate)
- [Verdicts and resumption](#verdicts-and-resumption)

## Invocation and budget

Accept `max=N` only as the first whitespace-delimited token after `$edd-loop` or supported `/edd-loop`. N must be a base-10 positive integer; an invalid leading token is `BLOCKED`, not guessed or clamped. Remove only that token when normalizing the task. A later phrase such as `set max=5 in config` is task content. Resolve optional `plan`, `implement` or `resume` next; otherwise use the user's/client's explicit mode, defaulting to implementation. Do not mistake a mention of the skill as an editing target for an execution request.

Default to three product rounds. A round comprises a bounded candidate repair/evaluation attempt, its deterministic checks and, only on required gate success, fresh acceptance verification. A demonstrated product failure or completed substantive acceptance evaluation consumes the round. Interruption solely by infrastructure/access, unavailable evidence or an independently established harness defect keeps the same round open, including a verifier's `BLOCKED` response solely for such a dependency. If any required check or verifier finding established a product defect, consume the round even when infrastructure also failed. Unclassified failures stay unresolved, not automatically exempt. Plan-only preflight and unavailable dispatch consume no product round.

Bound recovery separately: default two executions per distinct blocking cause, including the initial failure and at most one justified retry. Record the cause, command, candidate/config identity, relevant intervention or transient-failure hypothesis, and result. Do not spend the retry without a plausible change; stop sooner when no authorized recovery exists. Exhausted recovery means the affected phase is `BLOCKED`, even with product rounds remaining. A new message, renamed log, identical error or unrelated successful probe does not reset recovery. Reopen only with evidence of a relevant external-state change or an explicit recovery-budget amendment, within overall validation/time/cost limits. Authorization permits an action; it does not prove technical recovery. No repeated permission bypasses or silent build-system substitution.

`max=N` limits product rounds, not recovery executions. On an older EDD, preserve historical accounting and propose an explicit migration amendment before applying these revised rules; do not retroactively reset budgets. If a requested limit exceeds available validation resources, stop for a decision rather than silently changing it.

A single task has one limit; a staged program records a separate bounded limit per implementation stage and an overall validation budget before dispatch. `max=N` supplies each stage's limit unless an explicit existing EDD states otherwise; do not invent stages to multiply retries. On resume preserve actual rounds consumed. An explicit new limit needs a recorded amendment; a repeated invocation does not reset an existing stage's budget.

Plan Mode is read-only: return the proposed EDD/assignments in the response without writing project artifacts, dispatching workers or running acceptance verification. Reading instructions/status to plan is allowed. An implementation run saves the EDD before its first edit, in the existing project convention or a scoped task record. A missing required input blocks its dependent stage, not unrelated authorized work.

## EDD and stage record

```text
EDD: <task/stage ID, revision and evidence location>
Task: <one sentence preserving requested outcome, scope and authority>
Phase: <plan | implement | resume; acceptance scope e.g. local implementation>
Baseline: <repository, HEAD/base ancestry if relevant, dirty/staged/untracked scope>
Inputs: <instruction paths, prior accepted outputs, hashes and limitations>
Environment: <runtime/lock, tools, intended build/CI mode and observed differences>
Authority: <allowed local writes/external actions; explicit exclusions and approvals>
Required criteria:
  R1: <observable outcome, scope/phase, owner, check/pass condition, evidence target>
Advisory criteria:
  A1: <useful observation, non-gating; unknowns allowed>
Later dependencies: <phase/owner, missing evidence/action; not a current-phase veto>
Deterministic gate: <exact commands, environment, exit/output pass conditions>
Assignments: <stage ID, dependencies, expertise, exact owned paths, input references>
Dispatch: <per role exact model/reasoning, source of selection, effective permissions>
Input delivery: <source/base + overlay or artifact hashes, how worker receives them>
Budget: <product-round limit/consumed/open round; recovery executions per cause; total validation constraints>
Verifier: <fresh read-only role and exact selected model/reasoning>
Amendments: <revision, prior rule, explicit decision/authority, effect on evidence>
Current state: <phase/candidate, verification verdict if run, next action and owner>
```

For a small task combine fields in a compact record; do not generate empty registers. Each required criterion needs a check and evidence target. Give the check an expected observable outcome and enough scope to recognize a negative result. Confirm that consequential assertions fail on a known-bad artifact or input when feasible. Judge quality where appropriate against a stated rubric and examples; use direct state assertions for effect, authority and format. Label human/manual checks explicitly instead of forcing every criterion into a shell command. If a required check cannot run, stop that phase before implementation unless it belongs to a documented later stage. Never promise its completion from emulation or source inspection.

## Criteria, authority and amendments

Required means required **for the named acceptance scope**, not universally a release gate. Advisory means non-gating. Keep these dimensions separate:

| Dimension | Example distinction |
| --- | --- |
| Execution | not started / running / completed / blocked |
| Check result | PASS / FAIL / NOT RUN / UNKNOWN |
| Acceptance | local candidate accepted / release held / final acceptance pending |
| Authorization | local edits authorized / deployment separately authorized |
| Exposure/outcome | deployed / message attempted / received / business outcome observed |

A missing metric is not zero, an indexing request is not indexing, and a file read is not comprehension. Design boards, headless tests, native browser zoom and real-device tests establish different claims.

Resolve short approvals from context: “I authorize” can approve one clearly pending action, but if several materially different permissions were presented, do not choose between exact copy, release, account changes and extra budget. Continue already authorized independent work; ask one concise question naming the unresolved choices before dependent actions. Bind exact-copy approval to bytes actually presented or clearly linked for review, not unseen wording inferred from a general progress summary. Do not ask again for authority already established in the conversation.

Fix criteria before work. Add a discovered safety requirement only with its applicable source/authority; otherwise propose it as advisory. Do not turn missing research, human studies or provider reports into new release vetoes by default. Conversely, an unmet recorded required criterion remains unmet.

Change scope, acceptance criteria or a selected model through an explicit recorded amendment: original rule; reason/evidence; user decision or existing delegated authority; revised scope; affected receipts/checks. Never let a worker edit its own success criteria to pass. No silent fallback or weakened oracle. A generic “go”, “resume” or “deploy” does not waive a recorded device/acceptance gate. If deployment and final acceptance were separated in the approved EDD, apply those distinct rules; otherwise obtain an explicit decision before crossing a blocked gate. Authorization is not a test result.

An authorized external action follows the project's release/messaging contract, not a universal procedure invented here. Reconcile source/base/protected changes before commit, intended production build configuration before validation, and actual saved state after writes. Do not install dependencies globally, expand permissions, alter accounts or submit indexes as incidental preparation.

## Worker and verifier briefs

Keep briefs at or below 400 tokens. Reference paths rather than pasting large inputs; if workers cannot access paths, provide a supported bounded immutable input packet and record delivery limits. Context size is a budget, not a completeness metric. For every role preflight client, resolved source/installed skill path, exact requested model/reasoning, available read/edit tools, effective permissions and actual input accessibility. Record only reported worker identity/usage; do not infer actual model calls from spawn count.

```text
Role: <expertise and stage ID; implementation owner>
Task: <assigned outcome/criterion IDs>
Read: <instructions, EDD and exact relevant input paths/revisions>
Own: <exclusive write paths; excluded/shared resources>
Checks: <relevant commands and expected outcome>
Constraints: no delegation; external effects only as expressly authorized in EDD
Preservation: You share this codebase with other contributors. Preserve their changes.
Edit only your assigned files and adapt to existing work. Do not revert unrelated changes.
Handoff: changed paths, raw evidence references, limitations and next dependent action
```

Parallelize independent work only. On Codex, at most two implementation workers concurrently (or lower host capacity); keep small dependent work with the coordinator. Serialize builders/output directories, signed-in browsers and release writers. A worker cannot review its own output as independent acceptance. If work requires unavailable skills/tools, stop the dependent assignment without silently changing its client/model. In a one-writer project, assign exact inspection scope and expected findings or evidence to each specialist. A lane specialist can review the integrated diff and raise specific gaps. Only the fresh verifier issues the acceptance verdict.

After the required deterministic gate passes, invoke a fresh read-only verifier with no inherited implementation conversation:

```text
Role: <fresh independent verifier; selected model/reasoning>
Task/EDD: <normalized task; EDD revision and authorized amendment paths>
Inspect: <exact candidate hashes, changed paths, diff and relevant baseline inputs>
Evidence: <raw commands/results/artifacts with dates/configuration and limitations>
Preflight: <client, resolved skill path, model/reasoning, effective read-only permissions>
Rules: no writes, shell/command execution or delegation; inspect raw artifacts;
required criteria first, advisory findings separate; no implementation conclusions supplied
Output: one verdict followed by criterion-to-evidence findings and exact gaps
```

The coordinator runs checks the verifier cannot execute. Require effective session-level filesystem read-only permissions for the verifier and record their enforcement separately from instruction-based shell/delegation prohibitions. Codex roles inherit their parent sandbox and approvals. Use a fresh read-only parent or the [separate Codex verification route](./codex-verification.md); never infer enforcement from the role file. When the verifier receives inline evidence only, record the packet’s coverage and require raw evidence for every gating claim. If the host cannot enforce the required filesystem restrictions, or the project requires stronger tool-level denials than available, stop verifier dispatch and report the missing capability. Never claim that an instruction removes a tool. A reviewer may request a check without executing it. Give the implementation owner actionable failed checks for repair; the next fresh verifier receives raw evidence and EDD amendments, not the previous verdict or worker self-assessment. Raw failure records are permitted; conclusions are not substitutes for artifacts.

## Evidence and deterministic gate

Smoke-check a representative case before a broad run, without reducing the agreed coverage. For each required command retain command/runtime/config, exit status, candidate identity and evidence reference. A pass on another build configuration cannot clear the intended artifact. Validate composed interfaces after integrating disjoint work; component receipts do not exercise changed interactions. Source manifests must state coverage; selected files are not a whole-repository proof.

When a commit or package is in scope, freeze the selected tree or artifact and validate it in an isolated checkout or export before acceptance. Use the intended runtime and configuration. Identify any external fixture or dependency that is deliberately supplied, and record its identity and how it was provided. A passing dirty checkout or preview export cannot prove the clean commit is self-contained. If a candidate relies on an untracked file, determine whether it belongs in the authorized deliverable or should be explicitly optional. Do not silently include unrelated work. If an ignored file is optional, exercise both its absence and presence where they change behavior. Verify the promoted tree or artifact against the validated identity and account for remaining staged, unstaged, untracked or intentionally local files when reporting Git state.

Classify a failure before repair:

| Kind | Treatment |
| --- | --- |
| Product defect | Repair within owned scope, preserve negative tests and run affected checks. |
| Harness/oracle defect | Preserve failed original; verify expected behavior against independent contract/source and actual responses; correct narrowly, including a negative case when meaningful. |
| Infrastructure/access | Keep code/model outcome separate; stop dependent work or use an expressly authorized alternative with separate attribution. |
| Unavailable evidence | NOT RUN or UNKNOWN, never PASS/zero; block only criteria required for this phase. |

For infrastructure recovery inspect the exact failing operation and effective execution mode. Prefer a small check through the actual toolchain. A socket test, successful parent process or granted permission establishes only that observation, not child-build/full-command success. After an authorized intervention, rerun the affected required operation within recovery limits. An alternate compiler, mock provider or CI path needs an explicit recorded configuration/evidence decision before use. An authorized equivalent path can supply acceptance evidence only for its actual candidate/artifact against the unchanged required criteria.

A failing required deterministic gate skips acceptance verification. A separately labeled diagnostic source review may inspect a concrete issue under the same model/read-only permission contract, without an acceptance verdict or gate waiver. Confirm the active adapter permits this mode; an acceptance-only brief or adapter cannot be repurposed implicitly. Otherwise use coordinator source inspection. For semantic/manual required criteria, obtain the specified evidence and let the acceptance verifier assess it after deterministic success. Run one stable broad check when required; after repairs rerun affected commands plus anything whose assumptions were invalidated. If an original whole command failed and only affected parts were rerun, report combined evidence, not whole-command success.

Freeze source, build mode and artifact identity at acceptance. Before promotion, confirm the verified candidate ID still matches the candidate being promoted. Reuse earlier check evidence only where inputs, command and configuration match or a specific unaffected dependency boundary is documented. If candidate identity changed, rerun affected checks and obtain fresh scoped verification before promotion. A rebuilt CI export or changed configuration invalidates affected receipts: compare it, explain differences, test affected behavior and obtain fresh scoped verification. Preserve original rejected output before corrections or fallback. Collect no credentials, passenger data, private messages or raw reasoning in the evidence packet. Keep public citations source-to-claim traceable; inaccessible sources are unverified, not automatically false.

## Verdicts and resumption

The first non-empty verifier line is exactly one token:

```text
VERIFIED
INCOMPLETE
BLOCKED
```

Then map every required criterion to evidence, label advisory findings separately and name the next safe action. `VERIFIED` requires all required criteria/checks for the named candidate/phase to pass. It does not imply release, publication, human usability or outcome success. `INCOMPLETE` permits a safe bounded repair with rounds remaining. `BLOCKED` means required authority/input/check/permission or a safe repair path is unavailable, or the round limit is exhausted. At the final configured round unresolved work is `BLOCKED`; no fourth verdict is introduced for unknowns.

Planning stops with a plan, not a verification verdict. Once implementation begins, the loop reports one of these three verdicts, scoped to its stage. A program may contain verified stages and blocked dependent stages without claiming overall completion. Resume from the single current status record, recheck only mutable state needed for the next action, preserve consumed budgets, and leave historical observations tied to their dates/candidates.

Final handoff: exact changed paths/diff; EDD revision and criteria results; command/evidence identities and any original failures; rounds/budget used; verifier verdict/scope; actual authorization/publication/outcomes; unknowns, next action/owner; cleanup and reasons for retained worktrees/artifacts. Report requested model settings separately from actual reported identity, and unavailable token/cost fields as unavailable. Do not create a new evaluation framework to produce these records.
