"""Regressions reproduced during the post-implementation review."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from test_acceptance import REPO, repo_fixture, run_cli
sys.path.insert(0, str(REPO / 'scripts'))
from library_validation import validate_repository


def edd_fixture(root):
    catalog = repo_fixture(root)
    folder = root / '.agents/skills/edd-loop'
    folder.mkdir()
    (folder / 'SKILL.md').write_text('---\nname: edd-loop\ndescription: Synthetic EDD fixture.\n---\n')
    catalog['skills']['edd-loop'] = dict(applicability=dict(scope='general', notes='fixture'),
                                        required_peers=[], optional_companions=[],
                                        verification=dict(packaging=None, discovery=None, source_review=None, behavior=None))
    (root / 'catalog.json').write_text(json.dumps(catalog))
    source = root / '.codex/agents/edd_verifier.toml'
    source.parent.mkdir(parents=True)
    source.write_text('name = "edd_verifier"\nsandbox_mode = "read-only"\n')
    # A malformed unrelated source must not gate the selected manual adapter.
    unrelated = root / '.github/agents/nexter.agent.md'
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text('---\nname: [bad\n---\n')
    return source


class ReviewRegressionTests(unittest.TestCase):
    def test_selected_manual_adapter_ignores_unrelated_missing_or_invalid_nexter(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; edd_fixture(root)
            result = run_cli(root, 'install', 'edd-loop', '--client', 'codex', '--agent', 'edd_verifier',
                             '--home', str(base / 'home'))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual({i['kind'] for i in json.loads(result.stdout)['items']}, {'skill', 'agent'})
            self.assertFalse((base / 'home').exists())

    def test_selected_manual_adapter_still_rejects_invalid_selected_toml(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; source = edd_fixture(root)
            source.write_text('name = [invalid')
            result = run_cli(root, 'install', 'edd-loop', '--client', 'codex', '--agent', 'edd_verifier',
                             '--home', str(base / 'home'), '--apply')
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(any(d['code'] == 'adapter-syntax' for d in json.loads(result.stdout)['diagnostics']))
            self.assertFalse((base / 'home').exists())

    def test_doctor_reports_missing_installed_adapter_skill_and_recovers(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td); root = base / 'repo'; source = edd_fixture(root)
            # Doctor still checks full generated output, so use the real reviewed
            # sources/artifacts to isolate this case to installed dependencies.
            import shutil
            shutil.rmtree(root / '.github/agents')
            shutil.copytree(REPO / '.github/agents', root / '.github/agents')
            for client in ('.codex', '.cursor', '.opencode'):
                shutil.rmtree(root / client, ignore_errors=True)
                shutil.copytree(REPO / client, root / client)
            home = base / 'home'; adapter = home / '.codex/agents/edd_verifier.toml'
            adapter.parent.mkdir(parents=True); adapter.symlink_to(root / '.codex/agents/edd_verifier.toml')
            before = adapter.readlink()
            result = run_cli(root, 'doctor', '--home', str(home))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(any(d['code'] == 'missing-installed-peer' and 'edd-loop' in d['message']
                                for d in json.loads(result.stdout)['diagnostics']))
            self.assertEqual(adapter.readlink(), before)
            peer = home / '.agents/skills/edd-loop';peer.parent.mkdir(parents=True)
            peer.symlink_to(root / '.agents/skills/edd-loop', target_is_directory=True)
            result = run_cli(root, 'doctor', '--home', str(home))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_reference_link_forms_detect_missing_files_and_accept_existing_files(self):
        forms = ('[Guide][guide]', '[guide][]', '[guide]', '![diagram][guide]')
        for form in forms:
            with self.subTest(form=form), tempfile.TemporaryDirectory() as td:
                root = Path(td);repo_fixture(root)
                skill = root / '.agents/skills/alpha/SKILL.md'
                skill.write_text(skill.read_text()+f'\n{form}\n\n[GUIDE]: <references/missing file.md> "A title"\n')
                diagnostics = validate_repository(root, ['alpha'])
                self.assertTrue(any(d['code'] == 'missing-reference' for d in diagnostics), diagnostics)
                target = skill.parent / 'references/missing file.md';target.parent.mkdir();target.write_text('# Guide\n')
                self.assertFalse(any(d['severity'] == 'error' for d in validate_repository(root, ['alpha'])))

    def test_reference_labels_normalize_whitespace_case_and_next_line_destination(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td);repo_fixture(root)
            skill = root / '.agents/skills/alpha/SKILL.md'
            skill.write_text(skill.read_text()+'\n[Guide][two   words]\n\n[Two Words]:\n  references/missing.md\n')
            self.assertTrue(any(d['code'] == 'missing-reference' for d in validate_repository(root, ['alpha'])))

    def test_fenced_reference_examples_and_external_destinations_are_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td);repo_fixture(root)
            skill = root / '.agents/skills/alpha/SKILL.md'
            skill.write_text(skill.read_text()+'\n```md\n[Guide][local]\n[local]: missing.md\n```\n'
                             '[Remote][remote]\n[remote]: https://example.invalid/guide\n')
            self.assertFalse(any(d['severity'] == 'error' for d in validate_repository(root, ['alpha'])))

if __name__ == '__main__':
    unittest.main()
