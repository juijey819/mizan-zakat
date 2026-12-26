"""Regression for the unsupported Git Bash + Windows Python entry points.

Run with Windows Python: python -m evaluation.test_bootstrap_windows
This does not exercise Pellet or mark any acceptance test PASS.
"""
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == "nt", "Requires Windows Python and Git Bash")
class BootstrapWindows(unittest.TestCase):
    def test_entry_points_fail_with_actionable_platform_message(self):
        bash = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        self.assertTrue(bash.is_file(), "Install Git Bash to run this regression")
        records = []
        for entry in ("run", "test"):
            with self.subTest(entry=entry):
                reply = subprocess.run(
                    [str(bash), "-c", f"bash {entry}"], cwd=ROOT,
                    capture_output=True, text=True, timeout=30,
                )
                records.append(dict(command=f"bash {entry}", exit_code=reply.returncode,
                                    stdout=reply.stdout, stderr=reply.stderr))
                self.assertEqual(reply.returncode, 1)
                self.assertIn("Python POSIX", reply.stderr)
                self.assertIn("WSL 2", reply.stderr)
                self.assertNotIn("No such file or directory", reply.stderr)
        folder = ROOT / "evaluation/recovery-2026-12-14"
        folder.mkdir(exist_ok=True)
        (folder / "bootstrap-regression.json").write_text(
            json.dumps(dict(status="PASS", scope="Windows bootstrap guard only", commands=records),
                       ensure_ascii=False, indent=2), encoding="utf-8",
        )


if __name__ == "__main__":
    unittest.main()
