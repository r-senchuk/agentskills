"""Coordinator-authored boundary checks independent of implementation workers."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
from library_install import plan_install, apply_plan, inspect_links
from library_validation import validate_repository


def repo_fixture(root):
    skills = {}
    for name in ('alpha', 'peer'):
        folder = root / '.agents/skills' / name
        folder.mkdir(parents=True)
        (folder / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Synthetic test.\n---\n')
        skills[name] = dict(applicability=dict(scope='general', notes='Synthetic'), required_peers=[],
                            optional_companions=[], verification=dict(packaging=None, discovery=None, source_review=None, behavior=None))
    skills['alpha']['required_peers'] = ['peer']
    (root / 'catalog.json').write_text(json.dumps(dict(schema_version=1, skills=skills)))
    return dict(schema_version=1, skills=skills)


def run_cli(repo, *args):
    return subprocess.run([sys.executable, str(REPO / 'scripts/skill_library.py'), '--repo', str(repo), '--json', *args],
                          text=True, capture_output=True)


class CoordinatorAcceptance(unittest.TestCase):
    def test_apply_conflict_is_actual_error_and_keeps_all_destinations(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; repo_fixture(root)
            home = base / 'home'; blocked = home / '.agents/skills/alpha'
            blocked.mkdir(parents=True); (blocked / 'keep.txt').write_text('preserve')
            result = run_cli(root, 'install', 'alpha', '--home', str(home), '--apply')
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(json.loads(result.stdout)['ok'])
            self.assertEqual((blocked / 'keep.txt').read_text(), 'preserve')
            self.assertFalse((home / '.agents/skills/peer').exists())

    def test_invalid_required_peer_is_not_installed_by_valid_parent(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; repo_fixture(root)
            (root / '.agents/skills/peer/SKILL.md').write_text('---\nname: peer\ndescription: [wrong, type]\n---\n')
            result = run_cli(root, 'install', 'alpha', '--home', str(base / 'home'), '--apply')
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse((base / 'home').exists())

    def test_resolver_honors_environment_roots_from_different_working_directory(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; repo_fixture(root)
            installed = base / 'home/.agents/skills'
            apply_plan(plan_install(root, json.loads((root / 'catalog.json').read_text()), ['alpha'], base / 'home'))
            decoy = base / 'elsewhere'; decoy.mkdir()
            env = dict(os.environ, AGENT_SKILL_ROOTS=str(installed))
            code = ('import sys;sys.path.insert(0,sys.argv[1]);from library_resolver import resolve_skill;'
                    'print(resolve_skill("peer"))')
            result = subprocess.run([sys.executable, '-c', code, str(REPO / 'scripts')], cwd=decoy, env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(Path(result.stdout.strip()), (root / '.agents/skills/peer').resolve())

    def test_malformed_agent_yaml_is_structured_client_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / '.github/agents/nexter.agent.md'
            source.parent.mkdir(parents=True)
            source.write_text('---\nname: [bad\ndescription: test\n---\n')
            result = run_cli(root, 'generate', '--client', 'cursor', '--check')
            self.assertEqual(result.returncode, 1, result.stderr)
            payload = json.loads(result.stdout)
            self.assertFalse(payload['ok'])
            self.assertEqual(payload['diagnostics'][0]['category'], 'client')
            self.assertFalse((root / '.cursor').exists())

    def test_public_templates_do_not_create_discoverable_dummy_skill(self):
        self.assertEqual(list((REPO / 'templates').rglob('SKILL.md')), [])
        for name in ('review-finding', 'eval-case', 'eval-receipt'):
            content = (REPO / f'templates/{name}.json').read_text()
            self.assertIsInstance(json.loads(content), dict)
            self.assertNotIn('/Users/roman/', content)
        knowledge = (REPO / 'templates/knowledge-record.md').read_text()
        self.assertIn('verified_on', knowledge)
        self.assertIn('limitations', knowledge)
        self.assertIn('replacement', knowledge)
        finding = json.loads((REPO / 'templates/review-finding.json').read_text())
        self.assertIn('not-rechecked', json.dumps(finding))
        self.assertIn('verification_criterion', finding)

    def test_boundary_owning_repo_prefix_is_not_another_repo(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; repo_fixture(root)
            neighbor = base / 'repository'; neighbor.mkdir()
            home = base / 'home'; links = home / '.agents/skills'; links.mkdir(parents=True)
            (links / 'neighbor').symlink_to(neighbor / 'missing')
            result = inspect_links(root, home)
            self.assertFalse(result[0]['owned'])
            self.assertTrue(result[0]['dangling'])
            self.assertEqual((links / 'neighbor').readlink(), neighbor / 'missing')

if __name__ == '__main__':
    unittest.main()
