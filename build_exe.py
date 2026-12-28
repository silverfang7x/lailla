"""Build standalone Windows executable: dist/Lailla.exe

Usage:
  python build_exe.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    icon_path = os.path.join(HERE, "assets", "lailla.ico")
    if not os.path.exists(icon_path):
        raise FileNotFoundError(f"Missing icon: {icon_path}")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name", "Lailla",
        "--icon", icon_path,
        "--paths", HERE,
        "--paths", os.path.join(HERE, "libs"),
        "--add-data", f"{os.path.join(HERE, 'assets')}{os.pathsep}assets",
        "--add-data", f"{os.path.join(HERE, 'skins')}{os.pathsep}skins",
        "--add-data", f"{os.path.join(HERE, 'sounds')}{os.pathsep}sounds",
        "--hidden-import", "PySide6.QtCore",
        "--hidden-import", "PySide6.QtGui",
        "--hidden-import", "PySide6.QtWidgets",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "pynput",
        "--hidden-import", "pynput.keyboard",
        "--hidden-import", "pynput.mouse",
        "--hidden-import", "lailla_paths",
        "--hidden-import", "lailla_ui",
        "--hidden-import", "lailla_system",
        "--hidden-import", "lailla_toys",
        "--hidden-import", "comnyang_rig",
        "--hidden-import", "side_walk",
        "--hidden-import", "accessories",
        "--hidden-import", "dialogue",
        "--hidden-import", "sprites",
        os.path.join(HERE, "main.py"),
    ]
    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=HERE)
    if res.returncode != 0:
        sys.exit(res.returncode)

    exe_path = os.path.join(HERE, "dist", "Lailla.exe")
    # Also seed Lailla_skins/ next to dist/Lailla.exe for easy out-of-the-box testing
    src_cm = os.path.join(HERE, "Lailla_skins")
    dst_cm = os.path.join(HERE, "dist", "Lailla_skins")
    if os.path.isdir(src_cm) and not os.path.exists(dst_cm):
        shutil.copytree(src_cm, dst_cm)
        print(f"Copied Lailla_skins/ -> {dst_cm}")

    print(f"\nBuilt standalone executable: {exe_path}")
    if os.path.exists(exe_path):
        print(f"Size: {os.path.getsize(exe_path) / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    main()
