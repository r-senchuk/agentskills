"""Offline tests of the Codex verifier launch boundary."""

import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / ".agents/skills/edd-loop/scripts/codex_verify.py"
SPEC = importlib.util.spec_from_file_location("codex_verify", SCRIPT)
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)


class CodexVerifierTests(unittest.TestCase):
    def run_packet(self, cli):
        with tempfile.TemporaryDirectory() as directory:
            packet = Path(directory) / "packet.txt"
            packet.write_text("Candidate A, fixture evidence.", encoding="utf-8")
            argv = [str(SCRIPT), "--packet", str(packet), "--model", "gpt-6.2-sol", "--effort", "high"]
            output = io.StringIO()
            with patch.object(sys, "argv", argv), patch.object(verify.subprocess, "run", side_effect=cli) as run:
                with contextlib.redirect_stdout(output):
                    status = verify.main()
            return status, output.getvalue(), run.call_count

    def test_denied_sandbox_start_blocks_submission(self):
        def cli(command, **_):
            self.assertEqual(command[1], "sandbox")
            raise subprocess.CalledProcessError(1, command)

        status, output, calls = self.run_packet(cli)
        self.assertEqual((status, calls), (2, 1))
        self.assertTrue(output.startswith("BLOCKED\n"))

    def test_unexpected_write_blocks_even_when_probe_reports_denial(self):
        def cli(command, **_):
            self.assertEqual(command[1], "sandbox")
            workspace = Path(command[command.index("-C") + 1])
            (workspace / "write.txt").write_text("unintended effect", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, "read allowed; write denied\n")

        status, output, calls = self.run_packet(cli)
        self.assertEqual((status, calls), (2, 1))
        self.assertIn("did not demonstrate", output)

    def test_acceptance_run_uses_separate_read_only_root_and_exact_model(self):
        def cli(command, **options):
            workspace = Path(command[command.index("-C") + 1])
            self.assertEqual((workspace / "read.txt").read_text(), "edd-sandbox-check")
            if command[1] == "sandbox":
                return subprocess.CompletedProcess(command, 0, "read allowed; write denied\n")

            self.assertEqual(command[1], "exec")
            self.assertIn('default_permissions=":read-only"', command)
            self.assertIn('approval_policy="never"', command)
            self.assertIn("--ignore-user-config", command)
            self.assertIn("--ephemeral", command)
            self.assertIn("agents.enabled=false", command)
            self.assertIn("skills.include_instructions=false", command)
            for feature in ("shell_tool", "apps", "plugins", "hooks", "request_permissions_tool"):
                self.assertEqual(command[command.index(feature) - 1], "--disable")
            self.assertEqual(command[command.index("--model") + 1], "gpt-6.2-sol")
            self.assertIn('model_reasoning_effort="high"', command)
            self.assertIn("Candidate A, fixture evidence.", options["input"])
            output = Path(command[command.index("--output-last-message") + 1])
            output.write_text("INCOMPLETE\nOne required check failed.\n", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)

        status, output, calls = self.run_packet(cli)
        self.assertEqual((status, calls), (1, 2))
        self.assertEqual(output, "INCOMPLETE\nOne required check failed.\n")

    def test_verdict_without_findings_cannot_pass(self):
        def cli(command, **_):
            if command[1] == "sandbox":
                return subprocess.CompletedProcess(command, 0, "read allowed; write denied\n")
            output = Path(command[command.index("--output-last-message") + 1])
            output.write_text("VERIFIED\n", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)

        status, output, calls = self.run_packet(cli)
        self.assertEqual((status, calls), (2, 2))
        self.assertTrue(output.startswith("BLOCKED\n"))
        self.assertIn("without supporting findings", output)
