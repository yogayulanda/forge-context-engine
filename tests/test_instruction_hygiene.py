"""Checks on the instruction files agents read: no dead paths, one status vocabulary, small shared files."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from forge_context_engine.context_builder import build_repo_context_seed
from forge_context_engine.runtime_ops import _build_init_files

TOOLS = ("codex", "claude", "copilot")
META = ".forge/runtime/meta/"
MODES = ".forge/runtime/modes/"
# Created by the user or at runtime, so not part of a fresh install.
RUNTIME_PATHS = (".forge/agents/", ".forge/generated/", ".forge/temp/", ".forge/cache/", ".forge/context-patches/", ".forge/context-archive/", ".forge/workspace.yaml", ".forge/forge-install.yaml", ".forge/forge.local.yaml")


class InstructionHygieneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            cls.files = _build_init_files(target_root=target, profile="service", selected_tools=TOOLS, ui_language="en")
            cls.context = build_repo_context_seed(target_root=target, profile="service").files
        cls.instructions = {
            path: text
            for path, text in cls.files.items()
            if path.endswith(".md") and "/meta/security/" not in path
        }

    def test_every_forge_path_named_in_instructions_exists_after_init(self) -> None:
        installed = set(self.files) | set(self.context)
        dead = []
        for source, text in self.instructions.items():
            for ref in re.findall(r"`(\.forge/[\w./-]+\.(?:md|yaml|json|py))`", text):
                if ref not in installed and not ref.startswith(RUNTIME_PATHS) and "YYYY" not in ref:
                    dead.append(f"{source}: {ref}")
        self.assertEqual(sorted(set(dead)), [])

    def test_modes_and_overlays_do_not_use_the_legacy_layout(self) -> None:
        for path, text in self.instructions.items():
            if path.startswith((MODES, ".forge/runtime/agents/", ".forge/skills/")):
                for legacy in ("layers/", "systems/", "knowledge/"):
                    self.assertNotIn(f"`{legacy}", text, path)
                self.assertNotRegex(text, r"layer \w+ is active", path)

    def test_validation_conventions_use_mode_status_values(self) -> None:
        text = self.files[META + "conventions-validation.md"]
        rows = re.findall(r"^\| `(execute|review|implementation)` \| (`[^|]+) \|", text, re.M)
        documented: dict[str, set[str]] = {}
        for mode, values in rows:
            documented.setdefault(mode, set()).update(re.findall(r"`(\w+)`", values))
        for mode in ("execute", "review", "implementation"):
            section = re.search(r"## (?:status|verdict) values\n(.*?)\n## ", self.files[f"{MODES}{mode}.md"], re.S)
            assert section is not None
            self.assertEqual(documented[mode], set(re.findall(r"- `(\w+)`", section.group(1))), mode)

    def test_conventions_index_stays_short_and_lists_every_scoped_file(self) -> None:
        index = self.files[META + "conventions.md"]
        self.assertLess(len(index), 6000, "move detail into a scoped conventions-*.md file")
        for path in self.files:
            if path.startswith(META + "conventions-"):
                self.assertIn(f"| `{path.removeprefix(META)}` |", index)

    def test_skills_open_conventions_only_on_need(self) -> None:
        for path, text in self.instructions.items():
            if path.startswith(".forge/skills/") and path.endswith("SKILL.md") and "meta/conventions.md" in text:
                self.assertIn("Open `.forge/runtime/meta/conventions.md` only when", text, path)


if __name__ == "__main__":
    unittest.main()
