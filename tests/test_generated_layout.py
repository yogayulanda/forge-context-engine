"""One run folder per request, the tech debt log, and `forge update` moving the old artifact layout."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from forge_context_engine.runtime_ops import _new_generated_path, run_init, run_update
from forge_context_engine.runtime_templates import iter_template_files

CONVENTIONS = ".forge/runtime/meta/conventions-artifacts.md"


def _init(target: Path) -> None:
    (target / "README.md").write_text("# Example Service\n", encoding="utf-8")
    with redirect_stdout(io.StringIO()):
        status = run_init(target=target, profile="service", selected_tools=("codex",), dry_run=False, assume_yes=True)
    assert status == 0


def _update(target: Path, *, dry_run: bool = False) -> str:
    output = io.StringIO()
    with redirect_stdout(output):
        status = run_update(target=target, dry_run=dry_run, assume_yes=True, selected_tools=None)
    assert status == 0, output.getvalue()
    return output.getvalue()


def _write(path: Path, text: str = "x\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class OldNameMappingTests(unittest.TestCase):
    def test_every_old_artifact_type_maps_to_its_fixed_name(self) -> None:
        cases = {
            ("plans", "2026-11-24-worker-result-block-plan.md"): "runs/2026-11-24-worker-result-block/plan.md",
            ("plans", "2026-11-20-worker-dispatch-host-sdd.md"): "runs/2026-11-20-worker-dispatch-host/plan.md",
            ("ecp", "2026-11-24-worker-result-block-ecp.md"): "runs/2026-11-24-worker-result-block/ecp.md",
            ("reports", "2026-11-24-a-b-execution-report.md"): "runs/2026-11-24-a-b/execution.md",
            ("reports", "2026-11-24-a-b-test-report.md"): "runs/2026-11-24-a-b/test.md",
            ("reports", "2026-11-24-a-b-orchestration-report.md"): "runs/2026-11-24-a-b/run.md",
            ("reviews", "2026-11-24-code-review-review.md"): "runs/2026-11-24-code-review/review.md",
            ("reviews", "2026-11-24-a-b-security-review.md"): "runs/2026-11-24-a-b/security.md",
            ("reviews", "2026-12-01-security-scan.md"): "security-scan/2026-12-01/index.md",
            ("reviews", "2026-12-01-security-scan-payments.md"): "security-scan/2026-12-01/payments.md",
            ("reports", "run-log.md"): "run-log.md",
        }
        for (folder, name), expected in cases.items():
            self.assertEqual(_new_generated_path(folder, name), expected, name)

    def test_unknown_names_are_not_mapped(self) -> None:
        for folder, name in (("reports", "notes.md"), ("plans", "add-export-plan.md"), ("reports", "2026-12-01-forge-feedback.md")):
            self.assertIsNone(_new_generated_path(folder, name), name)


class UpdateMovesOldLayoutTests(unittest.TestCase):
    def test_update_moves_old_files_into_run_folders_and_never_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _init(target)
            generated = target / ".forge/generated"
            _write(generated / "plans/2026-11-24-add-export-plan.md", "plan\n")
            _write(generated / "ecp/2026-11-24-add-export-ecp.md", "ecp\n")
            _write(generated / "reports/2026-11-24-add-export-execution-report.md")
            _write(generated / "reports/run-log.md", "log\n")
            _write(generated / "reports/notes.md", "keep\n")
            _write(generated / "reviews/2026-11-24-add-export-review.md", "old review\n")
            _write(generated / "runs/2026-11-24-add-export/review.md", "new review\n")

            preview = _update(target, dry_run=True)
            self.assertTrue((generated / "plans/2026-11-24-add-export-plan.md").exists(), "dry run moves nothing")
            self.assertIn("Moved 4 saved artifacts", preview)

            output = _update(target)
            run = generated / "runs/2026-11-24-add-export"
            self.assertEqual((run / "plan.md").read_text(encoding="utf-8"), "plan\n")
            self.assertEqual((run / "ecp.md").read_text(encoding="utf-8"), "ecp\n")
            self.assertTrue((run / "execution.md").exists())
            self.assertEqual((generated / "run-log.md").read_text(encoding="utf-8"), "log\n")
            self.assertEqual((run / "review.md").read_text(encoding="utf-8"), "new review\n", "never overwritten")
            self.assertTrue((generated / "reviews/2026-11-24-add-export-review.md").exists())
            self.assertTrue((generated / "reports/notes.md").exists())
            self.assertFalse((generated / "plans").exists(), "an emptied old folder is removed")
            self.assertFalse((generated / "ecp").exists())
            self.assertIn("Left 2 old artifacts", output)
            self.assertIn("reports/notes.md", output)
            self.assertTrue((generated / "README.md").exists())

            self.assertNotIn("Moved", _update(target), "a second update has nothing to move")


class TechDebtContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.files = iter_template_files("base")

    def test_conventions_define_run_folder_and_log(self) -> None:
        text = self.files[CONVENTIONS]
        for token in ("## Run folder", "## Tech debt log", "`run_dir`", "never a number", "docs/tech-debt.md", "TD-<nnn>", "Never delete a row", "| Severity | Category |", "never how to exploit it", "no `critical`"):
            self.assertIn(token, text)
        self.assertIn("conventions-artifacts.md", self.files[".forge/runtime/meta/conventions.md"])

    def test_executor_and_reviewer_always_write_the_section(self) -> None:
        for agent in ("forge-executor", "forge-reviewer"):
            text = self.files[f".forge/runtime/agents/{agent}.md"]
            self.assertIn("`Tech debt` section", text, agent)
            self.assertIn("or `none`", text, agent)

    def test_orchestrator_merges_and_stages_the_log_at_publish(self) -> None:
        mode = self.files[".forge/runtime/modes/orchestrate.md"]
        step9 = mode.split("\n9. Publish:", 1)[1].split("\n10. ", 1)[0]
        self.assertIn("update the tech debt log", step9)
        self.assertIn("the tech debt log when it changed", step9)
        self.assertIn("Tech debt log (+<n> new, <n> resolved)", mode)
        self.assertIn("tech debt log", mode.split("## uncommitted changes review", 1)[1].split("## full security scan", 1)[0])

    def test_config_names_the_log_path(self) -> None:
        self.assertIn("tech_debt_file: docs/tech-debt.md", self.files[".forge/forge.config.yaml"])
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _init(target)
            self.assertIn("tech_debt_file: docs/tech-debt.md", (target / ".forge/forge.config.yaml").read_text(encoding="utf-8"))

    def test_no_template_file_names_the_old_per_type_folders(self) -> None:
        for rel, text in self.files.items():
            if rel.endswith(".md"):
                for old in (".forge/generated/plans/", ".forge/generated/ecp/", ".forge/generated/reports/", ".forge/generated/reviews/"):
                    self.assertNotIn(old, text, rel)


if __name__ == "__main__":
    unittest.main()
