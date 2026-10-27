"""Read-only validation for the canonical skill library."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

import yaml


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def _construct_mapping(loader: _UniqueKeySafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    loader.flatten_mapping(node)
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in result
        except TypeError as exc:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark,
                "found an unhashable key", key_node.start_mark,
            ) from exc
        if duplicate:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark,
                f"duplicate key {key!r}", key_node.start_mark,
            )
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


_UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)


def read_skill(path: Path) -> dict[str, Any]:
    """Read a SKILL.md frontmatter mapping and return it with the body."""
    path = Path(path)
    try:
        with path.open("r", encoding="utf-8", newline="") as stream:
            text = stream.read()
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"cannot read skill file: {exc}") from exc
    # splitlines handles LF and CRLF while preserving the required delimiter line.
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        raise ValueError("frontmatter must begin with --- on the first line")
    closing = next(
        (i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"),
        None,
    )
    if closing is None:
        raise ValueError("frontmatter has no closing --- delimiter")
    source = "".join(lines[1:closing])
    try:
        metadata = yaml.load(source, Loader=_UniqueKeySafeLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid YAML frontmatter: {exc}") from exc
    if not isinstance(metadata, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return {**metadata, "body": "".join(lines[closing + 1:])}


_SAFE_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_HASH = re.compile(r"(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})\Z")
_SHA256 = re.compile(r"sha256:[0-9a-fA-F]{64}\Z")
_REFERENCE_KEYS = ("packaging", "discovery", "source_review", "behavior")
_KNOWN_FIELDS = {
    "name", "description", "compatibility", "metadata", "license", "allowed-tools",
    "argument-hint", "user-invocable", "disable-model-invocation", "paths", "icon", "color",
}
_EXPECTED_HEADINGS = (
    "when to use", "inputs to collect first", "procedure", "completion checks", "references",
)
_LINK_RE = re.compile(r"!?\[[^\]]*\]\((<[^>]*>|(?:\([^()]*\)|[^\s)])*)(?:\s+['\"].*?['\"])?\)")


def _diagnostic(category: str, severity: str, code: str, path: Path | str, message: str) -> dict:
    return {"category": category, "severity": severity, "code": code,
            "path": str(path), "message": message}


def _is_safe_name(value: Any) -> bool:
    return isinstance(value, str) and len(value) <= 64 and _SAFE_NAME.fullmatch(value) is not None


def _visible_markdown(text: str) -> str:
    """Mask fenced code so link and heading scanners ignore its contents."""
    output: list[str] = []
    fence_char: str | None = None
    fence_size = 0
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if fence_char is None:
            if match:
                marker = match.group(1)
                fence_char, fence_size = marker[0], len(marker)
                output.append("")
            else:
                output.append(line)
        elif match and match.group(1)[0] == fence_char and len(match.group(1)) >= fence_size:
            fence_char = None
            fence_size = 0
            output.append("")
        else:
            output.append("")
    inline_safe: list[str] = []
    for line in output:
        inline_safe.append(re.sub(r"(?<!`)`+[^`]*`+(?!`)", "", line))
    return "\n".join(inline_safe)


def _markdown_targets(visible: str) -> list[str]:
    """Collect inline and full/collapsed/shortcut reference destinations."""
    def label(value: str) -> str:
        return re.sub(r'\s+', ' ', value.strip()).casefold()

    definitions = {}
    definition_pattern = re.compile(
        r'^ {0,3}\[([^\]\n]+)\]:[ \t]*(?:\n[ \t]*)?(<[^>\n]*>|[^\s]+)', re.M)
    for match in definition_pattern.finditer(visible):
        definitions.setdefault(label(match.group(1)), match.group(2))
    targets = [match.group(1) for match in _LINK_RE.finditer(visible)]
    reference_pattern = re.compile(
        r'!?\[([^\]\n]+)\](?:[ \t]*(?:\n[ \t]*)?\[([^\]\n]*)\])?')
    for match in reference_pattern.finditer(visible):
        # Definition labels and explicit inline links are not shortcut links.
        if visible[match.end():].startswith((':', '(')):
            continue
        identifier = match.group(2) or match.group(1)
        target = definitions.get(label(identifier))
        if target is not None:
            targets.append(target)
    return list(dict.fromkeys(targets))


def _validate_markdown(skill_dir: Path, skill_name: str, diagnostics: list[dict]) -> None:
    markdown_files = sorted(p for p in skill_dir.rglob("*.md") if p.is_file())
    heading_positions: list[int] = []
    for document in markdown_files:
        try:
            original = document.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            diagnostics.append(_diagnostic("standard", "error", "markdown-unreadable", document,
                                            f"cannot read Markdown resource: {exc}"))
            continue
        visible = _visible_markdown(original)
        if document.name == "SKILL.md":
            if len(original.splitlines()) >= 500:
                diagnostics.append(_diagnostic("style", "warning", "skill-too-long", document,
                                                "entrypoint has 500 or more lines"))
            for index, line in enumerate(visible.splitlines()):
                heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
                if heading:
                    title = re.sub(r"\s+", " ", heading.group(1)).strip().lower()
                    if title in _EXPECTED_HEADINGS:
                        heading_positions.append(_EXPECTED_HEADINGS.index(title))
        for target in _markdown_targets(visible):
            if target.startswith("<") and target.endswith(">"): target = target[1:-1]
            target = target.strip()
            try:
                parsed = urlsplit(target)
            except ValueError as exc:
                diagnostics.append(_diagnostic("standard", "error", "invalid-reference", document,
                                                f"malformed Markdown link target {target!r}: {exc}"))
                continue
            if parsed.scheme.lower() in {"http", "https", "mailto"} or target.startswith("#"):
                continue
            if parsed.scheme:
                if parsed.scheme.lower() == "file":
                    diagnostics.append(_diagnostic("style", "warning", "absolute-reference", document,
                                                    f"nonportable file reference: {target}"))
                continue
            local = unquote(parsed.path)
            if not local:
                continue
            if local.startswith(("~/", "$HOME/", "${HOME}/")) or re.match(r"^[A-Za-z]:[\\/]", local):
                diagnostics.append(_diagnostic("style", "warning", "absolute-reference", document,
                                                f"absolute personal or machine-specific reference is not portable: {target}"))
                continue
            if ".agents/skills/" in local.replace("\\", "/"):
                diagnostics.append(_diagnostic("style", "warning", "cwd-skill-reference", document,
                                                f"reference relies on the current working directory: {target}"))
            candidate = Path(local)
            if candidate.is_absolute():
                diagnostics.append(_diagnostic("style", "warning", "absolute-reference", document,
                                                f"absolute local reference is not portable: {target}"))
                continue
            resolved = (document.parent / candidate).resolve(strict=False)
            try:
                resolved.relative_to(skill_dir.resolve())
            except ValueError:
                diagnostics.append(_diagnostic("style", "warning", "package-escape-reference", document,
                                                f"reference leaves this skill package: {target}"))
                continue
            if not resolved.exists():
                diagnostics.append(_diagnostic("standard", "error", "missing-reference", document,
                                                f"linked local file does not exist: {target}"))
    if not heading_positions or heading_positions != sorted(heading_positions) or len(set(heading_positions)) != len(heading_positions) or len(set(heading_positions)) != len(_EXPECTED_HEADINGS):
        diagnostics.append(_diagnostic("style", "warning", "heading-convention", skill_dir / "SKILL.md",
                                        "recommended headings are missing or out of order"))


def _validate_metadata(path: Path, folder_name: str, metadata: dict, diagnostics: list[dict]) -> None:
    name = metadata.get("name")
    if not _is_safe_name(name):
        diagnostics.append(_diagnostic("standard", "error", "invalid-name", path,
                                        "name must be 1-64 lowercase ASCII letters or digits separated by single hyphens"))
    elif name != folder_name:
        diagnostics.append(_diagnostic("standard", "error", "name-folder-mismatch", path,
                                        f"frontmatter name {name!r} does not match folder {folder_name!r}"))
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        diagnostics.append(_diagnostic("standard", "error", "invalid-description", path,
                                        "description must be a nonempty string of at most 1024 characters"))
    elif len(description) > 500:
        diagnostics.append(_diagnostic("style", "warning", "long-description", path,
                                        f"description is {len(description)} characters; consider shortening it"))
    for field, limit in (("compatibility", 500), ("license", None), ("allowed-tools", None), ("argument-hint", None), ("icon", None), ("color", None)):
        if field in metadata and (not isinstance(metadata[field], str) or (limit is not None and len(metadata[field]) > limit)):
            diagnostics.append(_diagnostic("standard", "error", "invalid-field-type", path,
                                            f"{field} must be a string" + (f" of at most {limit} characters" if limit else "")))
    if "metadata" in metadata and (not isinstance(metadata["metadata"], dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in metadata["metadata"].items())):
        diagnostics.append(_diagnostic("standard", "error", "invalid-metadata", path,
                                        "metadata must be a mapping of strings to strings"))
    for field in ("user-invocable", "disable-model-invocation"):
        if field in metadata and not isinstance(metadata[field], bool):
            diagnostics.append(_diagnostic("standard", "error", "invalid-field-type", path,
                                            f"{field} must be a boolean"))
    if "paths" in metadata and not (isinstance(metadata["paths"], str) or (isinstance(metadata["paths"], list) and all(isinstance(v, str) for v in metadata["paths"]))):
        diagnostics.append(_diagnostic("standard", "error", "invalid-field-type", path,
                                        "paths must be a string or a list of strings"))
    if metadata.get("user-invocable") is False and metadata.get("disable-model-invocation") is True:
        diagnostics.append(_diagnostic("client", "warning", "invocation-flags", path,
                                        "user-invocable: false with disable-model-invocation: true has client-specific behavior"))
    for key in metadata:
        if not isinstance(key, str):
            diagnostics.append(_diagnostic("standard", "error", "invalid-field-name", path,
                                            f"frontmatter field names must be strings: {key!r}"))
        elif key not in _KNOWN_FIELDS and key != "body":
            diagnostics.append(_diagnostic("client", "warning", "unknown-extension", path,
                                            f"unknown frontmatter extension {key!r} may not be portable"))


def _validate_agents_yaml(skill_dir: Path, diagnostics: list[dict]) -> None:
    path = skill_dir / "agents" / "openai.yaml"
    if not path.exists():
        return
    try:
        value = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeySafeLoader)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        diagnostics.append(_diagnostic("client", "error", "invalid-agent-config", path,
                                        f"cannot parse agents/openai.yaml: {exc}"))
        return
    if not isinstance(value, dict):
        diagnostics.append(_diagnostic("client", "error", "invalid-agent-config", path,
                                        "agents/openai.yaml must be a mapping"))
        return
    policy = value.get("policy")
    if "policy" in value and not isinstance(policy, dict):
        diagnostics.append(_diagnostic("client", "error", "invalid-agent-config", path,
                                        "policy must be a mapping when present"))
    elif isinstance(policy, dict) and "allow_implicit_invocation" in policy and not isinstance(policy["allow_implicit_invocation"], bool):
        diagnostics.append(_diagnostic("client", "error", "invalid-agent-config", path,
                                        "policy.allow_implicit_invocation must be a boolean"))


def _validate_catalog(repo: Path, discovered: set[str], diagnostics: list[dict]) -> dict[str, Any] | None:
    path = repo / "catalog.json"
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        diagnostics.append(_diagnostic("catalog", "error", "invalid-catalog", path,
                                        f"cannot read catalog JSON: {exc}"))
        return None
    if (not isinstance(catalog, dict) or type(catalog.get("schema_version")) is not int
            or catalog.get("schema_version") != 1 or not isinstance(catalog.get("skills"), dict)):
        diagnostics.append(_diagnostic("catalog", "error", "invalid-catalog-shape", path,
                                        "catalog must contain schema_version: 1 and a skills mapping"))
        return None
    entries = catalog["skills"]
    for name in sorted(discovered - set(entries)):
        diagnostics.append(_diagnostic("catalog", "error", "catalog-missing-skill", path,
                                        f"catalog has no entry for discovered skill {name!r}"))
    for name in sorted(set(entries) - discovered):
        diagnostics.append(_diagnostic("catalog", "error", "catalog-unknown-skill", path,
                                        f"catalog entry {name!r} has no canonical skill directory"))
    required_graph: dict[str, list[str]] = {}
    for name, entry in entries.items():
        if not _is_safe_name(name):
            diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-name", path,
                                            f"unsafe catalog skill name {name!r}"))
        if not isinstance(entry, dict):
            diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-entry", path,
                                            f"entry for {name!r} must be a mapping"))
            continue
        applicability = entry.get("applicability")
        if (not isinstance(applicability, dict)
                or not isinstance(applicability.get("scope"), str)
                or applicability.get("scope") not in {"general", "project-bound"}
                or not isinstance(applicability.get("notes"), str)
                or not applicability.get("notes", "").strip()):
            diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-applicability", path,
                                            f"{name!r} applicability needs an allowed scope and nonempty notes"))
        for field in ("required_peers", "optional_companions"):
            peers = entry.get(field)
            if not isinstance(peers, list) or any(not _is_safe_name(peer) for peer in peers):
                diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-peers", path,
                                                f"{name!r} {field} must be a list of safe skill names"))
                peers = []
            if len(set(peers)) != len(peers):
                diagnostics.append(_diagnostic("catalog", "error", "catalog-duplicate-peer", path,
                                                f"{name!r} {field} contains duplicates"))
            for peer in peers:
                if peer == name:
                    diagnostics.append(_diagnostic("catalog", "error", "catalog-self-peer", path,
                                                    f"{name!r} refers to itself in {field}"))
                elif peer not in entries:
                    diagnostics.append(_diagnostic("catalog", "error", "catalog-unknown-peer", path,
                                                    f"{name!r} refers to unknown skill {peer!r} in {field}"))
            if field == "required_peers":
                required_graph[name] = peers
        verification = entry.get("verification")
        if not isinstance(verification, dict):
            diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-verification", path,
                                            f"{name!r} verification must be a mapping"))
            continue
        for key in _REFERENCE_KEYS:
            if key not in verification:
                diagnostics.append(_diagnostic("catalog", "error", "catalog-missing-evidence", path,
                                                f"{name!r} verification is missing {key!r}"))
                continue
            evidence = verification[key]
            if evidence is None:
                continue
            valid = isinstance(evidence, dict)
            if valid:
                revision = evidence.get("revision")
                status = evidence.get("status")
                reference = evidence.get("reference")
                recorded_date = evidence.get("date")
                try:
                    date_ok = isinstance(recorded_date, str) and date.fromisoformat(recorded_date).isoformat() == recorded_date
                except ValueError:
                    date_ok = False
                valid = ((isinstance(revision, str) and (_HASH.fullmatch(revision) or _SHA256.fullmatch(revision)))
                         and isinstance(status, str) and status in {"passed", "failed", "unverified"}
                         and date_ok and isinstance(reference, str) and bool(reference.strip()))
            if not valid:
                diagnostics.append(_diagnostic("catalog", "error", "catalog-invalid-evidence", path,
                                                f"{name!r} verification evidence {key!r} has invalid fields"))
    visiting: set[str] = set()
    visited: set[str] = set()
    cyclic: set[str] = set()
    def visit(node: str, chain: list[str]) -> None:
        if node in visiting:
            cyclic.update(chain[chain.index(node):])
            return
        if node in visited:
            return
        visiting.add(node)
        for peer in required_graph.get(node, []):
            if peer in required_graph:
                visit(peer, chain + [peer])
        visiting.remove(node)
        visited.add(node)
    for name in required_graph:
        visit(name, [name])
    for name in sorted(cyclic):
        diagnostics.append(_diagnostic("catalog", "error", "catalog-required-cycle", path,
                                        f"required peer graph contains a cycle involving {name!r}"))
    return catalog


def validate_repository(repo: Path, names: list[str] | None = None) -> list[dict]:
    """Validate catalog inventory and requested skills without modifying files."""
    repo = Path(repo).resolve()
    diagnostics: list[dict] = []
    skills_root = repo / ".agents" / "skills"
    try:
        directories = sorted(p for p in skills_root.iterdir() if p.is_dir())
    except OSError as exc:
        directories = []
        diagnostics.append(_diagnostic("standard", "error", "skills-directory-unreadable", skills_root,
                                        f"cannot inspect canonical skills directory: {exc}"))
    discovered = {p.name for p in directories if (p / "SKILL.md").is_file()}
    for directory in directories:
        if directory.name not in discovered:
            diagnostics.append(_diagnostic("style", "warning", "non-skill-directory", directory,
                                            "directory has no SKILL.md and is not part of the skill inventory"))
    catalog = _validate_catalog(repo, discovered, diagnostics)
    selected = set(names) if names is not None else discovered
    for requested in sorted(selected - discovered):
        diagnostics.append(_diagnostic("standard", "error", "unknown-skill", skills_root / requested,
                                        f"requested skill {requested!r} was not found"))
    for name in sorted(selected & discovered):
        entrypoint = skills_root / name / "SKILL.md"
        if not entrypoint.is_file():
            continue
        try:
            metadata = read_skill(entrypoint)
        except ValueError as exc:
            diagnostics.append(_diagnostic("standard", "error", "invalid-frontmatter", entrypoint, str(exc)))
            continue
        _validate_metadata(entrypoint, name, metadata, diagnostics)
        _validate_agents_yaml(entrypoint.parent, diagnostics)
        _validate_markdown(entrypoint.parent, name, diagnostics)
    return diagnostics
