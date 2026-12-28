"""`forge update --tools copilot` on a repo that still has a CLAUDE.md from an older Forge version."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from forge_context_engine.managed_blocks import remove_managed_block, wrap_managed_block
from forge_context_engine.runtime_ops import run_init, run_update

ARCHIVE = ".forge/context-archive/deprecated-root-wrappers"


def _install(target: Path) -> None:
    (target / "README.md").write_text("# x\n", encoding="utf-8")
    with redirect_stdout(io.StringIO()):
        assert run_init(target=target, profile="service", selected_tools=("claude", "copilot"), dry_run=False, assume_yes=True) == 0


def _update(target: Path, *, dry_run: bool = False) -> tuple[int, str]:
    output = io.StringIO()
    with redirect_stdout(output):
        status = run_update(target=target, dry_run=dry_run, assume_yes=True, selected_tools=("copilot",))
    return status, output.getvalue()


def _make_old_version(claude: Path) -> str:
    """The managed block as an older Forge template wrote it: not equal to today's template."""

    text = claude.read_text(encoding="utf-8").replace("Do not edit code before that.", "Do not edit code before that. (older wording)")
    claude.write_text(text, encoding="utf-8")
    return text


class ObsoleteClaudeWrapperTests(unittest.TestCase):
    def test_old_forge_block_is_archived_and_removed_without_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _install(target)
            old = _make_old_version(target / "CLAUDE.md")

            status, preview = _update(target, dry_run=True)
            self.assertEqual(status, 0, preview)
            self.assertTrue((target / "CLAUDE.md").exists(), "dry run changes nothing")

            status, output = _update(target)
            self.assertEqual(status, 0, output)
            self.assertNotIn("conflict   CLAUDE.md", output)
            self.assertFalse((target / "CLAUDE.md").exists())
            self.assertEqual((target / ARCHIVE / "CLAUDE.md").read_text(encoding="utf-8"), old)
            self.assertIn(f"a copy is kept at {ARCHIVE}/CLAUDE.md", output)

    def test_existing_archive_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _install(target)
            earlier = target / ARCHIVE / "CLAUDE.md"
            earlier.parent.mkdir(parents=True, exist_ok=True)
            earlier.write_text("archived by an earlier update\n", encoding="utf-8")
            old = _make_old_version(target / "CLAUDE.md")

            status, output = _update(target)
            self.assertEqual(status, 0, output)
            self.assertEqual(earlier.read_text(encoding="utf-8"), "archived by an earlier update\n")
            dated = [p for p in (target / ARCHIVE).glob("CLAUDE.*.md")]
            self.assertEqual(len(dated), 1, output)
            self.assertEqual(dated[0].read_text(encoding="utf-8"), old)

    def test_user_text_outside_the_block_stays(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _install(target)
            claude = target / "CLAUDE.md"
            claude.write_text("# Team notes\n\nRun make test first.\n\n" + _make_old_version(claude), encoding="utf-8")

            status, output = _update(target)
            self.assertEqual(status, 0, output)
            self.assertEqual(claude.read_text(encoding="utf-8"), "# Team notes\n\nRun make test first.\n")

    def test_claude_md_without_forge_block_is_left_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            _install(target)
            claude = target / "CLAUDE.md"
            claude.write_text("# Our own Claude notes\n", encoding="utf-8")

            status, output = _update(target)
            self.assertEqual(status, 0, output)
            self.assertEqual(claude.read_text(encoding="utf-8"), "# Our own Claude notes\n")


class RemoveManagedBlockTests(unittest.TestCase):
    def test_keeps_text_before_and_after(self) -> None:
        text = "before\n\n" + wrap_managed_block("forge") + "\nafter\n"
        self.assertEqual(remove_managed_block(text), "before\n\nafter\n")

    def test_only_block_leaves_nothing(self) -> None:
        self.assertEqual(remove_managed_block(wrap_managed_block("forge")), "")


if __name__ == "__main__":
    unittest.main()
