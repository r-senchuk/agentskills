# Quality checklist

## Package and compatibility

- [ ] The actual validator passes for the canonical candidate. Name and description match scope and the skill's directory.
- [ ] Referenced resources resolve and are loaded at the steps that need them. Package-only files and helper invocations work in the intended layout.
- [ ] Client-specific metadata and dependencies are appropriate for the intended host. Different clients may select or display the same package differently.
- [ ] Repository applicability and required peers reflect real prerequisites. Existing artifacts, aliases and unrelated skills are preserved.

## Procedure and boundaries

- [ ] The entry point states the user's task, required inputs, default procedure, expected delivery and recovery for consequential failures.
- [ ] The procedure adds domain decisions or tradeoffs. Examples reflect actual APIs, inputs or routines and identify applicability.
- [ ] Operations that read private data, write, install, or publish respect the task's authority and the host's available permissions. Tool or content failures have a clear fallback or gap report.
- [ ] Instructions are consistent between the entry point, references and client controls. Implementation changes are within the requested task.

## Evidence

- [ ] Material freshness or compatibility claims cite dated, appropriate sources.
- [ ] Validation distinguishes packaging, client discovery, activation and observed quality. Test an expected failure as well as a success when a consequential check needs confirmation.
- [ ] Claims of uplift name the baseline, matched conditions, actual results and limits. Unrun evaluations remain unknown.
- [ ] Private source examples, prompts, transcripts and raw run records stay out of public packages and evidence.

## Troubleshooting

| Observation | First check |
| --- | --- |
| Skill absent in a new session | Resolved path, effective discovery root, frontmatter errors and target client's loading rules. |
| Skill discovered, missing a matching request | Active revision, invocation mode and the intent category in the description. Reproduce in a fresh session without naming the skill. |
| Skill triggers on a near miss | Name the neighboring task that has a different workflow and test realistic positive and negative variants. |
| Skill activates, output falls short | Inspect the actual output, references loaded, trace and verifier. Fix the specific ambiguity or validation gap. |
| Relative resource fails | Resolve against the including document and check that packaging preserves the file and path. |
