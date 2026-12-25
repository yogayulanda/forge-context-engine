from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "src" / "forge_context_engine" / "runtime_templates" / "base"
RUNTIME = ROOT / "runtime"
# runtime/ keeps Claude files under adapters/claude/ instead of .claude/.
SKIP_PREFIXES = (".claude/",)


class RuntimeTemplateSyncTests(unittest.TestCase):
    """runtime/ is the readable reference copy of the shipped base template; it must not drift."""

    def test_every_template_file_has_an_identical_runtime_copy(self) -> None:
        drift = []
        for path in sorted(TEMPLATE.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            rel = path.relative_to(TEMPLATE).as_posix()
            if rel.startswith(SKIP_PREFIXES):
                continue
            copy = RUNTIME / rel
            if not copy.is_file() or copy.read_bytes() != path.read_bytes():
                drift.append(rel)
        self.assertEqual(drift, [], "copy these from the template into runtime/")

    def test_claude_files_match_runtime_adapter_copy(self) -> None:
        drift = []
        for sub in ("agents", "commands"):
            for path in sorted((TEMPLATE / ".claude" / sub).glob("*.md")):
                copy = RUNTIME / "adapters" / "claude" / sub / path.name
                if not copy.is_file() or copy.read_bytes() != path.read_bytes():
                    drift.append(f".claude/{sub}/{path.name}")
        self.assertEqual(drift, [])


if __name__ == "__main__":
    unittest.main()
