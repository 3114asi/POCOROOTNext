"""Cross-platform ADB and Fastboot discovery and command execution."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Sequence


class ToolNotFoundError(RuntimeError):
    """Raised when adb or fastboot cannot be located."""


def _exe_name(base: str) -> str:
    return f"{base}.exe" if platform.system().lower() == "windows" else base


def find_tool(name: str, repo_root: Path) -> str:
    """Locate adb, fastboot, or magiskboot across Windows, macOS, and Linux."""
    exe = _exe_name(name)
    sys_name = platform.system().lower()
    candidates = [
        repo_root / "tools" / "platform-tools" / sys_name / exe,
        repo_root / "tools" / "platform-tools" / exe,
        repo_root / "tools" / sys_name / exe,
        repo_root / "tools" / exe,
    ]
    for path in candidates:
        if path.is_file():
            return str(path)

    found = shutil.which(exe) or shutil.which(name)
    if found:
        return found

    raise ToolNotFoundError(
        f"'{exe}' not found in PATH or {repo_root / 'tools' / 'platform-tools'}. "
        "Please install Android Platform-Tools and ensure it is in PATH."
    )


def run_cmd(
    args: Sequence[str],
    *,
    check: bool = True,
    capture: bool = True,
    input_text: str | None = None,
    timeout: int | None = 120,
) -> subprocess.CompletedProcess[str]:
    """Run a subprocess with UTF-8 decoding and cross-platform error handling."""
    return subprocess.run(
        list(args),
        check=check,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=capture,
        input=input_text,
        timeout=timeout,
    )


def adb_available(adb_bin: str) -> bool:
    """Return True if at least one ADB device is online."""
    res = run_cmd([adb_bin, "get-state"], check=False, timeout=10)
    return res.returncode == 0 and res.stdout.strip() == "device"


def fastboot_available(fastboot_bin: str) -> bool:
    """Return True if at least one Fastboot device is connected."""
    res = run_cmd([fastboot_bin, "devices"], check=False, timeout=10)
    return res.returncode == 0 and bool(res.stdout.strip())


def adb_shell(
    adb_bin: str,
    cmd: str,
    *,
    su: bool = False,
    check: bool = True,
    timeout: int | None = 120,
) -> str:
    """Execute a shell command on the connected Android device via ADB."""
    if su:
        escaped = cmd.replace("'", "'\"'\"'")
        full_cmd = f"su -c '{escaped}'"
    else:
        full_cmd = cmd
    res = run_cmd([adb_bin, "shell", full_cmd], check=check, timeout=timeout)
    return res.stdout.replace("\r", "").strip()


def adb_has_root(adb_bin: str) -> bool:
    """Check whether su root access is available over ADB."""
    res = run_cmd([adb_bin, "shell", "su -c id"], check=False, timeout=10)
    return res.returncode == 0 and "uid=0" in res.stdout


def wait_for_adb(adb_bin: str, timeout_sec: int = 180) -> None:
    """Wait until an ADB device is online AND Android has finished booting (sys.boot_completed=1)."""
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        if adb_available(adb_bin):
            completed = adb_shell(adb_bin, "getprop sys.boot_completed", check=False, timeout=10)
            if completed == "1":
                return
        time.sleep(2)
    raise TimeoutError(f"Timed out after {timeout_sec}s waiting for Android boot completion over ADB.")


def _fmt_size(num_bytes: float) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.1f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.0f} KB"
    return f"{int(num_bytes)} B"


def _fmt_eta(seconds: float) -> str:
    s = max(0, int(seconds))
    if s >= 60:
        return f"{s // 60}m {s % 60:02d}s"
    return f"{s}s"


def download_with_progress(
    url: str,
    dest: Path,
    *,
    expected_size: int | None = None,
    label: str | None = None,
    timeout: int = 60,
) -> Path:
    """Download URL atomically to .part with a live terminal progress bar, speed, and ETA."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    name = label or dest.name
    req = urllib.request.Request(url, headers={"User-Agent": "POCOROOTNext/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            hdr_len = resp.headers.get("Content-Length")
            total = expected_size or (int(hdr_len) if hdr_len and hdr_len.isdigit() else 0)
            downloaded = 0
            start = time.monotonic()
            last_draw = 0.0

            with tmp.open("wb") as fh:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    fh.write(chunk)
                    downloaded += len(chunk)
                    now = time.monotonic()
                    if now - last_draw >= 0.1 or (total and downloaded >= total):
                        elapsed = max(0.001, now - start)
                        speed = downloaded / elapsed
                        if total > 0:
                            pct = min(100.0, downloaded * 100.0 / total)
                            filled = int(pct // 5)
                            bar = "#" * filled + "-" * (20 - filled)
                            eta = _fmt_eta((total - downloaded) / speed) if speed > 0 else "--"
                            line = f"\r[*] {name}: [{bar}] {pct:5.1f}% | {_fmt_size(downloaded)}/{_fmt_size(total)} | {_fmt_size(speed)}/s | ETA {eta}  "
                        else:
                            line = f"\r[*] {name}: {_fmt_size(downloaded)} | {_fmt_size(speed)}/s  "
                        sys.stdout.write(line)
                        sys.stdout.flush()
                        last_draw = now
            sys.stdout.write("\n")
            sys.stdout.flush()

        if expected_size and tmp.stat().st_size != expected_size:
            raise RuntimeError(f"Incomplete download for {dest.name}: got {tmp.stat().st_size} of {expected_size} bytes")
        tmp.replace(dest)
        return dest
    except Exception:
        sys.stdout.write("\n")
        sys.stdout.flush()
        tmp.unlink(missing_ok=True)
        raise
