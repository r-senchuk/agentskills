---
name: shell-script-audit
description: Audit or harden existing Bash, Zsh, and POSIX sh scripts for portability, failure handling, quoting, and safe file operations. Use for code review or targeted fixes to shell scripts. Excludes new script authoring and shell profile customization.
argument-hint: "Script paths, target shells/platforms, review or fix scope."
user-invocable: false
---

# Shell Script Audit

## When To Use

Review existing scripts, sourced helpers, or shell snippets used by CI. Apply targeted repairs when the user requests changes. Keep review-only work read-only.

## Inputs To Collect First

Identify paths and entry points, invocation and sourced files, target interpreter/version, host tools and platforms, expected exit statuses, and permitted side effects. Read callers and CI configuration when they choose the shell. A file named `.sh` can still be invoked as Bash or sourced by Zsh. When the contract is ambiguous, record what was checked and which portability claims remain open.

## Procedure

### Step 1 — Establish the baseline

Read the changed scripts and relevant callers before execution. Separate sourceable helpers from executables. Select syntax checks for each supported interpreter and run from the project’s intended working directory. Examples for ordinary standalone files:

| Target | Syntax check | Lint |
| --- | --- | --- |
| Bash | `env -u BASH_ENV bash --noprofile --norc -n script.bash` | `shellcheck --shell=bash script.bash` |
| Zsh | `zsh -f -n script.zsh` | Manual Zsh review or project-native tooling. ShellCheck does not support Zsh. |
| POSIX sh | `sh -n script.sh` with the actual deployment implementation | `shellcheck --shell=sh script.sh` |

Treat paths above as placeholders. Inspect helpers separately with their caller’s dialect. Use an isolated environment for untrusted scripts, startup files, or linter configuration. When ShellCheck is present, retain diagnostics and exit status. Report unsupported dialects, absent tools and parser-only coverage explicitly.

### Step 2 — Inspect behavior and failure paths

Trace how arguments and paths are built, which commands can fail, and what happens after partial work. Use the [review checklist](./references/shell-audit-checklist.md) for conditional error handling, dialect-specific expansion, BSD/GNU differences, cleanup, and side effects. Reproduce relevant failures using fixtures with spaces, empty or dash-prefixed arguments, missing tools, failed pipeline stages, and repeated invocation. Choose cases that match the script’s role.

### Step 3 — Report findings or repair within scope

Report each issue with severity, file and line, affected caller or input, observed or reasoned behavior, and a targeted fix. Prioritize data loss, incorrect success status, and unintended external changes. When fixes are in scope, preserve documented CLI and exit semantics and keep portability changes within the supported runtime matrix.

### Step 4 — Recheck the same contracts

Rerun the same interpreter and linter checks for changed scripts. Use disposable fixtures, stub external effects, and assert stdout/stderr, exit status, and resulting files as appropriate. For sourced code, use a small harness that sources it through its normal calling pattern. Verify the meaning of any `--dry-run` flag in source before relying on it. If a target runtime, real service, or platform remains unavailable, identify the exact gap.

## Completion Checks

- Interpreter, minimum version when known, platforms, and invocation mode are recorded.
- Findings tie to a concrete failure or a clearly labeled source-review inference.
- Repairs preserve expected successful and failing behavior, with checks run in the correct dialect.
- The report includes commands, results, and remaining gaps. Static checks establish syntax and lint coverage.

## References

- [Review checklist and authoritative manuals](./references/shell-audit-checklist.md)
