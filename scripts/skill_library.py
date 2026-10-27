#!/usr/bin/env python3
"""Local maintenance CLI. Preview is the installation default."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--json', action='store_true')
    subs = p.add_subparsers(dest='command', required=True)
    subs.add_parser('list')
    check = subs.add_parser('check')
    check.add_argument('names', nargs='*')
    for name in ('doctor', 'migration-preview'):
        s = subs.add_parser(name)
        s.add_argument('--home', type=Path, default=Path.home())
    install = subs.add_parser('install')
    install.add_argument('names', nargs='+')
    install.add_argument('--home', type=Path, default=Path.home())
    install.add_argument('--apply', action='store_true')
    install.add_argument('--client', action='append', choices=('codex', 'cursor', 'opencode'), default=[])
    install.add_argument('--agent', action='append', default=[])
    gen = subs.add_parser('generate')
    gen.add_argument('--client', choices=('codex', 'cursor', 'opencode'), required=True)
    gen.add_argument('--check', action='store_true')
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    diagnostics, items, exit_code = [], [], 0
    try:
        from library_validation import validate_repository, read_skill
        from library_install import plan_install, apply_plan, inspect_links, diagnose_dependencies
        from library_adapters import generate
        repo = args.repo.expanduser().resolve()
        if not repo.is_dir():
            raise ValueError('Repository directory does not exist')
        if args.command == 'generate':
            diagnostics = generate(repo, args.client, args.check)
        elif args.command in ('doctor', 'migration-preview'):
            items = inspect_links(repo, args.home.expanduser().absolute())
            if args.command == 'doctor':
                diagnostics.extend(diagnose_dependencies(repo, args.home.expanduser().absolute(), items))
                for item in items:
                    if item.get('dangling') or item.get('duplicate_target'):
                        diagnostics.append(dict(category='installation', severity='warning', code='link-health',
                                                path=item.get('path', item.get('destination', '')),
                                                message='Inspect the migration preview before changing links'))
                for client in ('codex', 'cursor', 'opencode'):
                    diagnostics.extend(generate(repo, client, True))
        else:
            catalog = json.loads((repo / 'catalog.json').read_text(encoding='utf-8'))
            if args.command == 'check':
                diagnostics = validate_repository(repo, args.names or None)
                # Only the actual library has client projections. Fixture repositories
                # need no client directories to validate portable skill packages.
                if not args.names and (repo / 'scripts/library_adapters.py').is_file():
                    for client in ('codex', 'cursor', 'opencode'):
                        diagnostics.extend(generate(repo, client, True))
            elif args.command == 'list':
                diagnostics = [d for d in validate_repository(repo) if d['severity'] == 'error']
                if not diagnostics:
                    for name, entry in sorted(catalog['skills'].items()):
                        data = read_skill(repo / '.agents/skills' / name / 'SKILL.md')
                        items.append(dict(name=data['name'], description=data['description'], **entry))
            elif args.command == 'install':
                diagnostics = [d for d in validate_repository(repo, args.names) if d['severity'] == 'error']
                # Invocation errors (unknown or unsafe names) are distinguished from
                # invalid installed package contents and reported as exit 2.
                if any(n not in catalog.get('skills', {}) for n in args.names):
                    raise ValueError('Unknown skill selection')
                if not diagnostics:
                    if args.client or args.agent:
                        if not args.client or not args.agent:
                            raise ValueError('Agent installation requires both --client and --agent')
                        for client in set(args.client):
                            diagnostics.extend(generate(repo, client, True, names=args.agent))
                    if not any(d['severity'] == 'error' for d in diagnostics):
                        items = plan_install(repo, catalog, args.names, args.home.expanduser().absolute(), args.client, args.agent)
                        required_names = [Path(item['source']).name for item in items if item['kind'] == 'skill']
                        diagnostics.extend(d for d in validate_repository(repo, required_names) if d['severity'] == 'error')
                        if args.apply and not any(d['severity'] == 'error' for d in diagnostics):
                            try:
                                items = apply_plan(items)
                            except (ValueError, OSError) as error:
                                diagnostics.append(dict(category='installation', severity='error', code='install-failed',
                                                        path='', message=str(error)))
                        for item in items:
                            if item.get('status') == 'conflict':
                                diagnostics.append(dict(category='installation', severity='error', code='install-conflict',
                                                        path=item['destination'], message='Existing path preserved'))
        if any(d['severity'] == 'error' for d in diagnostics):
            exit_code = 1
    except ImportError as error:
        diagnostics.append(dict(category='installation', severity='error', code='dependency-unavailable', path='',
                                message=f'{error}; install requirements-maintenance.txt in a local virtual environment'))
        exit_code = 2
    except (ValueError, OSError, KeyError, TypeError) as error:
        category = 'client' if args.command == 'generate' else 'catalog' if args.command in ('list', 'check') else 'installation'
        diagnostics.append(dict(category=category, severity='error', code='invalid-input', path='', message=str(error)))
        exit_code = 1 if args.command in ('list', 'check', 'generate') else 2
    payload = dict(command=args.command, ok=exit_code == 0, diagnostics=diagnostics, items=items)
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f'{args.command}: {"passed" if payload["ok"] else "failed"}')
        for diagnostic in diagnostics:
            print(f'{diagnostic["severity"]} [{diagnostic["category"]}/{diagnostic["code"]}] {diagnostic["path"]}: {diagnostic["message"]}')
        for item in items:
            print(json.dumps(item, ensure_ascii=False))
    return exit_code


if __name__ == '__main__':
    sys.exit(main())
