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

To record client discovery and activation evidence, use native workspace discovery or an isolated installation, open a fresh session, and record the client version, skill path, revision, and observed entries. Test implicit activation with a representative request and a near miss, or verify both implicit exclusion and explicit selection for an explicit-only skill. Compare output quality separately if the change makes an uplift claim. Keep raw prompts and transcripts in the private run area.

For EDD, keep the Codex sandbox probe, actual verifier result, native Antigravity discovery, and supervised `agy` results as separate observations. See the [Codex verification](../.agents/skills/edd-loop/references/codex-verification.md) and [Antigravity qualification](../.agents/skills/edd-loop/references/antigravity-qualification.md) procedures. Use `migration-preview` before a link migration and prove discovery without a duplicate before removing it.

## EDD qualification results

The standalone Codex launcher passed the native read-and-denied-write fixture. Codex CLI 0.178.0 reported the read-only sandbox, approval policy `never`, and GPT-6.2 Sol with medium reasoning. Three live synthetic packets exercised verdict handling:

| Packet | Observed verdict | Exit status |
| --- | --- | --- |
| Exact required stdout and successful runner record | `VERIFIED` with the matching stdout | 0 |
| Runner record absent for the required criterion | `BLOCKED` with the evidence gap | 2 |
| Runner succeeded but stdout differed, with a repair round available | `INCOMPLETE` with the mismatch and repair scope | 1 |

These observations apply to the standalone inline-evidence launcher and these fixtures. The failing-check packet was a verdict test. Production dispatch still follows the required deterministic gate. Launcher SHA-256 `026bbf72e2de5e95edf6c234ac01b6dc2716200778a98013ebcaf882e3be5070`. Contract SHA-256 `763fd4170cb3cedccec9cb3af0b2812cd667ecfc893e264771070d28abdb0f88`.

Supervised `agy` 1.5.31 with Vibe Supervisor 2.2.3 failed strict preparation. The allowed control read ended without a tool response, so the hook denial and stream attribution checks could not pass. Hosted review remains blocked by preparation. Candidate SHA-256 `b316c18a413abf1224bc2fa70b8a96adb62d76a3014ff1bdb755655b4155dc20`. Preparation report SHA-256 `abf3e831567f870fddc3500b66dc6894e4594aa45936f83f0579f4910cdf82a4`.
