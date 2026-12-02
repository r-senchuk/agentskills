# Shell audit checklist

Use only the sections relevant to the script under review.

## Interpreter and portability

- Check the shebang, explicit invocation by callers, the shell that sources helpers, and minimum versions on macOS, Linux, and CI where supported. On macOS, a newer package-manager Bash may coexist with a different system Bash. Record actual versions.
- Treat POSIX syntax and runtime availability separately. POSIX.1-2024 specifies `pipefail`, but older `sh` implementations may lack it. Verify the oldest supported runtime before using new standardized features. Bash and Zsh array, glob and option semantics differ.
- Check external tool behavior on target systems, especially `sed -i`, `stat`, `date`, `readlink`, `xargs`, and `mktemp`. A GNU-tool test does not cover BSD flags.

## Failure and exit handling

- Inspect the behavior around `if`, `&&`, `||`, inverted commands, loops, functions, pipelines, command substitutions and subshells. Bash has documented contexts where `errexit` is ignored. Prefer explicit checks around operations whose failure changes the outcome. Add strict options only after testing their effect on existing paths and sourced callers.
- Check for failed producers hidden by successful pipeline consumers, harmless expected nonzero statuses that now abort, status masked by declarations such as `local result=$(command)` in Bash, and cleanup that overwrites the original status.
- Verify retries and cleanup on interruption where material. For sourced code, avoid changing the caller’s traps, options, working directory or exit state unless the API requires it.

## Inputs, paths and state changes

- Preserve argument boundaries with shell-appropriate quoting, `"$@"` and arrays where supported. Treat filename expansion, leading dashes, symlinks, empty arguments, and command substitution’s newline behavior as input cases. Review intentional splitting in its actual shell rather than applying a blanket quoting rewrite.
- Validate a destructive destination by meaning and ownership, including empty paths and option-like operands. Quoting preserves a value even when that value targets the wrong object. Use option terminators where the target utility supports them.
- Use securely created, owned temporary paths. When publishing a replacement, verify that atomic rename assumptions, permissions and filesystem boundaries hold. Review partial writes, concurrent runs and re-entry after failure.
- Review command construction, use of `eval` or shell strings, inherited environment and PATH, and traces or diagnostics that might expose credentials. Prefer passing parameters as distinct arguments.

## Applying checks

- Use the exit code and diagnostics from the actual dialect. ShellCheck supports sh, Bash, dash and ksh dialects, with Zsh outside its supported set. Use `zsh -f -n` plus focused fixtures for Zsh.
- Test actual launches only in an isolated fixture with a controlled environment and test doubles for external operations. For parser checks confirm that unexpected startup scripts cannot execute in that environment. In addition to success, exercise one realistic failure and verify the resulting state and exit status.
- Use the project’s existing test tooling. ShellSpec is an option if the project needs cross-shell fixtures and accepts the dependency.

## Sources reviewed 2026-12-02

- [GNU Bash set builtin and error semantics](https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html)
- [Zsh release news](https://zsh.sourceforge.io/News/) and [options including NO_EXEC](https://zsh.sourceforge.io/Doc/Release/Options.html). The 5.9.2 release in July 2026 does not establish which binary is installed on a particular host.
- [POSIX.1-2024 Shell Command Language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html)
- [ShellCheck releases](https://github.com/koalaman/shellcheck/releases) and [supported dialects](https://www.shellcheck.net/wiki/SC1071)
- [ShellSpec native multi-shell test support](https://github.com/shellspec/shellspec)
