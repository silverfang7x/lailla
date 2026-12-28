"""Lightweight Windows-native system monitor & startup helper for Lailla.

Uses only stdlib ctypes + winreg (no psutil required) and runs on a single
3-second timer so CPU overhead is negligible (<0.05%).
"""

from __future__ import annotations

import ctypes
import datetime
import os
import sys
import time
from ctypes import wintypes

DEFAULT_GAME_PROCESSES = [
    "cs2.exe", "valorant.exe", "valorant-win64-shipping.exe",
    "league of legends.exe", "fortniteclient-win64-shipping.exe",
    "eldenring.exe", "cyberpunk2077.exe", "gta5.exe",
    "rocketleague.exe", "overwatch.exe", "r5apex.exe",
    "dota2.exe", "bg3.exe", "bg3_dx11.exe",
    "javaw.exe", "robloxplayerbeta.exe", "witcher3.exe",
    "helldivers2.exe", "palworld-win64-shipping.exe",
]

IGNORED_FULLSCREEN_PROCS = {
    "explorer.exe", "shellexperiencehost.exe", "startmenuexperiencehost.exe",
    "searchhost.exe", "lockapp.exe", "dwm.exe", "applicationframehost.exe",
    "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe",
    "vlc.exe", "mpv.exe", "spotify.exe", "discord.exe", "code.exe",
    "windowsterminal.exe", "cmd.exe", "powershell.exe", "pwsh.exe",
}

_STARTUP_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
_STARTUP_VAL_NAME = "Lailla"


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


class _SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_byte),
        ("BatteryFlag", ctypes.c_byte),
        ("BatteryLifePercent", ctypes.c_byte),
        ("SystemStatusFlag", ctypes.c_byte),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD),
    ]


class _RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class _MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD),
                ("rcMonitor", _RECT),
                ("rcWork", _RECT),
                ("dwFlags", wintypes.DWORD)]


def _ft_int(ft: _FILETIME) -> int:
    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime


def get_foreground_process_and_fullscreen() -> tuple[str, bool]:
    """Return (process_exe_lower, is_fullscreen) for the active foreground window."""
    if sys.platform != "win32":
        return "", False
    try:
        u32 = ctypes.windll.user32
        k32 = ctypes.windll.kernel32
        hwnd = u32.GetForegroundWindow()
        if not hwnd:
            return "", False

        # Process name via PID
        pid = wintypes.DWORD(0)
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        proc_name = ""
        if pid.value and pid.value != os.getpid():
            hproc = k32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
            if hproc:
                try:
                    buf = ctypes.create_unicode_buffer(512)
                    size = wintypes.DWORD(512)
                    if k32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(size)):
                        proc_name = os.path.basename(buf.value).lower()
                finally:
                    k32.CloseHandle(hproc)

        # Fullscreen check against the window's monitor
        rect = _RECT()
        if not u32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return proc_name, False
        hmon = u32.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
        mi = _MONITORINFO()
        mi.cbSize = ctypes.sizeof(_MONITORINFO)
        if not u32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
            return proc_name, False
        mr = mi.rcMonitor
        is_fs = (
            rect.left <= mr.left + 2
            and rect.top <= mr.top + 2
            and rect.right >= mr.right - 2
            and rect.bottom >= mr.bottom - 2
        )
        return proc_name, is_fs
    except Exception:
        return "", False


def is_game_running(game_list: list[str] | None = None,
                    ignore_browsers: bool = True) -> tuple[bool, str]:
    """Fast foreground-only check for fullscreen games or listed game EXEs."""
    proc, is_fs = get_foreground_process_and_fullscreen()
    if not proc:
        return False, ""
    gset = {str(p).strip().lower() for p in (game_list or DEFAULT_GAME_PROCESSES) if p}
    if proc in gset:
        return True, proc
    if is_fs:
        if ignore_browsers and proc in IGNORED_FULLSCREEN_PROCS:
            return False, ""
        return True, proc
    return False, ""


class CPUMonitor:
    """Zero-dependency CPU% sampler via Windows GetSystemTimes."""

    def __init__(self):
        self._prev: tuple[int, int, int] | None = None

    def sample(self) -> float | None:
        if sys.platform != "win32":
            return None
        try:
            idle, kernel, user = _FILETIME(), _FILETIME(), _FILETIME()
            if not ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
            ):
                return None
            i, k, u = _ft_int(idle), _ft_int(kernel), _ft_int(user)
            if self._prev is None:
                self._prev = (i, k, u)
                return None
            pi, pk, pu = self._prev
            self._prev = (i, k, u)
            di, dk, du = i - pi, k - pk, u - pu
            total = dk + du
            if total <= 0:
                return 0.0
            busy = max(0, total - di)
            return max(0.0, min(100.0, (busy / total) * 100.0))
        except Exception:
            return None


def get_battery_status() -> tuple[bool, bool, int]:
    """Return (has_battery, on_ac_power, percent).

    Uses psutil.sensors_battery() when available with a safe fallback to
    Windows GetSystemPowerStatus.
    """
    try:
        import psutil
        bat = psutil.sensors_battery()
        if bat is not None:
            return True, bool(bat.power_plugged), int(round(bat.percent))
    except Exception:
        pass
    if sys.platform != "win32":
        return False, True, 100
    try:
        sps = _SYSTEM_POWER_STATUS()
        if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(sps)):
            return False, True, 100
        # 128 = no system battery, 255 = unknown
        if sps.BatteryFlag == 128 or sps.BatteryLifePercent == 255:
            return False, True, 100
        return True, (sps.ACLineStatus == 1), int(sps.BatteryLifePercent)
    except Exception:
        return False, True, 100


def is_late_night() -> bool:
    """True between 12:00 AM and 5:59 AM local time."""
    h = datetime.datetime.now().hour
    return 0 <= h < 6


def in_hour_window(start_hour: int, end_hour: int = 6, now_hour: int | None = None) -> bool:
    """Return True if now_hour falls inside [start_hour, end_hour) wrapping midnight."""
    h = datetime.datetime.now().hour if now_hour is None else int(now_hour) % 24
    s = int(start_hour) % 24
    e = int(end_hour) % 24
    if s == e:
        return True
    if s < e:
        return s <= h < e
    return h >= s or h < e


def has_headphones_connected() -> bool:
    """Best-effort check whether wired or Bluetooth headphones/earphones are active on Windows.

    Safe and defensive: always returns False on error or non-Windows.
    """
    if sys.platform != "win32":
        return False
    try:
        import subprocess
        ps = (
            "Get-PnpDevice -Class AudioEndpoint -Status OK -ErrorAction SilentlyContinue "
            "| Where-Object { $_.FriendlyName -match 'Headphone|Headset|Earphone|Earbud|Buds|AirPod|Pods|Bluetooth|USB Audio|WH-|WF-' } "
            "| Select-Object -First 1 -ExpandProperty FriendlyName"
        )
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
            timeout=2.5,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,  # CREATE_NO_WINDOW
        ).decode("utf-8", errors="ignore").strip()
        return bool(out)
    except Exception:
        return False


def is_startup_enabled() -> bool:
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _STARTUP_REG_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, _STARTUP_VAL_NAME)
            return True
    except Exception:
        return False


def set_startup_enabled(enabled: bool, script_path: str) -> bool:
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _STARTUP_REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                if getattr(sys, "frozen", False):
                    cmd = f'"{os.path.abspath(sys.executable)}" --quiet'
                else:
                    py = sys.executable
                    pyw = os.path.join(os.path.dirname(py), "pythonw.exe")
                    exe = pyw if os.path.exists(pyw) else py
                    cmd = f'"{exe}" "{os.path.abspath(script_path)}" --quiet'
                winreg.SetValueEx(key, _STARTUP_VAL_NAME, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, _STARTUP_VAL_NAME)
                except FileNotFoundError:
                    pass
        return True
    except Exception:
        return False
