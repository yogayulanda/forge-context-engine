"""Checks on the instruction files agents read: no dead paths, one status vocabulary, small shared files."""

from __future__ import annotations

import re
import subprocess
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

    def test_workers_print_only_their_overlay_sections(self) -> None:
        agents = ".forge/runtime/agents/"
        overlays = {p: t for p, t in self.instructions.items() if p.startswith(agents + "specialties/")}
        self.assertTrue(overlays)
        for role in ("planner", "executor", "reviewer", "tester"):
            command = re.search(r"`awk '(.+?)' <paths>`", self.files[f"{agents}forge-{role}.md"])
            assert command is not None, role
            for path, text in overlays.items():
                if f"## As {role}" not in text:
                    continue
                printed = subprocess.run(["awk", command.group(1)], input=text, capture_output=True, text=True, check=True).stdout
                headings = re.findall(r"^## (.+)$", printed, re.M)
                wanted = {"Load", f"As {role}"} | ({"Team settings"} if role == "tester" and "## Team settings" in text else set())
                self.assertEqual(set(headings), wanted, f"{role}: {path}")

    def test_planner_picks_specialties_before_writing_the_sdd(self) -> None:
        steps = self.files[".forge/runtime/agents/forge-planner.md"]
        self.assertLess(steps.index("Choose specialties before"), steps.index("SDD step: follow"))
        self.assertIn("grep -sH '^applies_when:'", steps)

    def test_entry_file_of_each_tool_works_when_it_is_the_only_tool(self) -> None:
        entries = {"codex": "AGENTS.md", "opencode": "AGENTS.md", "claude": "CLAUDE.md", "copilot": ".github/copilot-instructions.md"}
        for tool, entry in entries.items():
            files = _build_init_files(target_root=Path("/tmp/example"), profile="service", selected_tools=(tool,), ui_language="en")
            text = files[entry]
            for ref in re.findall(r"`([\w./-]+\.md)`", text):
                self.assertIn(ref, files, f"{tool}: {entry} names a file this install does not create")
            self.assertIn("does not mention Forge or name a mode", text, tool)
            self.assertIn("## Plain requests", files[".forge/adapter.md"])

    def test_review_starts_with_a_risk_check_that_loads_the_security_checklists(self) -> None:
        review = self.files[".forge/runtime/modes/review.md"]
        self.assertLess(review.index("## risk check"), review.index("## behavior"))
        check = review.split("## risk check")[1].split("## behavior")[0]
        for path in (".forge/runtime/meta/security/branch-review.md", ".forge/runtime/agents/specialties/security.md"):
            self.assertIn(path, check)
            self.assertIn(path, self.files)
        for term in ("policy.high_risk_areas", "IDOR", "the verdict cannot be `accept`"):
            self.assertIn(term, check)
        self.assertIn("- Risk Check.", review.split("\n## outputs\n")[1])
        self.assertIn("`Risk Check`", self.files[".forge/adapter.md"])
        self.assertIn("risk check", self.files[".forge/runtime/agents/forge-reviewer.md"])

    def test_orchestrator_loads_reply_rules_and_asks_only_blocking_questions(self) -> None:
        adapter = self.files[".forge/adapter.md"]
        questions = adapter.split("## Chat reply format")[1].split("\n## ")[0].split("Questions:")[1]
        self.assertIn("Answer it yourself first.", questions)
        self.assertIn("Never ask about what the standards or the repository decide", questions)
        load = "awk '/^## /{p=/^## (Writing style|Chat reply format)/} p' .forge/adapter.md"
        for path in (".forge/skills/forge-orchestrate/SKILL.md", ".github/agents/forge-orchestrator.agent.md"):
            self.assertIn(load, self.files[path], path)
        printed = subprocess.run(["awk", "/^## /{p=/^## (Writing style|Chat reply format)/} p"], input=adapter, capture_output=True, text=True, check=True).stdout
        self.assertEqual(re.findall(r"^## (.+)$", printed, re.M), ["Writing style", "Chat reply format"])
        self.assertIn("`Questions` in `Chat reply format`", self.files[".forge/runtime/agents/forge-planner.md"])
        mode = self.files[".forge/runtime/modes/orchestrate.md"]
        self.assertIn("send the plan back to the planner once", mode)
        self.assertIn("`Use all recommendations` (recommended)", mode)
        for status in ("mr_opened", "done_uncommitted", "awaiting_clarification", "awaiting_sdd_approval", "blocked_by_environment"):
            self.assertIn(f"| `{status}`", mode.split("## outputs")[1].split("\n## ")[0], status)

    def test_chat_replies_end_with_a_recommendation_and_one_next_step(self) -> None:
        adapter = self.files[".forge/adapter.md"]
        fmt = adapter.split("## Chat reply format")[1].split("\n## ")[0]
        parts = [fmt.index(f"**{name}**:") for name in ("Result", "Details", "Recommendation", "Next step")]
        self.assertEqual(parts, sorted(parts))
        for rule in ("Never list options without picking one", "exact text to reply", "at most 3 questions", "accepts every recommendation"):
            self.assertIn(rule, fmt)
        for mode in ("ask", "plan", "implementation", "execute", "review", "orchestrate"):
            self.assertIn("`Chat reply format`", self.files[f".forge/runtime/modes/{mode}.md"], mode)
        self.assertIn("Maximum 3 questions", self.files[".forge/runtime/agents/forge-planner.md"])

    def test_one_approval_covers_only_quick_plans_without_high_risk(self) -> None:
        lifecycle = self.files[".forge/adapter.md"].split("## Core lifecycle")[1].split("\n## ")[0]
        rule = next(line for line in lifecycle.splitlines() if "One reply can pass both gates" in line)
        for term in ("Quick Plan", "policy.high_risk_areas", "policy.require_human_confirmation_for", "exact files", "Every other plan keeps two approvals"):
            self.assertIn(term, rule)


if __name__ == "__main__":
    unittest.main()
