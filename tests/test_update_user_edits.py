from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from forge_context_engine.runtime_ops import _missing_config_entries, run_init, run_update

CONFIG = ".forge/forge.config.yaml"
WORKSPACE = ".forge/workspace.yaml"
MODE = ".forge/runtime/modes/ask.md"
MANIFEST = ".forge/forge-install.yaml"


def _init(target: Path, profile: str = "service") -> None:
    with redirect_stdout(io.StringIO()):
        status = run_init(target=target, profile=profile, selected_tools=("claude",), dry_run=False, assume_yes=True)
    assert status == 0


def _update(target: Path) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        status = run_update(target=target, dry_run=False, assume_yes=True, selected_tools=None)
    return status, out.getvalue()


def _edit(path: Path, old: str, new: str) -> str:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path.read_text(encoding="utf-8")


class UpdateKeepsUserEditsTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name)

    def test_edited_config_survives_repeated_updates_and_other_files_refresh(self) -> None:
        _init(self.target)
        edited = _edit(self.target / CONFIG, "validation_commands: []", 'validation_commands: ["make test"]')
        (self.target / MODE).unlink()
        for _ in range(3):
            status, output = _update(self.target)
            self.assertEqual(status, 0, output)
            self.assertEqual((self.target / CONFIG).read_text(encoding="utf-8"), edited)
        self.assertTrue((self.target / MODE).exists())

    def test_update_names_missing_config_defaults(self) -> None:
        _init(self.target)
        _edit(self.target / CONFIG, "    - dependency_change\n", "")
        _, output = _update(self.target)
        self.assertIn("policy.require_human_confirmation_for: dependency_change", output)

    def test_adoption_without_manifest_keeps_edited_config(self) -> None:
        _init(self.target)
        edited = _edit(self.target / CONFIG, "commit_style: auto", "commit_style: conventional")
        (self.target / MANIFEST).unlink()
        for _ in range(2):
            status, output = _update(self.target)
            self.assertEqual(status, 0, output)
            self.assertEqual((self.target / CONFIG).read_text(encoding="utf-8"), edited)

    def test_edited_workspace_survives_repeated_updates(self) -> None:
        _init(self.target, profile="workspace")
        edited = _edit(self.target / WORKSPACE, 'description: ""', 'description: "mine"')
        for _ in range(3):
            self.assertEqual(_update(self.target)[0], 0)
            self.assertEqual((self.target / WORKSPACE).read_text(encoding="utf-8"), edited)

    def test_other_edited_managed_file_is_backed_up_and_refreshed(self) -> None:
        _init(self.target)
        path = self.target / MODE
        original = path.read_text(encoding="utf-8")
        other = self.target / ".forge/adapter.md"
        other.unlink()
        for number in (1, 2):
            edited = original + f"local note {number}\n"
            path.write_text(edited, encoding="utf-8")
            status, output = _update(self.target)
            self.assertEqual(status, 0, output)
            self.assertEqual(path.read_text(encoding="utf-8"), original)
            self.assertTrue(other.exists())
            backups = sorted((self.target / ".forge/temp/update-backup").glob(f"*/{MODE}"))
            self.assertEqual(len(backups), number)
            self.assertIn(edited, [backup.read_text(encoding="utf-8") for backup in backups])
            self.assertIn(".forge/temp/update-backup/", output)
        status, output = _update(self.target)
        self.assertEqual(status, 0, output)
        self.assertNotIn("was edited here", output)

    def test_dry_run_names_the_backup_and_writes_nothing(self) -> None:
        _init(self.target)
        path = self.target / MODE
        path.write_text("mine\n", encoding="utf-8")
        out = io.StringIO()
        with redirect_stdout(out):
            status = run_update(target=self.target, dry_run=True, assume_yes=True, selected_tools=None)
        self.assertEqual(status, 0)
        self.assertIn("would be saved to", out.getvalue())
        self.assertEqual(path.read_text(encoding="utf-8"), "mine\n")
        self.assertFalse((self.target / ".forge/temp/update-backup").exists())


class MissingConfigEntriesTests(unittest.TestCase):
    DEFAULT = "run:\n  worker: subagent\npolicy:\n  high:\n    - payments\n    - secrets\ngit:\n  style: auto\ntools:\n  adapters:\n    - codex\n"

    def test_missing_section_is_reported_once_and_tool_choice_is_ignored(self) -> None:
        mine = "run:\n  worker: cli\npolicy:\n  high:\n    - payments\ntools:\n  adapters:\n    - claude\n"
        self.assertEqual(_missing_config_entries(mine, self.DEFAULT), ["policy.high: secrets", "git"])

    def test_same_indent_list_comments_and_quotes_are_equivalent(self) -> None:
        mine = 'run:\n  worker: cli\npolicy:\n  high:\n  - "payments" # core\n  - secrets\ngit:\n  style: x\ntools:\n  adapters: []\n'
        self.assertEqual(_missing_config_entries(mine, self.DEFAULT), [])


if __name__ == "__main__":
    unittest.main()
