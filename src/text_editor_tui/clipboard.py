"""Best-effort system clipboard helpers for the TUI.

Textual provides OSC 52 copy support, but terminal paste/read support varies.
These helpers use common Linux clipboard commands when available and fall back
silently when they are not installed or fail.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Sequence

_COPY_COMMANDS: tuple[tuple[str, ...], ...] = (
    ("wl-copy",),
    ("xclip", "-selection", "clipboard", "-in"),
    ("xsel", "--clipboard", "--input"),
)

_PASTE_COMMANDS: tuple[tuple[str, ...], ...] = (
    ("wl-paste", "--no-newline"),
    ("xclip", "-selection", "clipboard", "-out"),
    ("xsel", "--clipboard", "--output"),
)


def _run(command: Sequence[str], *, text: str | None = None) -> str | None:
    """Run *command* and return stdout, or ``None`` on failure."""
    try:
        result = subprocess.run(
            list(command),
            input=text,
            text=True,
            capture_output=True,
            check=False,
            timeout=2,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def copy_text(text: str) -> bool:
    """Copy *text* to the system clipboard using the first available command."""
    for command in _COPY_COMMANDS:
        if shutil.which(command[0]) is None:
            continue
        if command[0] == "wl-copy" and not (
            os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")
        ):
            continue
        if _run(command, text=text) is not None:
            return True
    return False


def paste_text() -> str:
    """Return system clipboard text, or an empty string when unavailable."""
    for command in _PASTE_COMMANDS:
        if shutil.which(command[0]) is None:
            continue
        if command[0] == "wl-paste" and not (
            os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")
        ):
            continue
        output = _run(command)
        if output:
            return output
    return ""
