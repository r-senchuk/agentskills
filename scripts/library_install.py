"""Preview-first, non-destructive installers for the canonical skill library."""

from __future__ import annotations

import os
import json
import re
import stat
from pathlib import Path
from typing import Any, Iterable


_SAFE_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_CLIENTS = {"codex", "cursor", "opencode"}
_AGENT_SOURCES = {
    "codex": (".codex/agents", ".toml"),
    "cursor": (".cursor/agents", ".md"),
    "opencode": (".opencode/agents", ".md"),
}
_AGENT_REQUIREMENTS = {
    "nexter": ("nextjs-ssg", "nextjs-intl", "nextjs-tailwind-seo", "typescript-7"),
    "edd_verifier": ("edd-loop",),
    "edd-luna-worker": ("edd-loop",),
    "edd-sol-verifier": ("edd-loop",),
    "edd-loop": ("edd-loop",),
}


def diagnose_dependencies(repo: Path, home: Path, items: list[dict]) -> list[dict]:
    """Check known repository-owned adapters against the selected home's skills."""
    from library_validation import read_skill

    adapters = [item for item in items if item.get('owned') and not item.get('legacy')
                and item.get('kind') in {'agent', 'command'}
                and Path(item['path']).stem in _AGENT_REQUIREMENTS]
    if not adapters:
        return []
    diagnostics = []
    try:
        catalog = json.loads((repo / 'catalog.json').read_text(encoding='utf-8'))
        if not isinstance(catalog, dict) or not isinstance(catalog.get('skills'), dict):
            raise ValueError('Expected a catalog skills mapping')
        skills = catalog['skills']
    except (OSError, ValueError) as error:
        return [dict(category='catalog', severity='error', code='invalid-catalog',
                     path=str(repo / 'catalog.json'), message=str(error))]
    for item in adapters:
        agent = Path(item['path']).stem
        try:
            dependencies = _required_order(skills, list(_AGENT_REQUIREMENTS[agent]))
        except ValueError as error:
            diagnostics.append(dict(category='catalog', severity='error', code='invalid-adapter-dependencies',
                                    path=item['path'], message=str(error)))
            continue
        for dependency in dependencies:
            entrypoint = home / '.agents/skills' / dependency / 'SKILL.md'
            if not entrypoint.is_file():
                diagnostics.append(dict(category='installation', severity='error', code='missing-installed-peer',
                                        path=str(entrypoint), message=f'Installed adapter {agent} requires {dependency}'))
                continue
            try:
                metadata = read_skill(entrypoint)
                if metadata.get('name') != dependency:
                    raise ValueError('Installed skill name does not match the required peer')
            except ValueError as error:
                diagnostics.append(dict(category='installation', severity='error', code='invalid-installed-peer',
                                        path=str(entrypoint), message=f'{agent} requires {dependency}: {error}'))
    return diagnostics


def _safe_name(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _SAFE_NAME.fullmatch(value) or len(value) > 64:
        raise ValueError(f"unsafe {label}: {value!r}")
    return value


def _safe_agent_name(value: Any) -> str:
    # Codex's established verifier identifier is the only underscore-bearing
    # adapter name; keep all other names on the portable kebab-case grammar.
    if value == "edd_verifier":
        return value
    if not isinstance(value, str) or len(value) > 64 or not _SAFE_NAME.fullmatch(value):
        raise ValueError(f"unsafe agent name: {value!r}")
    return value


def _absolute(path: Path | str, label: str) -> Path:
    result = Path(path).expanduser()
    if not result.is_absolute():
        raise ValueError(f"{label} must be an absolute path")
    return result


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _resolved(path: Path) -> Path:
    """Resolve existing links and normalize absent tails, including dangling links."""
    try:
        return path.resolve(strict=False)
    except (OSError, RuntimeError):
        return Path(os.path.abspath(os.fspath(path)))


def _check_destination_ancestors(destination: Path, home: Path) -> None:
    """Refuse directory symlinks that make creation escape the selected home."""
    home_real = _resolved(home)
    if not _inside(_resolved(destination.parent), home_real):
        raise ValueError(f"destination parent escapes home: {destination.parent}")
    # Inspect each existing directory below home. The final destination itself may
    # be a symlink to its canonical source, which is the expected installed state.
    relative = destination.parent.relative_to(home)
    current = home
    for part in relative.parts:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(mode) and not _inside(_resolved(current), home_real):
            raise ValueError(f"symlinked destination ancestor escapes home: {current}")
        if not stat.S_ISDIR(mode) and not stat.S_ISLNK(mode):
            raise ValueError(f"destination ancestor is not a directory: {current}")


def _status(source: Path, destination: Path) -> str:
    try:
        dest_stat = destination.lstat()
    except FileNotFoundError:
        return "create"
    if stat.S_ISLNK(dest_stat.st_mode):
        if _resolved(destination) == _resolved(source):
            return "already-linked"
        return "conflict"
    return "conflict"


def _identity(path: Path) -> dict[str, int]:
    info = path.stat()
    return {"device": int(info.st_dev), "inode": int(info.st_ino), "type": int(stat.S_IFMT(info.st_mode))}


def _item(
    source: Path,
    source_path: Path,
    repo: Path,
    destination: Path,
    kind: str,
    home: Path,
) -> dict[str, Any]:
    _check_destination_ancestors(destination, home)
    payload = source / "SKILL.md" if kind == "skill" else source
    payload_real = _resolved(payload)
    if not _inside(payload_real, source) or not payload.is_file():
        raise ValueError(f"install source payload is missing or escapes its source: {payload}")
    return {
        "source": str(source),
        "source_path": str(source_path),
        "source_identity": _identity(source),
        "payload_identity": _identity(payload),
        "repo": str(repo),
        "repo_identity": _identity(repo),
        "destination": str(destination),
        "home": str(home),
        "status": _status(source, destination),
        "kind": kind,
    }


def _required_order(skills: dict[str, Any], requested: list[str]) -> list[str]:
    result: list[str] = []
    state: dict[str, int] = {}

    def visit(name: str) -> None:
        mark = state.get(name, 0)
        if mark == 1:
            raise ValueError(f"required peer cycle involving {name}")
        if mark == 2:
            return
        if name not in skills:
            raise ValueError(f"unknown skill: {name}")
        state[name] = 1
        entry = skills[name]
        if not isinstance(entry, dict):
            raise ValueError(f"invalid catalog entry for {name}")
        peers = entry.get("required_peers", [])
        if not isinstance(peers, list):
            raise ValueError(f"required_peers for {name} must be a list")
        for peer in peers:
            peer = _safe_name(peer, "required peer name")
            visit(peer)
        state[name] = 2
        result.append(name)

    for name in requested:
        visit(name)
    return result


def _source_within_repo(source: Path, repo: Path) -> Path:
    source_real = _resolved(source)
    repo_real = _resolved(repo)
    if not _inside(source_real, repo_real):
        raise ValueError(f"source escapes repository: {source}")
    if not source.exists():
        raise ValueError(f"source does not exist: {source}")
    return source_real


def plan_install(
    repo: Path,
    catalog: dict[str, Any],
    names: list[str],
    home: Path,
    clients: list[str] | None = None,
    agents: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Build an immutable install preview for skills and explicitly paired agents."""
    repo = _absolute(repo, "repo")
    home = _absolute(home, "home")
    if not repo.is_dir():
        raise ValueError(f"repository is not a directory: {repo}")
    if not isinstance(catalog, dict) or not isinstance(catalog.get("skills"), dict):
        raise ValueError("catalog must contain a skills mapping")
    clients = [] if clients is None else list(clients)
    agents = [] if agents is None else list(agents)
    if bool(clients) != bool(agents):
        raise ValueError("client and agent selections must be supplied together")
    if len(set(clients)) != len(clients) or len(set(agents)) != len(agents):
        raise ValueError("duplicate client or agent selection")
    if any(client not in _CLIENTS for client in clients):
        raise ValueError("unknown client selection")

    skills: dict[str, Any] = catalog["skills"]
    selected_names = [_safe_name(name, "skill name") for name in names]
    if len(set(selected_names)) != len(selected_names):
        selected_names = list(dict.fromkeys(selected_names))
    ordered = _required_order(skills, selected_names)
    repo_real = _resolved(repo)
    items: list[dict[str, Any]] = []
    for name in ordered:
        source = _source_within_repo(repo / ".agents" / "skills" / name, repo_real)
        skill_file = source / "SKILL.md"
        if not skill_file.is_file():
            raise ValueError(f"skill source has no SKILL.md: {source}")
        destination = home / ".agents" / "skills" / name
        items.append(_item(source, repo / ".agents" / "skills" / name, repo_real, destination, "skill", home))

    if clients:
        for agent in agents:
            agent = _safe_agent_name(agent)
            for client in clients:
                if agent == "edd-loop" and client == "opencode":
                    source = _source_within_repo(repo / ".opencode/commands/edd-loop.md", repo_real)
                    source_path = repo / ".opencode/commands/edd-loop.md"
                    destination = home / ".config/opencode/commands/edd-loop.md"
                    kind = "command"
                else:
                    source_root, extension = _AGENT_SOURCES[client]
                    source_path = repo / source_root / f"{agent}{extension}"
                    source = _source_within_repo(source_path, repo_real)
                    if client == "opencode":
                        destination = home / ".config/opencode/agents" / f"{agent}{extension}"
                    else:
                        destination = home / Path(source_root) / f"{agent}{extension}"
                    kind = "agent"
                required = _AGENT_REQUIREMENTS.get(agent, ())
                for dependency in required:
                    if dependency in ordered:
                        continue
                    existing = home / ".agents/skills" / dependency
                    expected_source = repo_real / ".agents/skills" / dependency
                    if not existing.is_symlink() or _resolved(existing) != _resolved(expected_source):
                        raise ValueError(
                            f"agent {agent} requires selected or already-linked skill: {dependency}"
                        )
                items.append(_item(source, source_path, repo_real, destination, kind, home))
    return items


def _normalize_plan(items: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    seen: set[Path] = set()
    for item in items:
        required_fields = (
            "source", "source_path", "source_identity", "payload_identity", "repo", "repo_identity",
            "destination", "kind", "home",
        )
        if not isinstance(item, dict) or not all(key in item for key in required_fields):
            raise ValueError("invalid install plan item")
        source = _absolute(item["source"], "source")
        source_path = _absolute(item["source_path"], "source_path")
        repo = _absolute(item["repo"], "repo")
        destination = _absolute(item["destination"], "destination")
        home = _absolute(item["home"], "home")
        if not _inside(_resolved(destination.parent), _resolved(home)):
            raise ValueError(f"destination escapes selected home: {destination}")
        _validate_source_binding(
            source=source,
            source_path=source_path,
            repo=repo,
            source_identity=item["source_identity"],
            payload_identity=item["payload_identity"],
            repo_identity=item["repo_identity"],
            kind=str(item["kind"]),
        )
        if destination in seen:
            raise ValueError(f"duplicate install destination: {destination}")
        seen.add(destination)
        normalized.append({
            "source": str(source),
            "source_path": str(source_path),
            "source_identity": item["source_identity"],
            "payload_identity": item["payload_identity"],
            "repo": str(repo),
            "repo_identity": item["repo_identity"],
            "destination": str(destination),
            "home": str(home),
            "kind": str(item["kind"]),
            "status": str(item.get("status", "create")),
        })
    return normalized


def _validate_source_binding(
    *,
    source: Path,
    source_path: Path,
    repo: Path,
    source_identity: Any,
    payload_identity: Any,
    repo_identity: Any,
    kind: str,
) -> None:
    """Revalidate the repo, canonical source path, type, and inode captured at preview."""
    if not all(isinstance(identity, dict) for identity in (source_identity, payload_identity, repo_identity)):
        raise ValueError("install plan is missing source identity")
    if not repo.is_dir() or _identity(repo) != repo_identity:
        raise ValueError(f"repository identity changed since preview: {repo}")
    repo_real = _resolved(repo)
    source_real = _resolved(source_path)
    if not _inside(source_real, repo_real):
        raise ValueError(f"install source escapes repository: {source_path}")
    if source_real != source or not source.exists():
        raise ValueError(f"install source path changed since preview: {source_path}")
    try:
        identity = _identity(source)
    except OSError as exc:
        raise ValueError(f"install source is unavailable: {source}") from exc
    if identity != source_identity:
        raise ValueError(f"install source identity changed since preview: {source}")
    if kind == "skill":
        payload = source / "SKILL.md"
        if not source.is_dir() or not payload.is_file() or not _inside(_resolved(payload), source):
            raise ValueError(f"skill source type changed since preview: {source}")
    elif not source.is_file():
        raise ValueError(f"adapter source type changed since preview: {source}")
    else:
        payload = source
    if _identity(payload) != payload_identity:
        raise ValueError(f"install source payload identity changed since preview: {payload}")


def apply_plan(items: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Apply a fully preflighted plan without replacing any existing path."""
    plan = _normalize_plan(items)
    # Preflight every source and destination before the first mkdir or symlink.
    current: list[dict[str, Any]] = []
    for item in plan:
        destination = Path(item["destination"])
        source = Path(item["source"])
        home = Path(item["home"])
        _check_destination_ancestors(destination, home)
        status = _status(source, destination)
        item["status"] = status
        current.append(item)
    conflicts = [item["destination"] for item in current if item["status"] == "conflict"]
    if conflicts:
        raise ValueError("install conflicts present: " + ", ".join(conflicts))

    results: list[dict[str, Any]] = []
    for item in current:
        destination = Path(item["destination"])
        if item["status"] == "create":
            destination.parent.mkdir(parents=True, exist_ok=True)
            # Recheck after parent creation to protect against a path race.
            _check_destination_ancestors(destination, Path(item["home"]))
            if _status(Path(item["source"]), destination) != "create":
                raise ValueError(f"destination changed during install: {destination}")
            destination.symlink_to(item["source"], target_is_directory=Path(item["source"]).is_dir())
            item["status"] = "created"
        results.append(item)
    return results


def _target_for_link(path: Path) -> tuple[Path, bool]:
    try:
        raw = os.readlink(path)
    except OSError:
        return _resolved(path), False
    target = Path(raw)
    if not target.is_absolute():
        target = path.parent / target
    target = Path(os.path.abspath(os.fspath(target)))
    try:
        resolved = target.resolve(strict=False)
    except (OSError, RuntimeError):
        resolved = target
    return resolved, not target.exists()


def inspect_links(repo: Path, home: Path) -> list[dict[str, Any]]:
    """Inspect immediate entries in known install roots; never read or remove them."""
    repo = _absolute(repo, "repo")
    home = _absolute(home, "home")
    repo_real = _resolved(repo)
    roots = [
        ("skill", home / ".agents/skills", False),
        ("skill", home / ".codex/skills", False),
        ("agent", home / ".codex/agents", False),
        ("command", home / ".codex/commands", False),
        ("skill", home / ".cursor/skills", False),
        ("agent", home / ".cursor/agents", False),
        ("skill", home / ".config/opencode/skills", False),
        ("agent", home / ".config/opencode/agents", False),
        ("command", home / ".config/opencode/commands", False),
        ("skill", home / ".copilot/skills", False),
        ("agent", home / ".copilot/agents", False),
        ("skill", home / ".vibe/skills", True),
        ("agent", home / ".vibe/agents", True),
        ("skill", home / ".claude/skills", True),
        ("agent", home / ".claude/agents", True),
        ("command", home / ".claude/commands", True),
        ("plugin", home / ".gemini/config/plugins", True),
        ("plugin", home / ".gemini/extensions", True),
        ("skill", home / ".gemini/antigravity/skills", True),
        ("skill", home / "Library/Application Support/Code/User/prompts/skills", False),
        ("agent", home / "Library/Application Support/Code/User/prompts/agents", False),
    ]
    found: list[dict[str, Any]] = []
    for kind, root, legacy in roots:
        try:
            entries = sorted(root.iterdir(), key=lambda item: item.name)
        except (FileNotFoundError, NotADirectoryError, PermissionError):
            continue
        for path in entries:
            try:
                mode = path.lstat().st_mode
            except OSError:
                continue
            is_link = stat.S_ISLNK(mode)
            target, dangling = _target_for_link(path) if is_link else (_resolved(path), False)
            owned = is_link and _inside(target, repo_real)
            found.append({
                "path": str(path),
                "target": str(target) if is_link else None,
                "kind": kind,
                "is_symlink": is_link,
                "dangling": dangling,
                "owned": owned,
                "legacy": legacy,
                "proposed_action": (
                    "remove-dangling-owned" if owned and dangling
                    else "remove-owned-legacy" if owned and legacy
                    else "retain-owned" if owned
                    else "review-legacy" if legacy
                    else "review-external" if is_link
                    else "retain-unmanaged"
                ),
            })
    target_counts: dict[str, int] = {}
    for item in found:
        if item["is_symlink"] and item["target"]:
            target_counts[item["target"]] = target_counts.get(item["target"], 0) + 1
    for item in found:
        if item["is_symlink"] and target_counts.get(item["target"], 0) > 1:
            item["duplicate_target"] = True
        else:
            item["duplicate_target"] = False
    duplicate_groups: dict[str, list[dict[str, Any]]] = {}
    for item in found:
        if item["is_symlink"] and item["owned"] and item["duplicate_target"]:
            duplicate_groups.setdefault(item["target"], []).append(item)
    shared_root = home / ".agents/skills"
    for target, group in duplicate_groups.items():
        # When every copy lives in retired clients, the migration preview can
        # recommend removing all of them. Otherwise retain one active canonical
        # entry, preferring the shared skills root.
        if all(item["legacy"] for item in group):
            continue
        preferred = next((
            item for item in group
            if item["kind"] == "skill"
            and Path(item["path"]).parent == shared_root
            and Path(item["path"]).name == Path(target).name
            and not item["dangling"]
        ), None)
        if preferred is None:
            preferred = next((item for item in group if not item["legacy"] and not item["dangling"]), None)
        for item in group:
            if item is preferred:
                item["proposed_action"] = "retain-owned"
            elif not item["dangling"]:
                item["proposed_action"] = "remove-owned-legacy" if item["legacy"] else "remove-duplicate-owned"
    return found
