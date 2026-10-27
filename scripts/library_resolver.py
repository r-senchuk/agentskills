"""Resolve required peer packages by installed roots, never the working directory."""
from __future__ import annotations
import os
from pathlib import Path
import re


def resolve_skill(name: str, roots=None) -> Path:
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
        raise ValueError('Invalid skill name')
    if roots is None:
        roots = [Path(p).expanduser() for p in os.environ.get('AGENT_SKILL_ROOTS', '').split(os.pathsep) if p]
        roots.append(Path.home() / '.agents/skills')
    for root in roots:
        root = Path(root).expanduser()
        if not root.is_absolute():
            raise ValueError('Installed skill roots must be absolute')
        candidate = root / name
        if (candidate / 'SKILL.md').is_file():
            return candidate.resolve()
    raise FileNotFoundError(f'Required peer {name!r} was not found in the installed skill roots')
