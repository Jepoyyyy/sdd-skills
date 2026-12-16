"""Regression tests for wf_cli.py (stdlib unittest).

Run: python3 -m unittest discover -s tests -v   (from the plugin root)
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parent.parent / "scripts" / "wf_cli.py"

COVERAGE_HEADER = (
    "## Knowledge Coverage\n\n"
    "| ID | Dimension | Status | Decisions |\n|---|---|---|---|\n"
)


def discovery_log(status: str, coverage_rows: list[tuple[str, str, str]]) -> str:
    rows = "".join(f"| `{kid}` | {dim} | `{st}` | `D-001` |\n" for kid, dim, st in coverage_rows)
    return (
        "# Discovery Log: `demo`\n\n"
        f"- **Status**: `{status}`\n\n"
        "## Decision Index\n\n"
        "| ID | Decision Summary | Rationale | Status |\n|---|---|---|---|\n"
        "| `D-001` | Use Stripe | Fast MVP | `ACTIVE` |\n\n"
        + COVERAGE_HEADER
        + rows
    )


class WfCliDiscoveryGateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="wf-cli-test-"))
        self.run_cli("init", "demo")
        self.wf_dir = self.root / "docs" / "workflows" / "demo"

    def tearDown(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)

    def run_cli(self, *args: str, expect: int = 0) -> str:
        proc = subprocess.run(
            [sys.executable, str(CLI), *args, "--root", str(self.root)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proc.returncode, expect,
            f"args={args}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        return proc.stdout + proc.stderr

    def write_log(self, status: str, rows: list[tuple[str, str, str]]) -> None:
        (self.wf_dir / "01-discovery-log.md").write_text(discovery_log(status, rows), encoding="utf-8")

    def stage(self, name: str) -> str:
        return json.loads((self.wf_dir / "state.json").read_text())["stages"][name]

    # --- index must not auto-complete an unfinished discovery (issue #1) ---
    def test_index_does_not_mark_draft_discovery_done(self) -> None:
        self.write_log("DRAFT", [("K-01", "Problem", "RESOLVED"), ("K-02", "Actors", "OPEN")])
        out = self.run_cli("index", "demo")
        self.assertEqual(self.stage("discover"), "in_progress")
        self.assertIn("DISCOVERY: DRAFT", out)
        self.assertIn("K-02", out)

    def test_index_does_not_mark_final_with_open_coverage_done(self) -> None:
        self.write_log("FINAL", [("K-01", "Problem", "RESOLVED"), ("K-03", "Scope", "OPEN")])
        self.run_cli("index", "demo")
        self.assertEqual(self.stage("discover"), "in_progress")

    def test_index_marks_complete_discovery_done(self) -> None:
        self.write_log("FINAL", [("K-01", "Problem", "RESOLVED"), ("K-02", "Actors", "N/A")])
        out = self.run_cli("index", "demo")
        self.assertEqual(self.stage("discover"), "done")
        self.assertIn("DISCOVERY: FINAL", out)

    # --- set-stage must refuse to close an incomplete discovery ---
    def test_set_stage_discover_done_refused_when_open(self) -> None:
        self.write_log("DRAFT", [("K-01", "Problem", "OPEN")])
        out = self.run_cli("set-stage", "demo", "discover", "done", expect=2)
        self.assertIn("K-01", out)
        self.assertNotEqual(self.stage("discover"), "done")

    def test_set_stage_discover_done_allowed_when_complete(self) -> None:
        self.write_log("FINAL", [("K-01", "Problem", "RESOLVED")])
        self.run_cli("set-stage", "demo", "discover", "done")
        self.assertEqual(self.stage("discover"), "done")

    # --- check business-flow surfaces incomplete discovery ---
    def test_check_business_flow_strict_fails_on_incomplete_discovery(self) -> None:
        self.write_log("DRAFT", [("K-01", "Problem", "OPEN")])
        out = self.run_cli("check", "demo", "business-flow", "--strict", expect=2)
        self.assertIn("INCOMPLETE", out)

    def test_check_business_flow_soft_warns_on_incomplete_discovery(self) -> None:
        self.write_log("DRAFT", [("K-01", "Problem", "OPEN")])
        out = self.run_cli("check", "demo", "business-flow")
        self.assertIn("INCOMPLETE", out)

    def test_check_business_flow_passes_on_complete_discovery(self) -> None:
        self.write_log("FINAL", [("K-01", "Problem", "RESOLVED")])
        out = self.run_cli("check", "demo", "business-flow", "--strict")
        self.assertNotIn("INCOMPLETE", out)

    # --- index.md exposes coverage for cheap resumption ---
    def test_index_md_renders_knowledge_coverage(self) -> None:
        self.write_log("DRAFT", [("K-01", "Problem", "RESOLVED"), ("K-02", "Actors", "OPEN")])
        self.run_cli("index", "demo")
        index_md = (self.wf_dir / "index.md").read_text()
        self.assertIn("Knowledge Coverage", index_md)
        self.assertIn("`K-02`", index_md)


class WfCliRegressionTest(unittest.TestCase):
    def test_traceability_gap_still_detected(self) -> None:
        root = Path(tempfile.mkdtemp(prefix="wf-cli-reg-"))
        try:
            def run(*a: str) -> str:
                p = subprocess.run([sys.executable, str(CLI), *a, "--root", str(root)], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                return p.stdout
            run("init", "reg")
            wf = root / "docs" / "workflows" / "reg"
            (wf / "02-spec.md").write_text(
                "| ID | Req | Status | Refs |\n|---|---|---|---|\n"
                "| `FR-01` | A | `ACTIVE` | - |\n| `FR-02` | B | `ACTIVE` | - |\n"
            )
            (wf / "04-tasks.md").write_text("- [ ] `T-01`: do A (`refs: FR-01`)\n")
            self.assertIn("GAPS: ['FR-02']", run("index", "reg"))
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
