import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from library_validation import read_skill, validate_repository


HEADINGS = """# Sample
## When To Use
Use this for the fixture.
## Inputs To Collect First
Request.
## Procedure
Do it.
## Completion Checks
Check it.
## References
See [Guide](references/guide.md).
"""


def skill_text(name="sample", description="A sample skill.", extra="", body=HEADINGS):
    return f"---\nname: {name}\ndescription: {description}\n{extra}---\n{body}"


def empty_catalog(*names):
    return {
        "schema_version": 1,
        "skills": {
            name: {
                "applicability": {"scope": "general", "notes": "Synthetic fixture."},
                "required_peers": [],
                "optional_companions": [],
                "verification": {key: None for key in ("packaging", "discovery", "source_review", "behavior")},
            }
            for name in names
        },
    }


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.skills = self.repo / ".agents" / "skills"
        self.skills.mkdir(parents=True)

    def add_skill(self, name="sample", text=None, resources=True):
        folder = self.skills / name
        folder.mkdir(parents=True)
        if text is None:
            text = skill_text(name=name)
        (folder / "SKILL.md").write_text(text, encoding="utf-8")
        if resources:
            (folder / "references").mkdir()
            (folder / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
        return folder

    def write_catalog(self, catalog=None):
        if catalog is None:
            catalog = empty_catalog(*(p.name for p in self.skills.iterdir() if p.is_dir()))
        (self.repo / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

    def codes(self, **kwargs):
        return [item["code"] for item in validate_repository(self.repo, **kwargs)]

    def test_read_skill_supports_quoted_multiline_yaml_and_crlf(self):
        path = self.repo / "SKILL.md"
        path.write_bytes((
            '---\nname: sample\ndescription: >-\n  first line\n  second line\n'
            'metadata:\n  owner: "human"\n---\n# Body\n'
        ).replace("\n", "\r\n").encode())
        result = read_skill(path)
        self.assertEqual(result["metadata"], {"owner": "human"})
        self.assertEqual(result["description"], "first line second line")
        self.assertEqual(result["body"], "# Body\r\n")

    def test_read_skill_rejects_bad_yaml_and_duplicate_keys(self):
        path = self.repo / "SKILL.md"
        for frontmatter in (
            "---\nname: [unterminated\n---\n",
            "---\nname: one\nname: two\n---\n",
            "---\n- scalar\n---\n",
        ):
            path.write_text(frontmatter, encoding="utf-8")
            with self.subTest(frontmatter=frontmatter), self.assertRaises(ValueError):
                read_skill(path)

    def test_valid_repository_and_no_writes(self):
        self.add_skill()
        self.write_catalog()
        before = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob("*") if p.is_file()}
        self.assertEqual(validate_repository(self.repo), [])
        after = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob("*") if p.is_file()}
        self.assertEqual(after, before)

    def test_metadata_types_name_match_description_limit_and_extensions(self):
        self.add_skill("sample", skill_text(
            name="different", description="x" * 1025,
            extra="user-invocable: false\ndisable-model-invocation: true\npaths: [one, 2]\ncustom-field: yes\n",
        ))
        self.write_catalog()
        codes = self.codes()
        self.assertIn("name-folder-mismatch", codes)
        self.assertIn("invalid-description", codes)
        self.assertIn("invalid-field-type", codes)
        self.assertIn("invocation-flags", codes)
        self.assertIn("unknown-extension", codes)

    def test_nonstring_frontmatter_key_is_an_error(self):
        self.add_skill(text="---\nname: sample\ndescription: Valid.\n3: value\n---\n" + HEADINGS)
        self.write_catalog()
        self.assertIn("invalid-field-name", self.codes())

    def test_missing_relative_resource_is_error(self):
        body = HEADINGS.replace("references/guide.md", "references/missing.md")
        self.add_skill(text=skill_text(body=body))
        self.write_catalog()
        diagnostic = next(d for d in validate_repository(self.repo) if d["code"] == "missing-reference")
        self.assertEqual(diagnostic["severity"], "error")

    def test_malformed_link_url_is_reported_without_crashing(self):
        body = HEADINGS.replace("[Guide](references/guide.md)", "[bad](https://[broken)")
        self.add_skill(text=skill_text(body=body))
        self.write_catalog()
        self.assertIn("invalid-reference", self.codes())

    def test_fenced_code_links_are_ignored_and_headings_are_style_only(self):
        body = "# Sample\n## Procedure\n`[inline](absent.md)`\n```md\n[missing](absent.md)\n## When To Use\n```\n"
        self.add_skill(text=skill_text(body=body))
        self.write_catalog()
        diagnostics = validate_repository(self.repo)
        self.assertNotIn("missing-reference", [d["code"] for d in diagnostics])
        heading = next(d for d in diagnostics if d["code"] == "heading-convention")
        self.assertEqual(heading["severity"], "warning")

    def test_catalog_shape_inventory_peers_and_required_cycle(self):
        self.add_skill("one")
        self.add_skill("two")
        catalog = empty_catalog("one", "two")
        catalog["skills"]["one"]["required_peers"] = ["two"]
        catalog["skills"]["two"]["required_peers"] = ["one"]
        catalog["skills"]["two"]["optional_companions"] = ["missing"]
        self.write_catalog(catalog)
        codes = self.codes()
        self.assertIn("catalog-required-cycle", codes)
        self.assertIn("catalog-unknown-peer", codes)
        self.write_catalog({"skills": []})
        self.assertIn("invalid-catalog-shape", self.codes())

    def test_boolean_schema_version_is_rejected(self):
        self.add_skill()
        catalog = empty_catalog("sample")
        catalog["schema_version"] = True
        self.write_catalog(catalog)
        self.assertIn("invalid-catalog-shape", self.codes())

    def test_openai_yaml_diagnostics_are_client_scoped(self):
        folder = self.add_skill()
        config_dir = folder / "agents"
        config_dir.mkdir()
        (config_dir / "openai.yaml").write_text("policy: yes\n", encoding="utf-8")
        self.write_catalog()
        item = next(d for d in validate_repository(self.repo) if d["code"] == "invalid-agent-config")
        self.assertEqual(item["category"], "client")

    def test_optional_cycles_are_allowed_and_requested_unknown_is_reported(self):
        self.add_skill("one")
        self.add_skill("two")
        catalog = empty_catalog("one", "two")
        catalog["skills"]["one"]["optional_companions"] = ["two"]
        catalog["skills"]["two"]["optional_companions"] = ["one"]
        self.write_catalog(catalog)
        codes = self.codes(names=["one", "not-here"])
        self.assertNotIn("catalog-required-cycle", codes)
        self.assertIn("unknown-skill", codes)

    def test_directory_without_skill_file_is_outside_inventory(self):
        self.add_skill()
        (self.skills / "planning-only").mkdir()
        self.write_catalog()
        diagnostics = validate_repository(self.repo)
        self.assertNotIn("catalog-missing-skill", [d["code"] for d in diagnostics])
        self.assertIn("non-skill-directory", [d["code"] for d in diagnostics])

    def test_catalog_verification_evidence_requires_valid_revision_status_date_reference(self):
        self.add_skill()
        catalog = empty_catalog("sample")
        catalog["skills"]["sample"]["verification"]["behavior"] = {
            "revision": "short", "status": "unknown", "date": "2026-02-30", "reference": " "
        }
        self.write_catalog(catalog)
        self.assertIn("catalog-invalid-evidence", self.codes())


if __name__ == "__main__":
    unittest.main()
