"""Cross-platform KernelSU-Next LKM init_boot.img / boot.img fetcher & patcher on client PC."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
import zlib
from pathlib import Path

from adb_fastboot import ToolNotFoundError, adb_shell, find_tool, run_cmd

XIAOMI_CDN_HOSTS = (
    "https://cdnorg.d.miui.com",
    "https://bigota.d.miui.com",
    "https://hugeota.d.miui.com",
)


def _atomic_download(url: str, dest: Path, expected_size: int | None = None) -> Path:
    """Download URL to a .part temp file, verify size, and atomically rename."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    try:
        urllib.request.urlretrieve(url, tmp)
        if expected_size and tmp.stat().st_size != expected_size:
            raise RuntimeError(f"Incomplete download for {dest.name}: got {tmp.stat().st_size} of {expected_size} bytes")
        tmp.replace(dest)
        return dest
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def ensure_host_ksud(repo_root: Path) -> Path | None:
    """Locate or download native host ksud binary (Linux/macOS) for official 'ksud boot-patch --allow-shell'."""
    sys_name = platform.system().lower()
    mach = platform.machine().lower()
    is_arm = "aarch64" in mach or "arm64" in mach

    if sys_name == "linux":
        asset_name = "ksud-aarch64-unknown-linux-musl" if is_arm else "ksud-x86_64-unknown-linux-musl"
    elif sys_name == "darwin":
        asset_name = "ksud-aarch64-apple-darwin" if is_arm else "ksud-x86_64-apple-darwin"
    else:
        return None

    local = repo_root / "tools" / asset_name
    if local.is_file():
        return local

    api_url = "https://api.github.com/repos/KernelSU-Next/KernelSU-Next/releases/latest"
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for asset in data.get("assets", []):
            if asset.get("name") == asset_name:
                local.parent.mkdir(parents=True, exist_ok=True)
                print(f"[*] Downloading {asset_name} from KernelSU-Next...")
                urllib.request.urlretrieve(asset["browser_download_url"], local)
                local.chmod(0o755)
                return local
    except Exception:
        pass
    return None


def ensure_ksud(repo_root: Path) -> Path:
    """Locate local ksud-uapi6-arm64 (33455+) or download atomically from POCOROOTNext 'tools' release."""
    local = repo_root / "userspace" / "ksud-uapi6-arm64"
    if local.is_file() and local.stat().st_size >= 5_000_000:
        return local

    for api_url in (
        "https://api.github.com/repos/3114asi/POCOROOTNext/releases/tags/tools",
        "https://api.github.com/repos/KernelSU-Next/KernelSU-Next/releases/latest",
    ):
        try:
            req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for asset in data.get("assets", []):
                name = asset.get("name", "")
                if name == "ksud-uapi6-arm64" or ("ksud" in name and ("aarch64" in name or "arm64" in name)):
                    print(f"[*] Downloading {name}...")
                    _atomic_download(asset["browser_download_url"], local, asset.get("size"))
                    local.chmod(0o755)
                    return local
        except Exception as exc:
            print(f"[!] Warning: {api_url} failed ({exc})")
            continue
    raise FileNotFoundError(f"Could not find or download valid ksud into {local}")


def ensure_magiskboot(repo_root: Path) -> str:
    """Locate local magiskboot or auto-extract it from topjohnwu/Magisk APK on Linux."""
    try:
        return find_tool("magiskboot", repo_root)
    except ToolNotFoundError:
        pass

    sys_name = platform.system().lower()
    mach = platform.machine().lower()
    if sys_name == "linux":
        abi = "arm64-v8a" if ("aarch64" in mach or "arm64" in mach) else "x86_64"
        out_bin = repo_root / "tools" / "magiskboot"
        api_url = "https://api.github.com/repos/topjohnwu/Magisk/releases/latest"
        req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            if name.startswith("Magisk-") and name.endswith(".apk"):
                with tempfile.TemporaryDirectory() as tmp:
                    apk_path = Path(tmp) / name
                    print(f"[*] Downloading {name} to extract magiskboot ({abi})...")
                    urllib.request.urlretrieve(asset["browser_download_url"], apk_path)
                    with zipfile.ZipFile(apk_path) as zf:
                        target = f"lib/{abi}/libmagiskboot.so"
                        if target in zf.namelist():
                            out_bin.parent.mkdir(parents=True, exist_ok=True)
                            out_bin.write_bytes(zf.read(target))
                            out_bin.chmod(0o755)
                            return str(out_bin)

    raise ToolNotFoundError(
        f"magiskboot not found in {repo_root / 'tools'}. Place magiskboot (or magiskboot.exe) in tools/ or PATH."
    )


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


def find_local_stock_rom(
    repo_root: Path,
    codename: str,
    hos_tag: str,
    partition: str = "init_boot",
) -> Path | None:
    """Search local roms/ and user Downloads folders for a matching Fastboot ROM dir or .tgz."""
    home = Path.home()
    search_dirs = [
        repo_root / "roms",
        home / "Downloads",
        home / "Загрузки",
    ]
    hos_num = hos_tag.replace("HOS", "")  # e.g. "4"
    for base in search_dirs:
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            name_low = entry.name.lower()
            if codename.lower() not in name_low:
                continue
            if hos_num and f"os{hos_num}." not in name_low and f"hos{hos_num}" not in name_low:
                continue
            if entry.is_dir() and ((entry / "images" / f"{partition}.img").is_file() or (entry / f"{partition}.img").is_file()):
                return entry
            if entry.is_file() and (name_low.endswith(".tgz") or name_low.endswith(".tar.gz")):
                return entry
    return None


def download_stock_rom(repo_root: Path, rom_version: str, rom_filename: str) -> Path:
    """Download official Fastboot ROM .tgz from Xiaomi CDN into roms/."""
    roms_dir = repo_root / "roms"
    roms_dir.mkdir(parents=True, exist_ok=True)
    out_path = roms_dir / rom_filename
    if out_path.is_file():
        return out_path

    for host in XIAOMI_CDN_HOSTS:
        url = f"{host}/{rom_version}/{rom_filename}"
        print(f"[*] Downloading stock Fastboot ROM: {url}")
        try:
            tmp_path = roms_dir / f"{rom_filename}.part"
            urllib.request.urlretrieve(url, tmp_path)
            tmp_path.replace(out_path)
            return out_path
        except Exception as exc:
            print(f"[!] Mirror {host} failed: {exc}")

    raise RuntimeError(
        f"Failed to download stock ROM {rom_filename} from Xiaomi CDN. "
        "Download the Fastboot ROM .tgz manually and pass it to --patch-boot <path.tgz>."
    )


def download_stock_boot_from_release(
    codename: str,
    rom_version: str,
    hos_tag: str,
    out_img: Path,
    *,
    repo: str = "3114asi/POCOROOTNext",
    tag: str = "boots",
) -> Path | None:
    """Download stock 8 MB init_boot/boot image for codename+ROM from GitHub Releases."""
    api_url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": "POCOROOTNext/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[!] Could not query GitHub Release '{tag}': {exc}")
        return None

    assets = data.get("assets", [])
    c_low = codename.lower()
    r_low = rom_version.lower()
    h_num = hos_tag.replace("HOS", "").lower()

    chosen = None
    # 1. Exact codename + rom_version match
    if r_low:
        for a in assets:
            name = a.get("name", "").lower()
            if name.startswith(f"{c_low}-") and r_low in name and name.endswith(".img"):
                chosen = a
                break
    # 2. Fallback: codename + HOS major version (e.g. onyx-os4)
    if chosen is None and h_num:
        for a in assets:
            name = a.get("name", "").lower()
            if name.startswith(f"{c_low}-os{h_num}") and name.endswith(".img"):
                chosen = a
                break

    if chosen is None:
        return None

    if out_img.is_file() and out_img.stat().st_size == chosen.get("size"):
        return out_img

    out_img.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_img.with_suffix(".img.part")
    print(f"[*] Downloading stock boot from GitHub Release ({chosen['name']})...")
    urllib.request.urlretrieve(chosen["browser_download_url"], tmp_path)
    tmp_path.replace(out_img)
    return out_img


def pull_boot_from_device(adb_bin: str, out_img: Path, partition: str = "init_boot") -> Path:
    """Pull stock init_boot (or boot) directly from the connected device (requires root or custom recovery)."""
    uid_out = adb_shell(adb_bin, "id", check=False)
    use_su = "uid=0" not in uid_out
    if use_su:
        su_uid = adb_shell(adb_bin, "id", su=True, check=False)
        if "uid=0" not in su_uid:
            raise RuntimeError(
                "Cannot dump partition from stock non-rooted Android without custom recovery."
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
    repo_root: Path,
    *,
    ksud_bin: Path | None = None,
    partition: str = "init_boot",
    kmi: str = "android15-6.6",
    kmi_hint: str = "6.6.",
) -> Path:
    """Patch a stock init_boot.img (or extract from ROM folder/.tgz) with KernelSU-Next (--allow-shell)."""
    out_img.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stock_img = resolve_stock_image(stock_source, partition, work)
        local_stock = work / "stock_init_boot.img"
        shutil.copy2(stock_img, local_stock)

        # Use ksud-uapi6-arm64 (33455+ with Android 17 / 6.6.118 support) + magiskboot + ksu_config
        ksud_path = ksud_bin if (ksud_bin and ksud_bin.is_file()) else ensure_ksud(repo_root)
        magiskboot = ensure_magiskboot(repo_root)
        ksuinit_path, ko_path = extract_ksud_lkm_blobs(ksud_path, work, kmi_hint=kmi_hint)

        ksu_cfg = work / "ksu_config"
        ksu_cfg.write_text("allow_shell=1 force_feature=su_compat:1,shell_su_adb_only:0 bundled=1", encoding="utf-8")

        subprocess.run([magiskboot, "unpack", str(local_stock)], cwd=work, check=True, capture_output=True)
        subprocess.run(
            [
                magiskboot,
                "cpio",
                "ramdisk.cpio",
                "mv init init.real",
                f"add 0755 init {ksuinit_path}",
                f"add 0755 kernelsu.ko {ko_path}",
                f"add 0644 ksu_config {ksu_cfg}",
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
