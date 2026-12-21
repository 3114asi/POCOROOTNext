"""Cross-platform KernelSU-Next LKM init_boot.img patcher."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import zlib
from pathlib import Path

from adb_fastboot import find_tool


def extract_ksud_lkm_blobs(ksud_bin: Path, out_dir: Path, kmi_hint: str = "6.6.") -> tuple[Path, Path]:
    """Extract embedded ksuinit and kernelsu.ko ELF blobs from ksud using raw-deflate scan."""
    data = ksud_bin.read_bytes()
    ksuinit_blob: bytes | None = None
    kernelsu_ko_blob: bytes | None = None

    i = 0x30000
    end = len(data) - 512
    while i < end:
        if (data[i] & 0x06) != 0x06:
            try:
                d = zlib.decompressobj(-15)
                head = d.decompress(data[i : i + 512])
                if head.startswith(b"\x7fELF"):
                    d2 = zlib.decompressobj(-15)
                    full = d2.decompress(data[i : i + 4_000_000])
                    if d2.eof:
                        if b"init.real" in full and b"/kernelsu.ko" in full and ksuinit_blob is None:
                            ksuinit_blob = full
                        elif b"name=kernelsu\x00" in full and f"vermagic={kmi_hint}".encode() in full and kernelsu_ko_blob is None:
                            kernelsu_ko_blob = full
                        if ksuinit_blob and kernelsu_ko_blob:
                            break
                        i += 64
                        continue
            except zlib.error:
                pass
        i += 1

    if not ksuinit_blob:
        raise RuntimeError(f"Could not find embedded ksuinit inside {ksud_bin}")
    if not kernelsu_ko_blob:
        raise RuntimeError(f"Could not find embedded kernelsu.ko (vermagic={kmi_hint}) inside {ksud_bin}")

    ksuinit_path = out_dir / "ksuinit"
    ko_path = out_dir / "kernelsu.ko"
    ksuinit_path.write_bytes(ksuinit_blob)
    ko_path.write_bytes(kernelsu_ko_blob)
    return ksuinit_path, ko_path


def patch_init_boot(
    stock_img: Path,
    out_img: Path,
    ksud_bin: Path,
    repo_root: Path,
    *,
    kmi_hint: str = "6.6.",
) -> Path:
    """Patch a stock init_boot.img with KernelSU-Next ksuinit and kernelsu.ko."""
    if not stock_img.is_file():
        raise FileNotFoundError(f"Stock init_boot.img not found: {stock_img}")
    if not ksud_bin.is_file():
        raise FileNotFoundError(f"ksud binary not found: {ksud_bin}")

    magiskboot = find_tool("magiskboot", repo_root)
    out_img.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        ksuinit_path, ko_path = extract_ksud_lkm_blobs(ksud_bin, work, kmi_hint=kmi_hint)
        local_stock = work / "stock_init_boot.img"
        shutil.copy2(stock_img, local_stock)

        subprocess.run([magiskboot, "unpack", str(local_stock)], cwd=work, check=True, capture_output=True)
        subprocess.run(
            [
                magiskboot,
                "cpio",
                "ramdisk.cpio",
                "mv init init.real",
                f"add 0755 init {ksuinit_path}",
                f"add 0755 kernelsu.ko {ko_path}",
            ],
            cwd=work,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [magiskboot, "repack", str(local_stock), str(out_img)],
            cwd=work,
            check=True,
            capture_output=True,
        )

    return out_img
