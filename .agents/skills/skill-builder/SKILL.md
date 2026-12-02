---
name: skill-builder
description: Create, review, or update an Agent Skills package with a SKILL.md entry point. Use for skill scope and activation, stale instructions, portable packaging, or skill evaluations. For agent profile design, use the agent-authoring workflow.
argument-hint: "Skill path or domain, create/review/update intent, and target clients."
user-invocable: false
license: MIT
metadata:
  author: "Roman Senchuk"
  version: "1.3.0"
  last-updated: "2026-12-02"
---

# Skill Builder

## When To Use

Build a new reusable skill, review an existing package, or improve its procedure, activation, references, or evaluations. A review request produces findings. Create or edit the canonical source when the user asks for an implementation or update.

## Inputs To Collect First

Identify the canonical package or intended location, work requested, target clients, neighboring skills and one representative user task. Read repository instructions and, for an existing skill, its entry point and supporting files relevant to the change. Find the existing validation workflow and decide what would demonstrate success.

## Procedure

### Step 1 — Establish the skill’s job and baseline

State the recurring task, output, required expertise or tooling, and significant neighboring requests. Improve a matching skill before introducing an overlapping one unless the user asks for a distinct package. Capture the old revision or content hash when comparing behavior. For review findings record the evidence, affected scope, recommended change and verification criterion.

### Step 2 — Gather evidence for the changed decisions

Start with real workflow artifacts, project contracts and known failure cases. Check current specifications, release notes and target-client docs when claims depend on versions, client behavior, or a requested date. Look for comparable packages when overlap or a design choice is uncertain. Use the [research guide](./references/research-queries.md) for primary sources and dated claims. If an authoritative source is unavailable, state the gap and qualify the affected guidance.

### Step 3 — Design and edit the canonical package

For a review, describe the proposed edits without changing the package. For a creation or update, write a recognizable description with concrete user intents and a boundary where adjacent skills may compete. Keep the common workflow in `SKILL.md`, with inputs, a default path, material failure handling and observable completion. Point each conditional step to the reference it needs. Keep existing compatibility and conventions unless a verified change requires an update. Use the [structure reference](./references/skill-structure.md) for portable metadata, client extensions and helper scripts.

In this library, use `.agents/skills/<name>/SKILL.md`, keep aliases intact, and use `python3 scripts/skill_library.py list` for inventory. Update `catalog.json` only when its inventory, applicability, dependencies or recorded evidence change. Reuse the repository’s skill package and evidence templates where applicable.

### Step 4 — Validate the candidate and report evidence

Start with the target repository's structural validator. Here, run `python3 scripts/skill_library.py check`. Resolve errors introduced by the change and assess advisory diagnostics in context. For changes to helpers, exercise the intended entry point with disposable inputs and representative failure cases.

For material activation or procedure changes, define checks for discovery, activation, and output quality as applicable. Run the relevant checks when the client, fixtures and authority allow it. Compare quality against the prior skill or a no-skill baseline when claiming an improvement. Use the [evaluation guide](./references/evaluation.md) for test design, baseline isolation and reporting. Keep any unrun checks explicit. Finish with the [quality checklist](./references/quality-checklist.md).

## Completion Checks

- Scope and behavior are supported by the relevant user intent, repository convention and source evidence.
- The package has a clear default procedure, necessary references and appropriate authority boundaries.
- The reported results identify the actual candidate, checks run, findings and coverage gaps.

## References

- [Package structure and client extensions](./references/skill-structure.md)
- [Research and source review](./references/research-queries.md)
- [Evaluation design and examples](./references/evaluation.md)
- [Quality checklist](./references/quality-checklist.md)
