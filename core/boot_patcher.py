"""Cross-platform KernelSU-Next LKM init_boot.img / boot.img puller & patcher."""

from __future__ import annotations

import shutil
import subprocess
import tarfile
import tempfile
import zlib
from pathlib import Path

from adb_fastboot import adb_shell, find_tool, run_cmd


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


def pull_boot_from_device(adb_bin: str, out_img: Path, partition: str = "init_boot") -> Path:
    """Pull stock init_boot (or boot) directly from the connected device (requires root or custom recovery)."""
    uid_out = adb_shell(adb_bin, "id", check=False)
    use_su = "uid=0" not in uid_out
    if use_su:
        su_uid = adb_shell(adb_bin, "id", su=True, check=False)
        if "uid=0" not in su_uid:
            raise RuntimeError(
                "Cannot dump partition from stock non-rooted Android.\n"
                "Options:\n"
                "  1. Boot temporary custom recovery (e.g. 'fastboot boot twrp.img') and re-run --pull-boot.\n"
                "  2. Or pass your stock image / Fastboot ROM .tgz to --patch-boot <path>."
            )

    slot = adb_shell(adb_bin, "getprop ro.boot.slot_suffix", check=False).strip()
    candidates = [f"{partition}{slot}", partition, f"boot{slot}", "boot"]
    block_path = ""
    chosen_part = ""
    for cand in candidates:
        probe = adb_shell(
            adb_bin,
            f"ls -L /dev/block/by-name/{cand} 2>/dev/null || true",
            su=use_su,
            check=False,
        )
        if probe.strip():
            block_path = f"/dev/block/by-name/{cand}"
            chosen_part = cand
            break

    if not block_path:
        raise RuntimeError(f"Could not locate {partition} or boot block device on phone.")

    remote_tmp = f"/data/local/tmp/stock_{chosen_part}.img"
    adb_shell(adb_bin, f"dd if={block_path} of={remote_tmp} bs=4096 && chmod 644 {remote_tmp}", su=use_su)
    out_img.parent.mkdir(parents=True, exist_ok=True)
    run_cmd([adb_bin, "pull", remote_tmp, str(out_img)], check=True)
    adb_shell(adb_bin, f"rm -f {remote_tmp}", su=use_su, check=False)
    return out_img


def resolve_stock_image(source_path: Path, partition: str, work_dir: Path) -> Path:
    """Resolve a stock image from a raw .img file, extracted ROM directory, or Fastboot .tgz/.tar.gz archive."""
    if source_path.is_file() and source_path.suffix == ".img":
        return source_path

    if source_path.is_dir():
        for cand in (
            source_path / f"{partition}.img",
            source_path / "images" / f"{partition}.img",
            source_path / "boot.img",
            source_path / "images" / "boot.img",
        ):
            if cand.is_file():
                return cand
        raise FileNotFoundError(f"Could not find {partition}.img or boot.img in {source_path}")

    if source_path.is_file() and (source_path.name.endswith(".tgz") or source_path.name.endswith(".tar.gz")):
        with tarfile.open(source_path, "r:gz") as tf:
            target_names = (f"images/{partition}.img", f"{partition}.img", "images/boot.img", "boot.img")
            for member in tf.getmembers():
                if member.isfile() and any(member.name.endswith(t) for t in target_names):
                    extracted = work_dir / Path(member.name).name
                    src = tf.extractfile(member)
                    if src is None:
                        continue
                    extracted.write_bytes(src.read())
                    return extracted
        raise FileNotFoundError(f"Could not find {partition}.img or boot.img inside {source_path}")

    raise FileNotFoundError(f"Unsupported stock boot source: {source_path}")


def patch_init_boot(
    stock_source: Path,
    out_img: Path,
    ksud_bin: Path,
    repo_root: Path,
    *,
    partition: str = "init_boot",
    kmi_hint: str = "6.6.",
) -> Path:
    """Patch a stock init_boot.img (or extract from ROM folder/.tgz) with KernelSU-Next ksuinit and kernelsu.ko."""
    if not ksud_bin.is_file():
        raise FileNotFoundError(f"ksud binary not found: {ksud_bin}")

    magiskboot = find_tool("magiskboot", repo_root)
    out_img.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stock_img = resolve_stock_image(stock_source, partition, work)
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
