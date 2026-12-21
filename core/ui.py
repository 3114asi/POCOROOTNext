"""Modern, zero-dependency cross-platform ANSI Terminal UI for POCOROOTNext."""

from __future__ import annotations

import os
import platform
import re
import shutil
import sys
from typing import Callable, Iterable

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
_VT_ENABLED: bool | None = None


def _enable_windows_vt() -> bool:
    if platform.system().lower() != "windows":
        return True
    try:
        import ctypes  # noqa: PLC0415

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            if kernel32.SetConsoleMode(handle, mode.value | 0x0004):
                return True
    except Exception:
        pass
    return False


def supports_color() -> bool:
    """Return True if stdout supports ANSI colors (respects NO_COLOR / FORCE_COLOR)."""
    global _VT_ENABLED
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False
    if _VT_ENABLED is None:
        _VT_ENABLED = _enable_windows_vt()
    return _VT_ENABLED


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def _c(text: str, *codes: str) -> str:
    if not codes or not supports_color():
        return text
    return f"\033[{';'.join(codes)}m{text}\033[0m"


# Semantic palette
def bold(t: str) -> str:
    return _c(t, "1")


def dim(t: str) -> str:
    return _c(t, "90")


def cyan(t: str) -> str:
    return _c(t, "96")


def green(t: str) -> str:
    return _c(t, "92")


def yellow(t: str) -> str:
    return _c(t, "93")


def red(t: str) -> str:
    return _c(t, "91")


def magenta(t: str) -> str:
    return _c(t, "95")


def white_bold(t: str) -> str:
    return _c(t, "1", "97")


def _term_width(default: int = 76) -> int:
    try:
        cols = shutil.get_terminal_size((default, 24)).columns
        return max(56, min(cols - 2, 92))
    except Exception:
        return default


def banner(title: str, subtitle: str = "") -> None:
    """Render a sleek rounded Unicode header box."""
    width = _term_width(72)
    inner = width - 2
    top = dim("╭" + "─" * inner + "╮")
    bot = dim("╰" + "─" * inner + "╯")
    title_vis = len(strip_ansi(title))
    pad_t = max(0, inner - 2 - title_vis)
    line1 = f"{dim('│')}  {cyan(bold(title))}{' ' * pad_t}{dim('│')}"
    print(top)
    print(line1)
    if subtitle:
        sub_vis = len(strip_ansi(subtitle))
        pad_s = max(0, inner - 2 - sub_vis)
        line2 = f"{dim('│')}  {dim(subtitle)}{' ' * pad_s}{dim('│')}"
        print(line2)
    print(bot)


def step_header(step_num: int, total_steps: int, title: str) -> None:
    """Render a modern step section divider."""
    width = _term_width(72)
    tag = f"[{step_num}/{total_steps}]"
    prefix = f"╭─ {tag}  {title} "
    fill_len = max(4, width - len(prefix))
    print()
    print(f"{cyan(bold('╭─'))} {magenta(bold(tag))}  {cyan(bold(title))} {dim('─' * fill_len)}")


def kv_card(title: str, rows: Iterable[tuple[str, str]]) -> None:
    """Render a rounded key-value status card."""
    items = list(rows)
    if not items:
        return
    width = _term_width(72)
    inner = width - 2
    key_w = max(len(k) for k, _ in items) + 2
    title_part = f" {title} "
    dash_count = max(2, inner - 1 - len(title_part))
    print(f"{dim('╭─')}{cyan(bold(title_part))}{dim('─' * dash_count + '╮')}")
    for k, v in items:
        v_vis = len(strip_ansi(v))
        pad = max(0, inner - 2 - key_w - v_vis)
        print(f"{dim('│')}  {dim(k.ljust(key_w))}{v}{' ' * pad}{dim('│')}")
    print(dim("╰" + "─" * inner + "╯"))


def log(msg: str) -> None:
    print(f"  {cyan('●')}  {msg}")


def ok(msg: str) -> None:
    print(f"  {green(bold('✔'))}  {green(msg)}")


def warn(msg: str) -> None:
    print(f"  {yellow(bold('▲'))}  {yellow(msg)}")


def die(msg: str, code: int = 1) -> None:
    print(f"  {red(bold('✖'))}  {red(msg)}", file=sys.stderr)
    raise SystemExit(code)


def render_progress(
    name: str,
    downloaded: int,
    total: int,
    speed: float,
    eta: str,
    fmt_size: Callable[[float], str],
    *,
    threads: int = 1,
) -> str:
    """Format a single-line Unicode progress bar with speed, thread count, and ETA."""
    short_name = name if len(name) <= 28 else name[:25] + "..."
    label_txt = cyan(bold(f"{short_name:<28}"))
    sep = dim("│")
    thr_txt = dim(f"[{threads}T]")
    eol = "\033[K" if supports_color() else "    "
    if total > 0:
        pct = min(100.0, downloaded * 100.0 / total)
        bar_w = 22
        filled = int(pct * bar_w // 100)
        done_part = (green if pct >= 100.0 else cyan)("█" * filled)
        rem_part = dim("░" * (bar_w - filled))
        pct_txt = (green if pct >= 100.0 else bold)(f"{pct:5.1f}%")
        size_txt = f"{fmt_size(downloaded)}/{fmt_size(total)}"
        spd_txt = magenta(f"{fmt_size(speed)}/s")
        eta_txt = yellow(f"ETA {eta}")
        return f"\r  {cyan('⬇')}  {label_txt} {done_part}{rem_part} {pct_txt} {sep} {size_txt} {sep} {spd_txt} {thr_txt} {sep} {eta_txt}{eol}"
    spd_txt = magenta(f"{fmt_size(speed)}/s")
    return f"\r  {cyan('⬇')}  {label_txt} {fmt_size(downloaded)} {sep} {spd_txt} {thr_txt}{eol}"
