"""Managed block helpers for safe root-entrypoint updates."""

from __future__ import annotations

START_MARKER = "<!-- BEGIN FORGE MANAGED BLOCK -->"
END_MARKER = "<!-- END FORGE MANAGED BLOCK -->"


def wrap_managed_block(content: str) -> str:
    """Wrap content in stable Forge managed block markers."""

    body = content.rstrip()
    return f"{START_MARKER}\n{body}\n{END_MARKER}\n"


def has_managed_block(content: str) -> bool:
    """Check whether a file already contains a Forge managed block."""

    return START_MARKER in content and END_MARKER in content


def remove_managed_block(existing: str) -> str:
    """Return the file text without the Forge managed block; text outside it is kept as written."""

    if not has_managed_block(existing):
        return existing
    start = existing.index(START_MARKER)
    end = existing.index(END_MARKER) + len(END_MARKER)
    before = existing[:start].rstrip()
    after = existing[end:].strip()
    kept = "\n\n".join(part for part in (before, after) if part)
    return f"{kept}\n" if kept else ""


def upsert_managed_block(existing: str, managed_content: str) -> tuple[str, str]:
    """Insert or update a Forge managed block in an existing text file."""

    block = wrap_managed_block(managed_content)
    if has_managed_block(existing):
        start = existing.index(START_MARKER)
        end = existing.index(END_MARKER) + len(END_MARKER)
        suffix = existing[end:]
        if suffix.startswith("\n"):
            suffix = suffix[1:]
        updated = existing[:start] + block + suffix
        return updated, "updated"

    if not existing.strip():
        return block, "created"

    separator = "\n\n" if not existing.endswith("\n\n") else ""
    if existing.endswith("\n"):
        separator = "\n" if not existing.endswith("\n\n") else ""
    updated = existing.rstrip() + separator + block
    return updated, "updated"
