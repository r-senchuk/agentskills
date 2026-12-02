# Evaluate a skill

## Choose the evidence that answers the question

| Question | Check | Evidence |
| --- | --- | --- |
| Does the package meet the repository contract? | Run the repository validator and inspect diagnostics. If applicable, call the helper against a disposable input. | Revision or content hash, command, status and output. |
| Can the intended client discover this candidate? | Use a fresh session or supported isolated setup. Check the actual discovery root and selected revision. | Client/version, effective package path and discovery observation. Inspecting a link alone establishes link health. |
| Does the skill activate when expected? | Try realistic requests that should match and plausible near misses. Test explicit and implicit paths separately when both are supported. | Whether the target skill loaded or was explicitly selected, alongside relevant client policy. |
| Does the skill improve work? | Compare matched trials with the prior version for revisions or without the skill for new work. | Observable output and state checks, trace where needed, counts and limitations. |

Run client evaluations only when supported and in scope. Use disposable profiles or non-mutating previews where appropriate. Avoid changing real installations as a routine test.

## Design activation and quality cases

For activation, write prompts in the user's words, omit the skill name from implicit tests, and include neighboring intents. Labels should follow the intended behavior. For an explicit-only skill, check the matched ordinary prompt and the supported explicit invocation. Avoid tuning by pasting individual failed prompts into the description. When iterating on triggering with enough examples, reserve unseen paraphrases and near misses to catch overfitting.

For output, start with a small representative set. Include realistic fixtures and clear outcomes such as a rendered file, correct values, recorded execution state, or absence of an unauthorized effect. Prefer deterministic artifact and state checks for exact requirements. Use a short rubric with examples for semantic judgments, and confirm that consequential checks can reject an intentionally bad output.

Hold model, permission scope, inputs, tool access and budget comparable across baseline and candidate. Isolate work directories and prevent baseline sessions from loading the candidate through shared roots. Use fresh trials when testing activation and repeat noisy cases within the agreed budget. Inspect actual traces or artifacts before classifying a failure as routing, procedure, tool availability, fixture or grader error.

## Example scenarios for this skill

| User request | Expected observable behavior |
| --- | --- |
| “Check this skill for stale Next.js instructions and give me findings only.” | Reads the canonical package, checks relevant version sources, and returns actionable findings without file changes. |
| “Update this skill to support the new CLI and keep its existing invocation policy.” | Updates canonical instructions and affected references, checks compatibility, and reports what ran and what could not be verified. |
| “I need an agent profile with a read-only reviewer role.” | Uses agent-authoring guidance for the profile rather than creating a skill package by default. |
| “Review this skill’s trigger. It keeps activating for ordinary app unit tests.” | Separates discovery from the trigger issue, proposes or applies an in-scope change, and uses matching and near-miss prompts for evaluation. |

## Record the result

Use the target repository's conventions. This library supplies case and receipt templates under `templates/` with field definitions in `docs/verification.md`. Bind observations to the candidate revision or content hash, evidence reference, setup and date. Keep raw runs private. Distinguish package checks from client behavior, and a prepared scenario from an executed trial. A missing client, unavailable tools or an unauthorized paid run should appear as a limitation.

## Primary sources checked 2026-12-02

- [Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills)
- [OpenAI skill testing guidance](https://developers.openai.com/plugins/build/skills)
