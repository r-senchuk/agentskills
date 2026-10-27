# Repository maintenance

The repository's public local entrypoint is `python3 scripts/skill_library.py [--repo PATH] [--json] COMMAND`. Global options precede the command. The CLI is local-only: it does not use the network or execute skill procedures. For a fresh Python environment, use Python 3.11+ and install the pinned maintenance dependency in a virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-maintenance.txt
```

## Routine review

```bash
python3 scripts/skill_library.py list
python3 scripts/skill_library.py check
python3 scripts/skill_library.py doctor
```

`list` discovers canonical skill directories and reads names and descriptions from their `SKILL.md` files. `check` validates repository structure and reports diagnostics. `doctor` inspects known discovery and installation links. Use `--json` for structured output and `--repo PATH` to inspect a different checkout.

Before declaring a maintenance implementation complete, follow [accepting maintenance changes](verification.md#accepting-maintenance-changes): passing the existing suite is followed by a focused review of the changed command's selection, dependency, or format boundaries.

## Install selected skills

Read [client support](client-support.md), then preview the exact selection:

```bash
python3 scripts/skill_library.py install shell-script-audit
```

For skills, the command previews the shared-root installation plan; `--apply` performs the reviewed operation:

```bash
python3 scripts/skill_library.py install shell-script-audit --apply
```

Agent files require a paired client and agent selection, for example:

```bash
python3 scripts/skill_library.py install nextjs-ssg nextjs-intl nextjs-tailwind-seo typescript-7 --client codex --agent nexter
python3 scripts/skill_library.py install nextjs-ssg nextjs-intl nextjs-tailwind-seo typescript-7 --client codex --agent nexter --apply
```

Previewing is read-only, including when target parent directories do not exist. The planner includes required peers, excludes optional companions, and reports conflicts. Apply refuses a plan containing conflicts and does not replace or delete target files. Re-running a successful install of the same canonical source is idempotent.

Do not use historical broad `--force` bootstrap instructions. To identify links from older layouts, run `python3 scripts/skill_library.py migration-preview`; inspection is read-only and proposes actions without unlinking anything.

## Catalog and privacy

`catalog.json` must have one entry for each discovered skill and no others. Skill names and descriptions are read from `SKILL.md`. Use `required_peers` only for functional prerequisites; use `optional_companions` for related workflows. Set applicability to `project-bound` when a skill's procedure applies to a specific project class or framework, and explain the boundary in `notes`.

The four verification evidence fields are `packaging`, `discovery`, `source_review`, and `behavior`. Each is `null` until revision-bound evidence exists. A recorded item includes the reviewed revision, status, date, and reference. Do not infer verified behavior from formatting, inventory, or structural checks.

Private run records belong outside the repository, by default under `~/.local/share/agentskills/runs` (or `AGENTSKILLS_RUN_HOME`). Do not put prompts, transcripts, analytics, or other private runtime records in the public catalog. See [verification](verification.md) and the [record templates](../templates/).

## Scope boundaries

Keep the three compatibility aliases intact. Do not edit generated Cursor/Codex artifacts by hand. Retired-client files may remain when existing links depend on them, but they are not active install or authoring targets. Do not modify external Learn content as part of repository maintenance.
