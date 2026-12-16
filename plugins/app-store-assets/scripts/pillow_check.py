"""Stop with a short note on what to do, instead of a Python traceback, when Pillow is missing or cannot be loaded.

Every script in this folder that uses Pillow calls require_pillow() before `from PIL import ...`.
Standard library only, so it can run when Pillow is not there.
"""
from __future__ import annotations

import os
import platform
import re
import sys
import sysconfig

AGAIN = "Then run the command again."


def install_command(python: str | None = None, reinstall: bool = False) -> str:
    """The command that installs Pillow for the Python running now (not some other python3 on PATH)."""
    python = python or sys.executable or "python3"
    quoted = f'"{python}"' if " " in python else python
    # In a virtual environment, --user is refused (and not needed)
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    flags = ("" if in_venv else "--user ") + ("--force-reinstall " if reinstall else "")
    return f"{quoted} -m pip install {flags}Pillow"


def externally_managed() -> bool:
    """True if pip refuses to install into this Python (PEP 668), e.g. Homebrew's python3. Never inside a virtual environment."""
    if sys.prefix != getattr(sys, "base_prefix", sys.prefix):
        return False
    stdlib = sysconfig.get_path("stdlib")
    return bool(stdlib) and os.path.isfile(os.path.join(stdlib, "EXTERNALLY-MANAGED"))


def _how_to_install(reinstall: bool = False) -> str:
    verb = "Reinstall" if reinstall else "Install"
    if externally_managed():
        # pip install (even --user) stops with "externally-managed-environment" here
        return (
            f"This Python ({sys.executable or 'python3'}) is managed by a package manager such as Homebrew, "
            "so pip cannot install into it.\n"
            f"{verb} Pillow in one of these ways:\n"
            f"  - If this is Homebrew's Python: brew {'reinstall' if reinstall else 'install'} pillow\n"
            "  - Or run this script with the python of a virtual environment that has Pillow\n"
        )
    return f"{verb} it with:\n  {install_command(reinstall=reinstall)}\n"


def message() -> str:
    """Pillow is not installed for this Python."""
    return "Pillow (the Python imaging library) is not installed for this Python.\n" + _how_to_install() + AGAIN


def _summary(error: BaseException) -> str:
    """One line from the import error (a dlopen error lists every path it tried; keep only the point)."""
    text = str(error)
    arch = re.search(r"incompatible architecture \(have '[^']*', need '[^']*'\)", text)
    if arch:
        return arch.group(0)
    first = text.splitlines()[0] if text else type(error).__name__
    return first if len(first) <= 200 else first[:197] + "..."


def broken_message(error: BaseException) -> str:
    """Pillow is installed for this Python but cannot be loaded (e.g. built for another CPU type)."""
    lines = [
        "Pillow (the Python imaging library) is installed for this Python but cannot be loaded:",
        f"  {_summary(error)}",
    ]
    if "incompatible architecture" in str(error):
        lines += [
            f"This Python ({sys.executable or 'python3'}) is running as {platform.machine()}, "
            "but Pillow was built for another CPU type.",
            "Check whether the app or terminal that started it runs under Rosetta. "
            "Either start it again as the same CPU type, or reinstall Pillow for this Python.",
        ]
    return "\n".join(lines) + "\n" + _how_to_install(reinstall=True) + AGAIN


def require_pillow() -> None:
    """Exit with status 1 and what to do if Pillow cannot be imported the way the scripts use it."""
    try:
        from PIL import Image  # noqa: F401  (PIL itself can import fine while PIL.Image fails)
    except ImportError as e:
        if isinstance(e, ModuleNotFoundError) and e.name == "PIL":
            raise SystemExit(message()) from None
        raise SystemExit(broken_message(e)) from None
