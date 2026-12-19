"""Negative and boundary fixtures for validation, install paths, and policy preservation."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from library_install import plan_install  # noqa: E402
from library_validation import read_skill, validate_repository  # noqa: E402


def skill_frontmatter(name: str = "sample", extra: str = "") -> str:
    return f"---\nname: {name}\ndescription: A test skill.\n{extra}---\n# Sample\n"


def fixture_repo(root: Path, names: tuple[str, ...] = ("sample",)) -> Path:
    (root / ".agents/skills").mkdir(parents=True)
    for name in names:
        folder = root / ".agents/skills" / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(skill_frontmatter(name), encoding="utf-8")
    (root / ".github/agents").mkdir(parents=True)
    skills = {
        name: {
            "applicability": {"scope": "general", "notes": "fixture"},
            "required_peers": [],
            "optional_companions": [],
            "verification": {"packaging": None, "discovery": None, "source_review": None, "behavior": None},
        }
        for name in names
    }
    (root / "catalog.json").write_text(json.dumps({"schema_version": 1, "skills": skills}), encoding="utf-8")
    return root


def has_error(diagnostics: list[dict]) -> bool:
    return any(item.get("severity") == "error" for item in diagnostics)


class ValidationAdversarialTests(unittest.TestCase):
    def test_duplicate_yaml_key_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "SKILL.md"
            path.write_text("---\nname: sample\nname: other\ndescription: Duplicate key.\n---\n# Sample\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_skill(path)

    def test_wrong_frontmatter_types_are_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = fixture_repo(Path(td))
            skill = repo / ".agents/skills/sample/SKILL.md"
            skill.write_text("---\nname: [not, a, string]\ndescription: 12\n---\n# Sample\n", encoding="utf-8")
            diagnostics = validate_repository(repo)
            self.assertTrue(has_error(diagnostics), diagnostics)

    def test_catalog_required_peer_cycle_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = fixture_repo(Path(td), ("alpha", "beta"))
            catalog_path = repo / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            catalog["skills"]["alpha"]["required_peers"] = ["beta"]
            catalog["skills"]["beta"]["required_peers"] = ["alpha"]
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
            diagnostics = validate_repository(repo)
            self.assertTrue(has_error(diagnostics), diagnostics)

    def test_optional_companion_cycle_is_not_a_required_dependency_cycle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = fixture_repo(Path(td), ("alpha", "beta"))
            catalog_path = repo / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            catalog["skills"]["alpha"]["optional_companions"] = ["beta"]
            catalog["skills"]["beta"]["optional_companions"] = ["alpha"]
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
            diagnostics = validate_repository(repo)
            self.assertFalse(any(item.get("severity") == "error" and "cycle" in str(item).lower() for item in diagnostics), diagnostics)

    def test_missing_nested_markdown_reference_is_diagnosed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = fixture_repo(Path(td))
            skill = repo / ".agents/skills/sample/SKILL.md"
            skill.write_text(skill_frontmatter(extra="") + "\n[Missing](references/deep/contracts.md)\n", encoding="utf-8")
            diagnostics = validate_repository(repo)
            self.assertTrue(has_error(diagnostics), diagnostics)

    def test_catalog_shape_errors_do_not_crash_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = fixture_repo(Path(td))
            (repo / "catalog.json").write_text('{"schema_version": "one", "skills": []}', encoding="utf-8")
            diagnostics = validate_repository(repo)
            self.assertIsInstance(diagnostics, list)
            self.assertTrue(has_error(diagnostics), diagnostics)


class InstallerAdversarialTests(unittest.TestCase):
    def test_path_traversal_names_are_rejected_before_destination_creation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = fixture_repo(root / "repo")
            catalog = json.loads((repo / "catalog.json").read_text(encoding="utf-8"))
            home = root / "home"
            with self.assertRaises((ValueError, KeyError)):
                plan_install(repo, catalog, ["../outside"], home)
            self.assertFalse(home.exists())


class EddPolicyFixtureTests(unittest.TestCase):
    def test_edd_explicit_activation_and_readonly_adapter_metadata(self) -> None:
        import tomllib
        import yaml

        skill = REPO / ".agents/skills/edd-loop"
        policy = yaml.safe_load((skill / "agents/openai.yaml").read_text())
        self.assertIs(policy["policy"]["allow_implicit_invocation"], False)
        codex = tomllib.loads((REPO / ".codex/agents/edd_verifier.toml").read_text())
        self.assertNotIn("sandbox_mode", codex)
        self.assertIn("developer_instructions", codex)
        for feature in ("shell_tool", "apps", "plugins", "memories", "request_permissions_tool"):
            self.assertIs(codex["features"][feature], False)
        opencode_path = REPO / ".opencode/agents/edd-sol-verifier.md"
        opencode = yaml.safe_load(opencode_path.read_text().split("---", 2)[1])
        for tool in ("bash", "edit", "task"):
            with self.subTest(tool=tool):
                self.assertIs(opencode["tools"][tool], False)
        self.assertEqual(opencode["permission"]["bash"], "deny")
        self.assertEqual(opencode["permission"]["edit"], "deny")

    def test_canonical_edd_policy_anchors_remain_present(self) -> None:
        text = (REPO / ".agents/skills/edd-loop/SKILL.md").read_text(encoding="utf-8")
        models = (REPO / ".agents/skills/edd-loop/references/models-and-clients.md").read_text(encoding="utf-8")
        normalized = " ".join((text + models).lower().split())
        # Packaging anchors across progressive references, not behavior proof.
        required_policy = (
            "no fallback, model substitution, or automatic retry on another model is allowed",
            "an unavailable exact model is `blocked`",
            "the verifier is read-only and may not delegate",
            "at most two independent built-in workers",
            "at or below 400 tokens",
        )
        for anchor in required_policy:
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, normalized)


if __name__ == "__main__":
    unittest.main()
