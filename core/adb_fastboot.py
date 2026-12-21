"""Cross-platform ADB and Fastboot discovery and command execution."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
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
        time.sleep(0.5)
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


def _draw_progress(name: str, downloaded: int, total: int, start: float, threads: int = 1) -> None:
    import ui  # noqa: PLC0415

    elapsed = max(0.001, time.monotonic() - start)
    speed = downloaded / elapsed
    eta = _fmt_eta((total - downloaded) / speed) if (total > 0 and speed > 0) else "--"
    line = ui.render_progress(name, downloaded, total, speed, eta, _fmt_size, threads=threads)
    sys.stdout.write(line)
    sys.stdout.flush()


def _download_single(
    resp: object,
    tmp: Path,
    name: str,
    total: int,
    start: float,
) -> int:
    downloaded = 0
    last_draw = 0.0
    with tmp.open("wb") as fh:
        while True:
            chunk = resp.read(65536)  # type: ignore[attr-defined]
            if not chunk:
                break
            fh.write(chunk)
            downloaded += len(chunk)
            now = time.monotonic()
            if now - last_draw >= 0.1 or (total and downloaded >= total):
                _draw_progress(name, downloaded, total, start)
                last_draw = now
    return downloaded


def _download_multithreaded(
    url: str,
    tmp: Path,
    name: str,
    total: int,
    threads: int,
    timeout: int,
    start: float,
) -> int:
    workers = min(threads, max(2, total // 65536))
    chunk_size = (total + workers - 1) // workers
    ranges = [
        (i * chunk_size, min(total - 1, (i + 1) * chunk_size - 1))
        for i in range(workers)
        if i * chunk_size < total
    ]

    with tmp.open("wb") as fh:
        fh.truncate(total)

    write_lock = threading.Lock()
    progress_lock = threading.Lock()
    state = {"downloaded": 0, "last_draw": 0.0}

    with tmp.open("r+b") as fh:
        def _fetch_range(r_start: int, r_end: int) -> None:
            pos = r_start
            for attempt in range(3):
                try:
                    req = urllib.request.Request(
                        url,
                        headers={
                            "User-Agent": "POCOROOTNext/1.0",
                            "Range": f"bytes={pos}-{r_end}",
                        },
                    )
                    with urllib.request.urlopen(req, timeout=timeout) as resp:
                        if getattr(resp, "status", None) not in (200, 206):
                            raise RuntimeError(f"Unexpected HTTP status {getattr(resp, 'status', None)}")
                        while pos <= r_end:
                            data = resp.read(65536)
                            if not data:
                                break
                            # Trim if server returned more than requested (e.g. 200 fallback)
                            max_len = r_end - pos + 1
                            if len(data) > max_len:
                                data = data[:max_len]
                            with write_lock:
                                fh.seek(pos)
                                fh.write(data)
                            pos += len(data)
                            with progress_lock:
                                state["downloaded"] += len(data)
                                now = time.monotonic()
                                if now - state["last_draw"] >= 0.1 or state["downloaded"] >= total:
                                    _draw_progress(name, state["downloaded"], total, start, len(ranges))
                                    state["last_draw"] = now
                    if pos > r_end:
                        return
                    raise RuntimeError(f"Short range read: stopped at {pos} of {r_end}")
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(0.3 * (attempt + 1))

        with ThreadPoolExecutor(max_workers=len(ranges)) as pool:
            futures = [pool.submit(_fetch_range, s, e) for s, e in ranges]
            for fut in futures:
                fut.result()

    return state["downloaded"]


def download_with_progress(
    url: str,
    dest: Path,
    *,
    expected_size: int | None = None,
    label: str | None = None,
    timeout: int = 60,
    threads: int = 16,
) -> Path:
    """Download URL atomically to .part using up to 16 HTTP Range threads with live progress."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    name = label or dest.name
    use_range_probe = threads > 1 and (expected_size is None or expected_size >= 131072)
    headers = {"User-Agent": "POCOROOTNext/1.0"}
    if use_range_probe:
        headers["Range"] = "bytes=0-0"
    req = urllib.request.Request(url, headers=headers)

    try:
        start = time.monotonic()
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", None)
            cr = resp.headers.get("Content-Range", "")
            cr_total = 0
            if "/" in cr:
                tail = cr.rsplit("/", 1)[-1].strip()
                if tail.isdigit():
                    cr_total = int(tail)
            hdr_len = resp.headers.get("Content-Length")
            hdr_total = int(hdr_len) if hdr_len and hdr_len.isdigit() else 0
            total = expected_size or cr_total or hdr_total
            final_url = resp.geturl() if hasattr(resp, "geturl") else url

            if use_range_probe and status == 206 and total >= 131072:
                resp.read()
                active_threads = min(threads, max(2, total // 65536))
                downloaded = _download_multithreaded(final_url, tmp, name, total, threads, timeout, start)
            elif use_range_probe and status == 206:
                resp.read()
                active_threads = 1
                full_req = urllib.request.Request(final_url, headers={"User-Agent": "POCOROOTNext/1.0"})
                with urllib.request.urlopen(full_req, timeout=timeout) as full_resp:
                    downloaded = _download_single(full_resp, tmp, name, total, start)
            else:
                active_threads = 1
                downloaded = _download_single(resp, tmp, name, total, start)

            _draw_progress(name, downloaded, total, start, active_threads)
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
