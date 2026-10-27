"""Deterministic client projections of canonical agent briefings.

Generation does not install adapters, change personal config or run agents.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import tomllib
import yaml

CLIENTS = ('codex', 'cursor', 'opencode')
MANUAL = {'codex': {'edd_verifier.toml'}, 'cursor': set(),
          'opencode': {'edd-luna-worker.md', 'edd-sol-verifier.md'}}


def _diagnostic(code, path, message):
    return dict(category='client', severity='error', code=code, path=str(path), message=message)


def _source(path):
    text = path.read_text(encoding='utf-8')
    match = re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)(.*)', text, re.S)
    if not match:
        raise ValueError(f'Missing frontmatter: {path}')
    class UniqueLoader(yaml.SafeLoader):
        pass
    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError('Non-string or duplicate YAML key')
            result[key] = loader.construct_object(value_node, deep=deep)
        return result
    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        data = yaml.load(match.group(1), Loader=UniqueLoader)
    except yaml.YAMLError as error:
        raise ValueError(f'Invalid canonical agent YAML in {path}: {error}') from error
    if not isinstance(data, dict):
        raise ValueError(f'Expected metadata mapping: {path}')
    name = path.name.removesuffix('.agent.md')
    if data.get('name') != name or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        raise ValueError(f'Name mismatch: {path}')
    if not isinstance(data.get('description'), str) or not data['description'].strip():
        raise ValueError(f'Missing description: {path}')
    if not isinstance(data.get('tools', []), list) or not all(isinstance(x, str) for x in data.get('tools', [])):
        raise ValueError(f'Invalid tools: {path}')
    return data, match.group(2).strip() + '\n'


def expected_adapters(repo: Path, client: str, names: list[str] | None = None) -> dict[Path, str]:
    """Return exact generated paths/content, with no writes."""
    if client not in CLIENTS:
        raise ValueError(f'Unsupported client: {client}')
    sources = sorted((repo / '.github/agents').glob('*.agent.md'))
    if names is not None:
        sources = [s for s in sources if s.name.removesuffix('.agent.md') in names]
    if not sources and names is None:
        raise ValueError('No canonical agent sources')
    result = {}
    for source in sources:
        if client != 'cursor' and source.name != 'nexter.agent.md':
            continue
        metadata, body = _source(source)
        name = metadata['name']
        source_label = source.relative_to(repo).as_posix()
        provenance = f'Generated from {source_label}; do not edit directly.'
        # Installed packages resolve independently of the caller\'s working directory.
        body = re.sub(r'(?<![\w/])\.agents/skills/', '~/.agents/skills/', body)
        body = re.sub(r'~/.codex/skills/', '~/.agents/skills/', body)
        tools = set(metadata.get('tools', []))
        if client == 'codex':
            text = '# ' + provenance + '\n'
            text += f'name = {json.dumps(name)}\ndescription = {json.dumps(metadata["description"], ensure_ascii=False)}\n'
            if not tools.intersection({'edit', 'execute'}):
                text += 'sandbox_mode = "read-only"\n'
            text += 'developer_instructions = ' + json.dumps(body, ensure_ascii=False) + '\n'
            tomllib.loads(text)
            output = repo / '.codex/agents' / (name + '.toml')
        else:
            data = dict(name=name, description=metadata['description'])
            if client == 'cursor':
                data['model'] = 'inherit'
                if not tools.intersection({'edit', 'execute'}):
                    data['readonly'] = True
                output = repo / '.cursor/agents' / (name + '.md')
            else:
                data['mode'] = 'subagent'
                data['permission'] = {key: ('allow' if alias in tools else 'deny') for key, alias in
                                      [('read', 'read'), ('edit', 'edit'), ('bash', 'execute'),
                                       ('task', 'agent'), ('webfetch', 'web'), ('websearch', 'web')]}
                output = repo / '.opencode/agents' / (name + '.md')
            text = '---\n' + yaml.safe_dump(data, sort_keys=False, allow_unicode=True) + '---\n\n<!-- ' + provenance + ' -->\n\n' + body
            yaml.safe_load(text.split('---', 2)[1])
        result[output] = text
    return result


def generate(repo: Path, client: str, check: bool = False, names: list[str] | None = None) -> list[dict]:
    """Generate or inspect output; orphaned files are never deleted."""
    expected = expected_adapters(repo, client, names)
    diagnostics = []
    folder = repo / ('.codex/agents' if client == 'codex' else f'.{client}/agents')
    suffix = '*.toml' if client == 'codex' else '*.md'
    for path in sorted(folder.glob(suffix)) if names is None else []:
        if path not in expected and path.name not in MANUAL[client]:
            diagnostics.append(_diagnostic('adapter-orphan', path.relative_to(repo), 'Unexpected output; review ownership before removal'))
    for path, text in expected.items():
        if path.is_symlink():
            diagnostics.append(_diagnostic('adapter-symlink', path.relative_to(repo), 'Refusing a symlink output'))
            continue
        if check:
            if not path.is_file():
                diagnostics.append(_diagnostic('adapter-missing', path.relative_to(repo), 'Run explicit generation'))
            elif path.read_text(encoding='utf-8') != text:
                diagnostics.append(_diagnostic('adapter-stale', path.relative_to(repo), 'Run explicit generation'))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
    # Validate retained hand-authored adapters as well.
    manual_paths = [folder / name for name in sorted(MANUAL[client])
                    if names is None or Path(name).stem in names]
    if client == 'opencode' and names is not None and 'edd-loop' in names:
        manual_paths.append(repo / '.opencode/commands/edd-loop.md')
    if names is not None:
        known = {p.stem for p in expected} | {p.stem for p in manual_paths}
        for name in sorted(set(names) - known):
            diagnostics.append(_diagnostic('adapter-unknown', folder, f'No supported adapter for {name!r}'))
    for path in manual_paths:
        if not path.is_file():
            diagnostics.append(_diagnostic('adapter-missing', path.relative_to(repo), 'Missing retained adapter'))
            continue
        try:
            text = path.read_text(encoding='utf-8')
            if client == 'codex':
                tomllib.loads(text)
            else:
                match = re.match(r'\A---\n(.*?)\n---', text, re.S)
                if not match or not isinstance(yaml.safe_load(match.group(1)), dict):
                    raise ValueError('Missing YAML mapping')
        except (ValueError, yaml.YAMLError) as error:
            diagnostics.append(_diagnostic('adapter-syntax', path.relative_to(repo), str(error)))
    return diagnostics
