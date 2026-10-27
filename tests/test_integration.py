"""Integration fixtures for the skill library's public entry points."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

from library_install import apply_plan, plan_install  # noqa: E402
from library_resolver import resolve_skill  # noqa: E402


def make_repo(root: Path) -> tuple[Path, dict]:
    """Create a tiny canonical repository with one required peer and one optional peer."""
    (root / ".agents/skills/main/references").mkdir(parents=True)
    (root / ".agents/skills/peer").mkdir(parents=True)
    (root / ".agents/skills/optional").mkdir(parents=True)
    (root / ".github/agents").mkdir(parents=True)
    main = root / ".agents/skills/main/SKILL.md"
    peer = root / ".agents/skills/peer/SKILL.md"
    optional = root / ".agents/skills/optional/SKILL.md"
    main.write_text("---\nname: main\ndescription: Main fixture skill.\n---\n# Main\n", encoding="utf-8")
    peer.write_text("---\nname: peer\ndescription: Required fixture peer.\n---\n# Peer\n", encoding="utf-8")
    optional.write_text("---\nname: optional\ndescription: Optional fixture peer.\n---\n# Optional\n", encoding="utf-8")
    catalog = {
        "schema_version": 1,
        "skills": {
            "main": {"applicability": {"scope": "general", "notes": "fixture"}, "required_peers": ["peer"], "optional_companions": ["optional"], "verification": {"packaging": None, "discovery": None, "source_review": None, "behavior": None}},
            "peer": {"applicability": {"scope": "general", "notes": "fixture"}, "required_peers": [], "optional_companions": [], "verification": {"packaging": None, "discovery": None, "source_review": None, "behavior": None}},
            "optional": {"applicability": {"scope": "general", "notes": "fixture"}, "required_peers": [], "optional_companions": [], "verification": {"packaging": None, "discovery": None, "source_review": None, "behavior": None}},
        },
    }
    (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
    return root, catalog


def cli(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "skill_library.py"), *args],
        cwd=cwd or REPO,
        text=True,
        capture_output=True,
        check=False,
    )


class ResolverIntegrationTests(unittest.TestCase):
    def test_resolves_from_explicit_installed_roots_without_using_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            installed = base / "installed"
            skill_file = installed / "sample" / "SKILL.md"
            skill_file.parent.mkdir(parents=True)
            skill_file.write_text("---\nname: sample\ndescription: fixture\n---\n", encoding="utf-8")
            cwd = base / "cwd" / "sample"
            cwd.mkdir(parents=True)
            (cwd / "SKILL.md").write_text("wrong", encoding="utf-8")
            self.assertEqual(resolve_skill("sample", roots=[installed]), skill_file.parent.resolve())

    def test_resolver_rejects_unsafe_name_and_missing_installed_skill(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises((ValueError, FileNotFoundError)):
                resolve_skill("../outside", roots=[Path(td)])
            with self.assertRaises((ValueError, FileNotFoundError)):
                resolve_skill("absent", roots=[Path(td)])


class InstallerIntegrationTests(unittest.TestCase):
    def test_preview_is_read_only_and_includes_required_but_not_optional_peers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            items = plan_install(repo, catalog, ["main"], home)
            self.assertFalse(home.exists(), "preview must not create even the destination home")
            sources = {Path(item["source"]).name for item in items}
            self.assertEqual(sources, {"main", "peer"})
            self.assertTrue(all(item["status"] == "create" for item in items))

    def test_apply_is_idempotent_for_same_canonical_source(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            first = apply_plan(plan_install(repo, catalog, ["main"], home))
            second = plan_install(repo, catalog, ["main"], home)
            self.assertTrue(first)
            self.assertTrue(second)
            self.assertTrue(all(item["status"] == "already-linked" for item in second))

    def test_conflict_prevents_any_apply_writes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            conflict = home / ".agents/skills/main"
            conflict.mkdir(parents=True)
            (conflict / "user-file").write_text("keep", encoding="utf-8")
            plan = plan_install(repo, catalog, ["main"], home)
            with self.assertRaises(ValueError):
                apply_plan(plan)
            self.assertFalse((home / ".agents/skills/peer").exists())
            self.assertEqual((conflict / "user-file").read_text(encoding="utf-8"), "keep")

    def test_cli_apply_conflict_is_actual_error_and_preserves_all_paths(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, _ = make_repo(base / "repo")
            home = base / "home"
            conflict = home / ".agents/skills/main"
            conflict.mkdir(parents=True)
            marker = conflict / "user-file"
            marker.write_text("keep", encoding="utf-8")
            result = cli(
                "--repo", str(repo), "--json", "install", "main",
                "--home", str(home), "--apply",
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertTrue(payload["diagnostics"])
            self.assertFalse((home / ".agents/skills/peer").exists())
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_symlinked_destination_ancestor_outside_home_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, catalog = make_repo(base / "repo")
            home = base / "home"
            outside = base / "outside"
            home.mkdir()
            outside.mkdir()
            (home / ".agents").symlink_to(outside, target_is_directory=True)
            with self.assertRaises((ValueError, OSError)):
                plan_install(repo, catalog, ["main"], home)

    def test_cli_json_contract_and_actual_error_exit_status(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, _ = make_repo(Path(td) / "repo")
            listed = cli("--repo", str(repo), "--json", "list")
            self.assertEqual(listed.returncode, 0, listed.stderr)
            payload = json.loads(listed.stdout)
            self.assertEqual(payload["command"], "list")
            self.assertTrue(payload["ok"])
            self.assertIsInstance(payload["diagnostics"], list)
            self.assertIsInstance(payload["items"], list)

            invalid = cli("--repo", str(repo), "--json", "install", "missing", "--home", str(Path(td) / "home"))
            self.assertEqual(invalid.returncode, 2, invalid.stderr)
            error_payload = json.loads(invalid.stdout)
            self.assertFalse(error_payload["ok"])
            self.assertTrue(error_payload["diagnostics"])

    def test_migration_preview_cli_does_not_mutate_fixture_home(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, _ = make_repo(base / "repo")
            home = base / "home"
            result = cli("--repo", str(repo), "--json", "migration-preview", "--home", str(home))
            self.assertEqual(result.returncode, 0, result.stderr)
            json.loads(result.stdout)
            self.assertFalse(home.exists())

    def test_retired_bootstrap_refuses_broad_mutation_and_leaves_home_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td) / "home"
            env = dict(os.environ, HOME=str(home))
            result = subprocess.run(
                [str(REPO / "scripts/setup-copilot-globals.sh")],
                cwd=REPO,
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("retired", result.stdout.lower())
            self.assertIn("No changes were made", result.stdout)
            self.assertFalse(home.exists())
            # The frozen legacy adapter remains available for old links.
            legacy = REPO / ".claude/skills/edd-loop.md"
            self.assertTrue(legacy.is_file())
            self.assertTrue(legacy.read_bytes())


if __name__ == "__main__":
    unittest.main()
