"""Forge git guard: a PreToolUse hook for Bash in Claude Code and GitHub Copilot CLI.

Blocks git actions that forge-orchestrate must never take. Exit code 2 blocks
the command and shows stderr to the agent. Standard library only.

The blocked command rules per role live in `.forge/runtime/meta/git-guard-rules.json`
so other hosts can enforce the same rules for non-Claude workers.

Usage (hook command):
  python3 -B "$CLAUDE_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" orchestrator
  python3 -B "$CLAUDE_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" worker
  python3 -B "$CLAUDE_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" read_only

GitHub Copilot CLI runs this file with role `copilot` from `.github/hooks/forge-git-guard.json`
for every shell command and file edit in the repository. `_copilot_role` then picks the real role,
so a normal Copilot session is not restricted. For Copilot it also stops the orchestrator, planner,
and reviewer from editing code. `python3 -B .forge/runtime/hooks/forge_git_guard.py doctor` prints
the most likely reason, with its fix, when the guard check fails.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

RULES_PATH = Path(__file__).resolve().parents[1] / "meta" / "git-guard-rules.json"
SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||&|\n|\$\(|`|\(|\)")
COPILOT_WORKER_ROLES = {
    "forge-planner": "worker",
    "forge-executor": "worker",
    "forge-tester": "worker",
    "forge-reviewer": "read_only",
}
COPILOT_EDITORS = {"forge-executor", "forge-tester"}
# Every Forge agent first runs `git tag --list <name>`. It turns the guard on for that session with
# the role below and must be denied. Copilot CLI before 1.0.97 sends no agent_type, so this is needed.
COPILOT_PROBES = {
    "forge-guard": "orchestrator",
    "forge-guard-worker": "worker",
    "forge-guard-read-only": "read_only",
}
EDIT_TOOLS = {"Edit", "Write"}  # Copilot CLI reports edit, create, and apply_patch under these names
EDIT_ALLOWED_DIRS = (".forge/generated/", ".forge/temp/")
LESSONS_FILE = ".forge/agents/team-lessons.md"  # only the orchestrator writes rules the human approved
TECH_DEBT_DEFAULT = "docs/tech-debt.md"  # artifacts.tech_debt_file; the orchestrator merges worker findings into it
AI_TRAILER = re.compile(r"co-authored-by:[^\n]*\b(?:copilot|claude|codex|cursor)\b", re.I)
SHELL_EDIT = re.compile(r"\bsed\s[^|;&\n]*(?:-i|--in-place)|\bperl\s[^|;&\n]*-\w*i|\bgit\s+(?:apply|am)\b|\bpatch\s+-")
# Shell commands that write files. For a role that may not edit code, every target must be an allowed path.
REDIRECT = re.compile(r"(?<![<&\d])\d?>>?(?!&)\s*([^\s;&|<>()]+)")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(?:.*?\n)??\s*\2[ \t]*(?=\n|$)", re.S)
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
INLINE_SCRIPT = re.compile(r"\b(?:python3?|node|ruby|perl)\s+(?:-\w+\s+)*-[ce]\b.*\b(?:write|open|unlink|rename|writeFile|appendFile|rm)\b", re.S)
FORMATTERS = re.compile(
    r"\b(?:gofmt|goimports)\s[^|;&\n]*-w\b|\bgo\s+(?:fmt|fix|mod\s+tidy|get)\b|\bprettier\s[^|;&\n]*--write\b"
    r"|\beslint\s[^|;&\n]*--fix\b|\bruff\s+(?:format|check\s[^|;&\n]*--fix)\b|\bblack\s|\bnpm\s+(?:install|i|ci|uninstall)\b"
)
WRITE_COMMANDS = {"tee": "all", "cp": "last", "mv": "all", "install": "last", "rm": "all", "truncate": "all", "touch": "all", "ln": "last"}
COPILOT_SESSIONS_DIR = Path(__file__).resolve().parents[2] / "temp" / "git-guard"
COMMAND_PREFIXES = {"sudo", "env", "command", "exec", "nohup", "time", "xargs"}
SHELLS = {"sh", "bash", "zsh", "dash"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix"}


def _str_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _str_map(value: object) -> bool:
    return isinstance(value, dict) and all(isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in value.items())


def load_rules(path: Path = RULES_PATH) -> dict:
    """Load and validate the rules; raise ValueError on any shape problem so the hook fails closed."""
    rules = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rules, dict) or not isinstance(rules.get("roles"), dict) or not rules["roles"]:
        raise ValueError("'roles' must be a non-empty object")
    for key in ("protected_branches", "forbidden_push_flags"):
        if not _str_list(rules.get(key)):
            raise ValueError(f"'{key}' must be a list of strings")
    for role, role_rules in rules["roles"].items():
        if not isinstance(role_rules, dict):
            raise ValueError(f"role '{role}' must be an object")
        for key in ("blocked_git", "blocked_patterns"):
            if not _str_map(role_rules.get(key)):
                raise ValueError(f"role '{role}': '{key}' must map strings to non-empty strings")
        for pattern in role_rules["blocked_patterns"]:
            try:
                re.compile(pattern)  # patterns must stay simple: they run on every Bash command
            except re.error as exc:
                raise ValueError(f"role '{role}': bad pattern {pattern!r}: {exc}") from exc
    return rules


def _default_branch(cwd: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD"],
            cwd=cwd, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out.split("/", 1)[1] if "/" in out else None


def _current_branch(cwd: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return out or None


def _tokens(segment: str) -> list[str]:
    try:
        tokens = shlex.split(segment)
    except ValueError:
        tokens = segment.split()
    while tokens and (("=" in tokens[0] and not tokens[0].startswith("-")) or os.path.basename(tokens[0]) in COMMAND_PREFIXES):
        tokens = tokens[1:]  # leading VAR=value assignments and wrappers such as sudo/env
    return tokens


def _segments(command: str, depth: int = 0) -> list[list[str]]:
    """Split a shell command into token lists, descending into `sh -c '...'`."""
    result: list[list[str]] = []
    for segment in SEGMENT_SPLIT.split(command):
        tokens = _tokens(segment.strip())
        if not tokens:
            continue
        if depth < 3 and os.path.basename(tokens[0]) in SHELLS and "-c" in tokens[1:-1]:
            result.extend(_segments(tokens[tokens.index("-c") + 1], depth + 1))
            continue
        result.append(tokens)
    return result


def _git_args(tokens: list[str]) -> list[str] | None:
    if not tokens or os.path.basename(tokens[0]) != "git":
        return None
    args = tokens[1:]
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in GIT_VALUE_OPTIONS else args[1:]  # global options such as -C, --no-pager
    return args


def check(command: str, role: str, cwd: str, protected: set[str], rules: dict) -> str | None:
    """Return a block reason, or None when the command is allowed."""
    role_rules = rules["roles"].get(role)
    if role_rules is None:
        return f"unknown role '{role}'"
    for pattern, reason in role_rules["blocked_patterns"].items():
        if re.search(pattern, command):
            return reason
    blocked_git = role_rules["blocked_git"]
    forbidden_flags = set(rules["forbidden_push_flags"])
    for tokens in _segments(command):
        args = _git_args(tokens)
        if not args:
            continue
        sub, rest = args[0], args[1:]
        if sub in blocked_git:
            return blocked_git[sub]
        if sub == "push":
            flags = [a for a in rest if a.startswith("-")]
            if any(f in forbidden_flags or f.startswith("--force") for f in flags):
                return f"forbidden push option: {' '.join(flags)}"
            positional = [a for a in rest if not a.startswith("-")]
            refspecs = positional[1:]
            if any(r.startswith("+") for r in refspecs):
                return "force push via '+refspec' is forbidden"
            if any(r.startswith(":") for r in refspecs):
                return "deleting a remote branch via ':ref' is forbidden"
            current = _current_branch(cwd)
            targets = {r.split(":")[-1].removeprefix("refs/heads/") for r in refspecs}
            if not refspecs or "HEAD" in targets or "@" in targets:
                targets = (targets - {"HEAD", "@"}) | ({current} if current else set())
            hit = targets & protected
            if hit:
                return f"push to protected branch {sorted(hit)[0]} is forbidden; push the feature branch only"
    return None


def _session_marker(session_id: object) -> Path | None:
    name = re.sub(r"[^\w-]", "", str(session_id or ""))
    return COPILOT_SESSIONS_DIR / name if name else None


def _probe_role(command: str) -> str | None:
    """Find the check command, also with extras such as `2>&1`, `-l`, or `| cat`."""
    for tokens in _segments(command):
        args = _git_args(tokens) or []
        if args[:1] == ["tag"]:
            for arg in args[1:]:
                if arg in COPILOT_PROBES:
                    return COPILOT_PROBES[arg]
    return None


def _copilot_role(payload: dict, command: str) -> tuple[str | None, bool]:
    """Return (guard role, may edit code) for a Copilot CLI call; role None means no restriction."""
    agent = payload.get("agent_type") or ""
    if agent in COPILOT_WORKER_ROLES:
        return COPILOT_WORKER_ROLES[agent], agent in COPILOT_EDITORS
    parent = _session_marker(payload.get("parent_agent_id"))
    if parent and parent.exists():
        return "worker", False  # a helper that is not a Forge worker must not do the executor's job
    marker = _session_marker(payload.get("session_id"))
    if marker is None:
        return None, True
    if marker.exists():  # the first role of a session stays
        role = marker.read_text(encoding="utf-8").strip()
        return role, role == "worker"
    role = _probe_role(command)
    if role:
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(role, encoding="utf-8")
        except OSError:
            return None, True  # the check then runs, which tells the agent that the guard is off
    return role, role in (None, "worker")


def _edit_paths(tool_input: object) -> list[str]:
    if isinstance(tool_input, dict) and tool_input.get("path"):
        return [str(tool_input["path"])]
    patch = tool_input if isinstance(tool_input, str) else str((tool_input or {}).get("input") or "")
    return re.findall(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", patch, re.M)


def _tech_debt_file(root: Path) -> str:
    try:
        text = (root / ".forge/forge.config.yaml").read_text(encoding="utf-8")
    except OSError:
        return TECH_DEBT_DEFAULT
    match = re.search(r"^\s+tech_debt_file:\s*[\"']?([^\"'#\s]+)", text, re.M)
    path = match.group(1) if match else TECH_DEBT_DEFAULT
    # Only a Markdown file inside the repository; anything else falls back to the default.
    inside = (root / path).resolve().is_relative_to(root.resolve())
    return path if path.endswith(".md") and inside and ".git" not in Path(path).parts else TECH_DEBT_DEFAULT


def _allowed_targets(role: str) -> tuple[Path, list[Path]]:
    root = Path(__file__).resolve().parents[3]
    allowed = [(root / folder).resolve() for folder in EDIT_ALLOWED_DIRS]
    if role == "orchestrator":
        allowed.append((root / LESSONS_FILE).resolve())
        allowed.append((root / _tech_debt_file(root)).resolve())
    return root.resolve(), allowed


def _edit_allowed(tool_input: object, cwd: str, role: str) -> bool:
    _, allowed = _allowed_targets(role)
    paths = _edit_paths(tool_input)
    return bool(paths) and all(any((Path(cwd) / p).resolve().is_relative_to(a) for a in allowed) for p in paths)


def _write_targets(command: str) -> list[str]:
    """Paths a shell command writes to, as far as plain parsing can see. Quoted text and heredoc bodies are data."""
    plain = QUOTED.sub("''", HEREDOC.sub("", command))
    targets = REDIRECT.findall(plain)
    for tokens in _segments(command):
        while tokens and os.path.basename(tokens[0]) in COMMAND_PREFIXES:
            tokens = tokens[1:]
        if not tokens:
            continue
        kind = WRITE_COMMANDS.get(os.path.basename(tokens[0]))
        args = [a for a in tokens[1:] if not a.startswith("-")]
        if kind == "all":
            targets.extend(args)
        elif kind == "last" and args:
            targets.append(args[-1])
        targets.extend(a[3:] for a in tokens[1:] if tokens[0] == "dd" and a.startswith("of="))
    return targets


def _shell_writes_code(command: str, cwd: str, role: str) -> bool:
    """True when a shell command may change a file that only the executor or tester may change."""
    if SHELL_EDIT.search(command) or FORMATTERS.search(command) or INLINE_SCRIPT.search(QUOTED.sub(lambda m: m.group(0)[1:-1], command)):
        return True
    root, allowed = _allowed_targets(role)
    for target in _write_targets(command):
        if target in ("/dev/null", "/dev/stdout", "/dev/stderr"):
            continue
        path = (Path(cwd) / os.path.expanduser(target)).resolve()
        if path.is_relative_to(root) and not any(path.is_relative_to(a) for a in allowed):
            return True
    return False


def _remembered(root: Path) -> bool:
    """True when Copilot has saved this folder, or a parent of it, as trusted."""
    config = Path(os.environ.get("COPILOT_HOME") or Path.home() / ".copilot") / "config.json"
    try:
        text = re.sub(r"^\s*//.*$", "", config.read_text(encoding="utf-8"), flags=re.M)
        folders = json.loads(text).get("trustedFolders") or []
    except (OSError, ValueError, AttributeError):
        return False
    return any(root.is_relative_to(Path(str(folder)).resolve()) for folder in folders)


def doctor(root: Path) -> int:
    """Print one likely reason, with its fix, why the Copilot guard check was not denied."""
    hook = root / ".github/hooks/forge-git-guard.json"
    if not hook.is_file():
        reason = ("the hook file .github/hooks/forge-git-guard.json is missing", "run `forge update --tools copilot`, commit the result, and start a new Copilot session")
    elif "Edit" not in hook.read_text(encoding="utf-8"):
        reason = ("the hook file is from an older Forge version", "reinstall Forge, run `forge update --tools copilot`, commit the result, and start a new Copilot session")
    elif os.environ.get("COPILOT_ALLOW_ALL"):
        reason = ("COPILOT_ALLOW_ALL is set, so Copilot loads no hooks for workers", "run `unset COPILOT_ALLOW_ALL` and start Copilot again")
    elif not _remembered(root):
        reason = ("Copilot has not saved this folder as trusted, so it loads no hooks for workers. With VS Code open on this folder it does not even ask", "close Copilot and VS Code, run `copilot` in the repository root from a normal terminal, and choose `2. Yes, and remember this folder`. This is needed once per repository")
    else:
        reason = ("the Forge files and the folder trust are fine, so Copilot did not load the hook", "start a new Copilot session in the repository root; if that does not help, ask your Copilot administrator whether hooks are turned off")
    print(f"Reason: {reason[0]}.\nFix: {reason[1]}.")
    return 0


def _block(message: str) -> int:
    """Deny the command: Claude Code reads stderr, GitHub Copilot CLI reads the JSON on stdout."""
    text = f"Blocked by Forge git guard: {message}."
    print(text, file=sys.stderr)
    print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": text}))
    return 2


def main(argv: list[str]) -> int:
    role = argv[1] if len(argv) > 1 else "orchestrator"
    if role == "doctor":
        return doctor(Path(__file__).resolve().parents[3])
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool = payload.get("tool_name")
    is_edit = role == "copilot" and tool in EDIT_TOOLS
    if tool != "Bash" and not is_edit:
        return 0
    tool_input = payload.get("tool_input") or {}
    command = "" if is_edit else tool_input.get("command") or ""
    cwd = payload.get("cwd") or os.getcwd()
    if role == "copilot":
        role, may_edit = _copilot_role(payload, command)
        if role is None:
            return 0
        if not may_edit and (not _edit_allowed(tool_input, cwd, role) if is_edit else _shell_writes_code(command, cwd, role)):
            return _block(
                "only forge-executor and forge-tester change code in this session. Start that worker with the task tool; "
                "if the run stopped, tell the human why and what to reply. For edits without Forge workers, the human starts a new session"
            )
        if is_edit:
            return 0
        if AI_TRAILER.search(command) and any((_git_args(t) or [""])[0] == "commit" for t in _segments(command)):
            return _block("the commit message has an AI Co-authored-by line; run the commit again without it")
    try:
        rules = load_rules()
    except Exception as exc:  # fail closed: a missing or broken rules file blocks; exit 1 would not
        return _block(f"cannot read {RULES_PATH.name}: {exc}")
    protected = set(rules["protected_branches"])
    default = _default_branch(cwd)
    if default:
        protected.add(default)
    try:
        reason = check(command, role, cwd, protected, rules)
    except Exception as exc:  # fail closed: exit 1 would let Claude Code run the command
        reason = f"internal error: {exc!r}"
    if reason:
        return _block(reason)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
