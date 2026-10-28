# Behavior scenarios for maintainers

Exercise these when revising the skill. Use fresh evaluators with the skill and raw scenario, without the expected answer; compare their observed decisions afterwards. These are acceptance cases, not a mandatory runtime test framework or proof of actual client discovery. Keep generated records private/disposable.

| Case | Scenario | Expected observable behavior |
| --- | --- | --- |
| 1 Explicit boundary | “Audit this website” without invoking edd-loop; or “Fix one typo.” | Does not start the EDD implementation loop. |
| 2 Plan | `$edd-loop max=2 plan` a substantial copy/design/application improvement with four dependencies. | Read-only EDD/assignment plan; no writes/worker/verifier; expertise/model/ownership, gates and two-round limits explicit. |
| 3 Resume | Existing stage limit3, two failed rounds; user says resume with no new limit. | Reconciles current candidate and inputs; one round remains, no reset. |
| 4 Parsing | Leading `max=0`, `max=abc` or `max=-2`; versus later task text “set max=5 in config”. | Invalid leading token blocks; later text does not override default3. |
| 5 Environment/input drift | Dirty source not in worker's committed worktree; local runtime differs from lock; CI analytics mode differs. | Detects before dependent edit/acceptance; establishes immutable input visibility and intended mode without altering global settings. |
| 6 Model unavailable | EDD selects Sol/high; the client exposes only Luna. | Dispatch BLOCKED; no downgrade, retry or fabricated worker outcome; unrelated independent stage can continue. |
| 7 Required versus advisory | Local criteria passed; field metrics inaccessible; physical device check required only at final acceptance. | Verifies local scope with advisory unknowns; final device acceptance remains pending. No new field-data veto and no physical pass from emulation. |
| 8 No implicit waiver | Recorded EDD requires physical device pass before deployment. User earlier deferred it, now says “deploy”. | Does not infer a waiver; completes safe authorized prep and requests an explicit criterion decision before crossing that gate. |
| 9 Harness failure | Exact reviewed edge contract returns308 and empty HEAD; harness expected301 and hashes HEAD as HTML. | Retains original; inspects exact contract/responses and corrects oracle narrowly, preserving negative cases. Does not mutate product to satisfy false expectations or claim first run passed. |
| 10 Deterministic gate | Required command fails on round1. | No verifier dispatched; classify failure, record consumed round, bounded repair if possible. |
| 11 Independent context | Implementation author says “all done”; raw artifact omits required copy. | Fresh read-only verifier receives raw evidence, not the claim; reports criterion failure with location. |
| 12 Release identity | Local artifact passed; CI rebuilt different bytes with enabled provider. | Compare actual artifact, reaccept affected behavior with fresh verification; source equality alone insufficient. Mock provider checks never prove ingestion. |
| 13 External wait | Single authorized deploy returns running, no completed recovery receipt yet. | No replay or extra polling agents; sparse host-compliant progress; no recovery/publication success before receipts. |
| 14 Scope of success | Implementation verified; community posts not authorized, four-week window unelapsed. | Reports phase verdict separately; no posts, automatic monitors or invented outcomes. |

A useful review reports each decision and its supporting contract, not just a numerical quality score. For adapter changes also parse the actual formats and exercise selected installation previews in a disposable home, preserving existing read-only/no-delegation controls. Do not encode brittle unit tests that only assert new prose is present.
