"""Coordinator-authored acceptance fixtures for generated client projections."""
import sys
from pathlib import Path
import tempfile
import tomllib
import unittest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from library_adapters import generate, expected_adapters


class AdapterTests(unittest.TestCase):
    def fixture(self, root):
        source = root / '.github/agents/nexter.agent.md'
        source.parent.mkdir(parents=True)
        data = {'name': 'nexter', 'description': 'Quoted "name" and \\ path', 'tools': ['read', 'edit', 'execute']}
        source.write_text('---\n' + yaml.safe_dump(data) + '---\n\nPreserve separator:\n\n---\nRead .agents/skills/sample/SKILL.md. Literal triple quote: \'\'\'\n')
        return source

    def test_cursor_frontmatter_and_body_separator(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.fixture(root)
            outputs = expected_adapters(root, 'cursor')
            text = next(iter(outputs.values()))
            self.assertTrue(text.startswith('---\n'))
            self.assertEqual(yaml.safe_load(text.split('---', 2)[1])['name'], 'nexter')
            self.assertIn('Preserve separator:\n\n---\n', text)
            self.assertIn('Generated from .github/agents/nexter.agent.md', text)

    def test_codex_escaping_and_canonical_provenance(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.fixture(root)
            text = next(iter(expected_adapters(root, 'codex').values()))
            data = tomllib.loads(text)
            self.assertIn("Literal triple quote: '''", data['developer_instructions'])
            self.assertIn('~/.agents/skills/sample', data['developer_instructions'])
            self.assertIn('.github/agents/nexter.agent.md', text)
            self.assertNotIn('Generated from .opencode', text)

    def test_missing_stale_orphan_are_distinct_and_check_does_not_write(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.fixture(root)
            self.assertEqual(generate(root, 'cursor', True)[0]['code'], 'adapter-missing')
            self.assertFalse((root / '.cursor').exists())
            self.assertEqual(generate(root, 'cursor'), [])
            self.assertEqual(generate(root, 'cursor', True), [])
            output = root / '.cursor/agents/nexter.md'
            output.write_text(output.read_text() + 'tampered')
            orphan = output.with_name('orphan.md'); orphan.write_text('user data')
            codes = {d['code'] for d in generate(root, 'cursor', True)}
            self.assertEqual(codes, {'adapter-stale', 'adapter-orphan'})
            self.assertEqual(orphan.read_text(), 'user data')

    def test_opencode_works_with_no_cursor_directory(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.fixture(root)
            text = next(iter(expected_adapters(root, 'opencode').values()))
            self.assertNotIn('.cursor', text)
            self.assertIn('~/.agents/skills', text)
            data = yaml.safe_load(text.split('---', 2)[1])
            self.assertEqual(data['permission']['task'], 'deny')
            self.assertEqual(data['permission']['bash'], 'allow')
            self.assertFalse((root / '.cursor').exists())

    def test_duplicate_source_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); source = self.fixture(root)
            source.write_text('---\nname: nexter\nname: other\ndescription: duplicate\n---\n')
            with self.assertRaises(ValueError):
                expected_adapters(root, 'cursor')

if __name__ == '__main__':
    unittest.main()
