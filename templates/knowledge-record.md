---
record_id: "{{stable-id}}"
owner_skill: "{{canonical-skill-name}}"
record_type: "{{decision|constraint|source-note|procedure-note}}"
status: "{{provisional|active|disputed|superseded}}"
evidence_category: "{{official-requirement|official-recommendation|empirical|hypothesis}}"
applicability:
  scope: "{{general|project-bound}}"
  boundary: "{{projects, versions, or conditions where this applies}}"
evidence:
  revision: "{{full Git hash or sha256:...}}"
  source_review: null
  behavior: null
  source_date: null
  observed_on: "{{YYYY-MM-DD}}"
  verified_on: null
limitations:
  - "{{known uncertainty or untested condition}}"
replacement:
  record_id: null
  reason: null
provenance:
  reference: "{{source path or URL}}"
---

## Claim

Write one bounded claim or reusable knowledge item.

## Context

Explain why this is relevant to the owning skill and the conditions under which it should be applied.

## Evidence notes

Summarize what the cited evidence supports. Keep behavior claims separate from source review and structural checks. Do not include private prompts, transcripts, or analytics.

A source check that fails or cannot be completed must not advance `verified_on`. Keep source publication dates, observation dates, and the date a claim was actually verified as separate facts.
