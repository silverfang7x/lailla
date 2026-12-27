"""PyInstaller-safe resource & user-data path helpers for Lailla."""

from __future__ import annotations

import os
import sys


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def get_resource_path(*parts: str) -> str:
    """Read-only bundled assets (sys._MEIPASS when frozen, else script dir)."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        base = str(sys._MEIPASS)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, *parts) if parts else base


def get_user_data_path(*parts: str) -> str:
    """User-editable folders beside Lailla.exe (or script dir in dev)."""
    if is_frozen():
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, *parts) if parts else base


def ensure_comnyang_dir() -> str:
    """Return comnyang_skins/ next to Lailla.exe, creating it on first launch."""
    d = get_user_data_path("comnyang_skins")
    os.makedirs(d, exist_ok=True)
    return d
