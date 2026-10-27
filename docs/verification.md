# Verification and evidence

Install the pinned dependency first as shown in [maintenance](maintenance.md). Run local checks and the repository's offline unit suite from the repository root:

```bash
python3 scripts/skill_library.py check
python3 -m unittest discover -s tests -v
```

The CLI can verify metadata, catalog consistency, references, client artifact freshness, and other declared structural rules. `doctor` can inspect local discovery and installation links. A successful local check or unit suite does not show that a skill is useful, safe in a target workflow, or behaviorally effective in a client.

## Accepting maintenance changes

For changes to the CLI, validators, installer, or adapters, review the changed behavior against its requirements after the existing suite passes. Use temporary fixtures and the public command where the requirement concerns CLI behavior:

1. **Selection boundaries:** exercise the selected operation with an unrelated artifact missing or malformed. It should still succeed when that artifact is outside its required dependencies; a broken selected artifact must still fail.
2. **Installation state:** exercise a diagnostic with a required peer absent in a temporary home, then present. Confirm it reports the missing dependency and clears the finding after recovery. Do not repair real installations during acceptance.
3. **Format coverage:** exercise the syntax forms the validator claims to support, including valid and invalid examples. An inline Markdown link check does not establish coverage of reference-style links.

Check actual exit status, structured diagnostics, and filesystem effects against the requirement; a passing reporter label is insufficient. Add a focused regression for each reproduced defect and verify a compatible case still passes. Record discovered gaps even when the existing suite is green. Apply only the cases relevant to the changed behavior; a documentation-only correction does not require new implementation tests or hosted evaluations.

Keep earlier receipts tied to their original candidate. When review repairs change the candidate, record new checks and revision or content hashes in the existing private evidence location rather than treating the old passing receipt as evidence for the repaired version.

## Evidence categories

The catalog reserves four independent evidence fields for each skill:

- **Packaging** — whether the skill's package and required files are present and structurally sound.
- **Discovery** — whether the selected client discovers the skill from the intended root.
- **Source review** — whether a specific revision was reviewed against the relevant source or specification.
- **Behavior** — whether a specific revision was exercised in an identified workflow and produced acceptable results.

All fields are currently `null` unless evidence has been collected and linked. `null` means unknown. A non-null record contains a full Git revision or content hash, `passed`, `failed`, or `unverified` status, date, and reference. Scope every claim to its evidence; do not claim freshness, coverage, or general usefulness without supporting records.

## Recording a review

Use [the finding template](../templates/review-finding.json) to capture an individual issue and its evidence. Use [the evaluation case](../templates/eval-case.json) to define bounded behavior checks, then [the receipt](../templates/eval-receipt.json) to record the tested revision, environment, result, and limitations. Keep private prompts and transcripts in the private runtime area; reference only sanitized structural evidence in shared records.

## Upstream checks

Upstream repository validation is separate from these local checks. The upstream contribution guide and branch may change; recheck the current contribution and validation instructions in that repository at submission time. The target branch was verified as `main` on 2026-10-27, but that observation is not a guarantee of the current branch. Do not report an upstream check unless it was actually run against the proposed package and revision.

## Manual Codex discovery check

Codex client discovery has not been manually exercised for this library. To record future discovery evidence, install a selected skill into a temporary home, open a fresh Codex session, ask for a task that clearly matches the skill, and record the client version, selected skill, tested revision, observable result, and limitations. Keep private prompt and transcript data in the private run area; do not represent this manual procedure as completed evidence.
