"""Unit fixtures for safe, preview-first skill and client adapter installation."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from library_install import apply_plan, inspect_links, plan_install  # noqa: E402


def make_repo(root: Path) -> tuple[Path, dict]:
    names = (
        "alpha", "beta", "extra", "edd-loop", "nextjs-ssg", "nextjs-intl",
        "nextjs-tailwind-seo", "typescript-7",
    )
    for name in names:
        directory = root / ".agents/skills" / name
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: fixture\n---\n# {name}\n", encoding="utf-8"
        )
    for directory, filename, contents in (
        (".codex/agents", "edd_verifier.toml", 'name = "edd_verifier"\n'),
        (".codex/agents", "nexter.toml", 'name = "nexter"\n'),
        (".cursor/agents", "nexter.md", "---\nname: nexter\n---\n"),
        (".opencode/agents", "nexter.md", "---\nname: nexter\n---\n"),
        (".opencode/agents", "edd-luna-worker.md", "---\nname: edd-luna-worker\n---\n"),
        (".opencode/commands", "edd-loop.md", "# EDD Loop\n"),
    ):
        source = root / directory / filename
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(contents, encoding="utf-8")
    skills = {name: {"required_peers": [], "optional_companions": []} for name in names}
    skills["alpha"] = {"required_peers": ["beta"], "optional_companions": ["extra"]}
    catalog = {"schema_version": 1, "skills": skills}
    (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
    return root, catalog


class InstallPlanTests(unittest.TestCase):
    def test_required_closure_is_topological_and_optional_peers_are_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            items = plan_install(repo, catalog, ["alpha"], home)
            self.assertEqual([Path(item["source"]).name for item in items], ["beta", "alpha"])
            self.assertEqual([item["status"] for item in items], ["create", "create"])
            self.assertFalse(home.exists())

    def test_required_peer_cycle_and_unknown_name_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            catalog["skills"]["beta"]["required_peers"] = ["alpha"]
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, ["alpha"], home)
            catalog["skills"]["beta"]["required_peers"] = []
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, ["unknown"], home)
            self.assertFalse(home.exists())

    def test_client_agent_pairing_and_sources_are_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, [], home, clients=["codex"])
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, [], home, agents=["nexter"])
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, [], home, clients=["codex", "cursor", "opencode"], agents=["nexter"])
            shared = home / ".agents/skills"
            shared.mkdir(parents=True)
            for dependency in ("nextjs-ssg", "nextjs-intl", "nextjs-tailwind-seo", "typescript-7"):
                (shared / dependency).symlink_to(repo / ".agents/skills" / dependency, target_is_directory=True)
            items = plan_install(repo, catalog, [], home, clients=["codex", "cursor", "opencode"], agents=["nexter"])
            self.assertEqual(len(items), 3)
            self.assertEqual({item["kind"] for item in items}, {"agent"})
            self.assertEqual({Path(item["destination"]).suffix for item in items}, {".toml", ".md"})
            self.assertFalse((home / ".codex").exists())
            self.assertFalse((home / ".cursor").exists())
            self.assertFalse((home / ".config").exists())
            (shared / "edd-loop").symlink_to(repo / ".agents/skills/edd-loop", target_is_directory=True)
            verifier = plan_install(repo, catalog, [], home, clients=["codex"], agents=["edd_verifier"])
            self.assertIn("edd_verifier.toml", verifier[0]["source"])

    def test_special_opencode_adapter_is_supported_only_when_selected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            items = plan_install(repo, catalog, ["edd-loop"], Path(td) / "home", clients=["opencode"], agents=["edd-luna-worker"])
            adapter = next(item for item in items if item["kind"] == "agent")
            self.assertIn("edd-luna-worker.md", adapter["source"])

    def test_codex_verifier_identifier_and_dependency_are_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, [], home, clients=["codex"], agents=["edd_verifier"])
            items = plan_install(repo, catalog, ["edd-loop"], home, clients=["codex"], agents=["edd_verifier"])
            verifier = next(item for item in items if item["kind"] == "agent")
            self.assertEqual(Path(verifier["destination"]), home / ".codex/agents/edd_verifier.toml")

    def test_opencode_edd_loop_command_is_explicit_and_uses_client_root(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            items = plan_install(repo, catalog, ["edd-loop"], home, clients=["opencode"], agents=["edd-loop"])
            command = next(item for item in items if item["kind"] == "command")
            self.assertEqual(Path(command["destination"]), home / ".config/opencode/commands/edd-loop.md")
            self.assertTrue(Path(command["source"]).is_file())

    def test_unsafe_name_unresolved_source_and_relative_paths_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            for name in ("../outside", ".", "Upper"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    plan_install(repo, catalog, [name], home)
            with self.assertRaises(ValueError):
                plan_install(Path("relative"), catalog, ["alpha"], home)
            catalog["skills"]["alpha"]["required_peers"] = ["not-present"]
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, ["alpha"], home)
            self.assertFalse(home.exists())

    def test_source_symlink_cannot_escape_repo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, catalog = make_repo(base / "repo")
            outside = base / "outside"
            outside.mkdir()
            (outside / "SKILL.md").write_text("outside", encoding="utf-8")
            (repo / ".agents/skills/alpha").rename(repo / ".agents/skills/alpha-real")
            (repo / ".agents/skills/alpha").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, ["alpha"], base / "home")


class InstallApplyTests(unittest.TestCase):
    def test_apply_creates_symlink_then_reports_already_linked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            plan = plan_install(repo, catalog, ["alpha"], home)
            applied = apply_plan(plan)
            self.assertEqual([item["status"] for item in applied], ["created", "created"])
            again = plan_install(repo, catalog, ["alpha"], home)
            self.assertEqual([item["status"] for item in again], ["already-linked", "already-linked"])
            self.assertEqual([item["status"] for item in apply_plan(again)], ["already-linked", "already-linked"])

    def test_conflict_preflight_prevents_all_writes_and_preserves_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            conflict = home / ".agents/skills/alpha"
            conflict.mkdir(parents=True)
            marker = conflict / "keep.txt"
            marker.write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                apply_plan(plan_install(repo, catalog, ["alpha"], home))
            self.assertFalse((home / ".agents/skills/beta").exists())
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_symlinked_ancestor_and_forged_destination_escape_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, catalog = make_repo(base / "repo")
            home = base / "home"
            home.mkdir()
            outside = base / "outside"
            outside.mkdir()
            (home / ".agents").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                plan_install(repo, catalog, ["alpha"], home)

            other_home = base / "other-home"
            plan = plan_install(repo, catalog, ["alpha"], other_home)
            plan[0]["destination"] = str(base / "outside" / "unrelated")
            with self.assertRaises(ValueError):
                apply_plan(plan)

    def test_apply_rechecks_destination_changed_after_preview(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo, catalog = make_repo(Path(td) / "repo")
            home = Path(td) / "home"
            plan = plan_install(repo, catalog, ["alpha"], home)
            changed = Path(plan[1]["destination"])
            changed.parent.mkdir(parents=True)
            changed.write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                apply_plan(plan)
            self.assertFalse(Path(plan[0]["destination"]).exists())
            self.assertEqual(changed.read_text(encoding="utf-8"), "keep")

    def test_apply_refuses_source_replaced_after_preview_before_any_destination_write(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, catalog = make_repo(base / "repo")
            home = base / "home"
            plan = plan_install(repo, catalog, ["alpha"], home)
            source = repo / ".agents/skills/alpha"
            outside = base / "outside"
            outside.mkdir()
            (outside / "SKILL.md").write_text("outside", encoding="utf-8")
            source.rename(repo / ".agents/skills/alpha-original")
            source.symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                apply_plan(plan)
            self.assertFalse(home.exists())

    def test_apply_refuses_skill_payload_replacement_after_preview(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, catalog = make_repo(base / "repo")
            home = base / "home"
            plan = plan_install(repo, catalog, ["alpha"], home)
            payload = repo / ".agents/skills/alpha/SKILL.md"
            payload.unlink()
            external = base / "external-skill.md"
            external.write_text("external", encoding="utf-8")
            payload.symlink_to(external)
            with self.assertRaises(ValueError):
                apply_plan(plan)
            self.assertFalse(home.exists())

    def test_apply_refuses_in_repo_source_replacement_and_source_root_swap(self) -> None:
        for swap_root in (False, True):
            with self.subTest(swap_root=swap_root), tempfile.TemporaryDirectory() as td:
                base = Path(td)
                repo, catalog = make_repo(base / "repo")
                home = base / "home"
                plan = plan_install(repo, catalog, ["alpha"], home)
                source_root = repo / ".agents/skills"
                if swap_root:
                    source_root.rename(repo / ".agents/skills-original")
                    outside = base / "replacement-skills"
                    outside.mkdir()
                    (outside / "alpha").mkdir()
                    (outside / "alpha/SKILL.md").write_text("replacement", encoding="utf-8")
                    source_root.symlink_to(outside, target_is_directory=True)
                else:
                    source = source_root / "beta"
                    source.rename(source_root / "beta-original")
                    source.mkdir()
                    (source / "SKILL.md").write_text("replacement", encoding="utf-8")
                with self.assertRaises(ValueError):
                    apply_plan(plan)
                self.assertFalse(home.exists())


class LinkInspectionTests(unittest.TestCase):
    def test_inspection_reports_owned_dangling_duplicate_and_legacy_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, _ = make_repo(base / "repo")
            home = base / "home"
            skill_root = home / ".agents/skills"
            skill_root.mkdir(parents=True)
            owned_source = repo / ".agents/skills/alpha"
            (skill_root / "alpha").symlink_to(owned_source, target_is_directory=True)
            (skill_root / "alpha-copy").symlink_to(owned_source, target_is_directory=True)
            (skill_root / "missing").symlink_to(repo / "does-not-exist")
            (skill_root / "legacy").mkdir()
            claude_root = home / ".claude/skills"
            claude_root.mkdir(parents=True)
            (claude_root / "edd-loop").symlink_to(repo / ".agents/skills/edd-loop", target_is_directory=True)
            gemini_root = home / ".gemini/config/plugins"
            gemini_root.mkdir(parents=True)
            (gemini_root / "sample-plugin").symlink_to(repo / ".agents/skills/alpha", target_is_directory=True)
            vscode_root = home / "Library/Application Support/Code/User/prompts/agents"
            vscode_root.mkdir(parents=True)
            (vscode_root / "nexter").symlink_to(repo / ".github/agents", target_is_directory=True)
            before = sorted(p.name for p in skill_root.iterdir())
            items = inspect_links(repo, home)
            by_name = {Path(item["path"]).name: item for item in items}
            self.assertTrue(by_name["alpha"]["owned"])
            self.assertTrue(by_name["alpha-copy"]["duplicate_target"])
            self.assertEqual(by_name["alpha"]["proposed_action"], "retain-owned")
            self.assertEqual(by_name["alpha-copy"]["proposed_action"], "remove-duplicate-owned")
            self.assertTrue(by_name["missing"]["dangling"])
            self.assertEqual(by_name["missing"]["proposed_action"], "remove-dangling-owned")
            self.assertFalse(by_name["legacy"]["is_symlink"])
            claude = next(item for item in items if item["path"] == str(claude_root / "edd-loop"))
            self.assertTrue(claude["legacy"])
            self.assertEqual(claude["proposed_action"], "remove-owned-legacy")
            self.assertTrue(any(item["path"] == str(gemini_root / "sample-plugin") and item["legacy"] for item in items))
            self.assertTrue(any(item["path"] == str(vscode_root / "nexter") for item in items))
            self.assertEqual(sorted(p.name for p in skill_root.iterdir()), before)

    def test_legacy_only_duplicate_skill_links_are_all_proposed_for_removal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            repo, _ = make_repo(base / "repo")
            home = base / "home"
            target = repo / ".agents/skills/alpha"
            claude = home / ".claude/skills"
            vibe = home / ".vibe/skills"
            claude.mkdir(parents=True)
            vibe.mkdir(parents=True)
            (claude / "alpha").symlink_to(target, target_is_directory=True)
            (vibe / "alpha").symlink_to(target, target_is_directory=True)
            items = inspect_links(repo, home)
            self.assertEqual({item["proposed_action"] for item in items}, {"remove-owned-legacy"})


if __name__ == "__main__":
    unittest.main()
