"""Cross-platform KernelSU-Next LKM init_boot.img / boot.img fetcher & patcher on client PC."""

from __future__ import annotations

import bz2
import hashlib
import io
import json
import lzma
import os
import platform
import re
import shutil
import struct
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
import zlib
from pathlib import Path

from adb_fastboot import ToolNotFoundError, adb_shell, download_with_progress, find_tool, run_cmd

XIAOMI_CDN_HOSTS = (
    "https://cdnorg.d.miui.com",
    "https://bigota.d.miui.com",
    "https://hugeota.d.miui.com",
)


def _atomic_download(url: str, dest: Path, expected_size: int | None = None) -> Path:
    """Download URL to a .part temp file with live progress bar, verify size, and atomically rename."""
    return download_with_progress(url, dest, expected_size=expected_size, label=dest.name)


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
                _atomic_download(asset["browser_download_url"], local, asset.get("size"))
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
                    _atomic_download(asset["browser_download_url"], apk_path, asset.get("size"))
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


def has_boot_magic(img: Path) -> bool:
    """Return True if img exists and starts with Android boot image magic 'ANDROID!'."""
    if not img.is_file() or img.stat().st_size < 8:
        return False
    with img.open("rb") as f:
        return f.read(8) == b"ANDROID!"


def is_ksu_patched_image(img: Path, magiskboot: str | None = None) -> bool:
    """Return True if img already contains KernelSU markers (init.real or kernelsu.ko)."""
    if not img.is_file() or img.stat().st_size == 0:
        return False
    if magiskboot and has_boot_magic(img):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            try:
                unpack = subprocess.run([magiskboot, "unpack", str(img)], cwd=work, check=False, capture_output=True)
                if unpack.returncode == 0 and (work / "ramdisk.cpio").is_file():
                    for entry in ("init.real", "kernelsu.ko"):
                        chk = subprocess.run(
                            [magiskboot, "cpio", "ramdisk.cpio", f"exists {entry}"],
                            cwd=work,
                            check=False,
                            capture_output=True,
                        )
                        if chk.returncode == 0:
                            return True
                    return False
            except OSError:
                pass
    return b"kernelsu.ko" in img.read_bytes()


def _kmi_to_hint(kmi: str) -> str:
    """Convert GKI KMI (e.g. 'android14-6.1') to kernel vermagic prefix (e.g. '6.1.')."""
    if "-" in kmi:
        ver = kmi.rsplit("-", 1)[-1].strip()
        if ver and ver[0].isdigit():
            return ver if ver.endswith(".") else f"{ver}."
    return "6.6."


def extract_ksud_lkm_blobs(
    ksud_bin: Path,
    out_dir: Path,
    kmi_hint: str = "6.6.",
    kmi: str = "",
) -> tuple[Path, Path]:
    """Extract embedded ksuinit and kernelsu.ko ELF blobs from ksud using raw-deflate scan."""
    data = ksud_bin.read_bytes()
    ksuinit_blob: bytes | None = None
    candidates: list[tuple[str, bytes]] = []
    hint_bytes = f"vermagic={kmi_hint}".encode()

    i = 0x30000
    end = len(data) - 512
    while i < end:
        if (data[i] & 0x06) != 0x06:
            try:
                d = zlib.decompressobj(-15)
                head = d.decompress(data[i : i + 512])
                if head.startswith(b"\x7fELF"):
                    chunk = data[i : i + 4_000_000]
                    d2 = zlib.decompressobj(-15)
                    full = d2.decompress(chunk)
                    if d2.eof:
                        if b"init.real" in full and b"/kernelsu.ko" in full and ksuinit_blob is None:
                            ksuinit_blob = full
                        elif b"name=kernelsu\x00" in full and hint_bytes in full:
                            vidx = full.find(b"vermagic=")
                            vm = full[vidx : vidx + 80].split(b"\x00", 1)[0].decode("utf-8", errors="ignore")
                            candidates.append((vm, full))
                        consumed = len(chunk) - len(d2.unused_data)
                        i += max(1, consumed)
                        continue
            except zlib.error:
                pass
        i += 1

    if not ksuinit_blob:
        raise RuntimeError(f"Could not find embedded ksuinit inside {ksud_bin}")
    if not candidates:
        raise RuntimeError(f"Could not find embedded kernelsu.ko (vermagic={kmi_hint}) inside {ksud_bin}")

    chosen_ko = candidates[0][1]
    if len(candidates) > 1 and kmi:
        m = re.match(r"^android(\d+)-", kmi.strip().lower())
        if m:
            gen_tag = f"android{m.group(1)}"
            by_gen = [blob for vm, blob in candidates if gen_tag in vm]
            if by_gen:
                chosen_ko = by_gen[0]
            else:
                non_android = [blob for vm, blob in candidates if "android" not in vm]
                if non_android:
                    chosen_ko = non_android[0]

    ksuinit_path = out_dir / "ksuinit"
    ko_path = out_dir / "kernelsu.ko"
    ksuinit_path.write_bytes(ksuinit_blob)
    ko_path.write_bytes(chosen_ko)
    return ksuinit_path, ko_path


def _pb_read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    val = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7


def _pb_iter_fields(buf: bytes):
    pos = 0
    n = len(buf)
    while pos < n:
        tag, pos = _pb_read_varint(buf, pos)
        field = tag >> 3
        wire = tag & 7
        if wire == 0:
            val, pos = _pb_read_varint(buf, pos)
            yield field, wire, val
        elif wire == 2:
            ln, pos = _pb_read_varint(buf, pos)
            yield field, wire, buf[pos : pos + ln]
            pos += ln
        elif wire == 1:
            pos += 8
        elif wire == 5:
            pos += 4
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire}")


def _pb_parse_manifest(manifest_bytes: bytes) -> tuple[int, dict[str, dict[str, object]]]:
    def _extent(b: bytes) -> tuple[int, int]:
        sb, nb = 0, 0
        for f, w, v in _pb_iter_fields(b):
            if f == 1 and w == 0:
                sb = v
            elif f == 2 and w == 0:
                nb = v
        return sb, nb

    def _part_info(b: bytes) -> tuple[int, bytes]:
        sz, dg = 0, b""
        for f, w, v in _pb_iter_fields(b):
            if f == 1 and w == 0:
                sz = v
            elif f == 2 and w == 2:
                dg = v
        return sz, dg

    def _op(b: bytes) -> dict[str, object]:
        op_type, data_offset, data_length = 0, 0, 0
        src_ext: list[tuple[int, int]] = []
        dst_ext: list[tuple[int, int]] = []
        for f, w, v in _pb_iter_fields(b):
            if f == 1 and w == 0:
                op_type = v
            elif f == 2 and w == 0:
                data_offset = v
            elif f == 3 and w == 0:
                data_length = v
            elif f == 4 and w == 2:
                src_ext.append(_extent(v))
            elif f == 6 and w == 2:
                dst_ext.append(_extent(v))
        return {
            "type": op_type,
            "data_offset": data_offset,
            "data_length": data_length,
            "src_extents": src_ext,
            "dst_extents": dst_ext,
        }

    block_size = 4096
    partitions: dict[str, dict[str, object]] = {}
    for f, w, v in _pb_iter_fields(manifest_bytes):
        if f == 3 and w == 0:
            block_size = v
        elif f == 13 and w == 2:
            name, old_info, new_info, ops = "", (0, b""), (0, b""), []
            for pf, pw, pv in _pb_iter_fields(v):
                if pf == 1 and pw == 2:
                    name = pv.decode("utf-8")
                elif pf == 6 and pw == 2:
                    old_info = _part_info(pv)
                elif pf == 7 and pw == 2:
                    new_info = _part_info(pv)
                elif pf == 8 and pw == 2:
                    ops.append(_op(pv))
            partitions[name] = {
                "name": name,
                "old_size": old_info[0],
                "old_hash": old_info[1],
                "new_size": new_info[0],
                "new_hash": new_info[1],
                "ops": ops,
            }
    return block_size, partitions


def extract_boot_from_ota_payload(
    source_path: Path,
    partition: str,
    out_img: Path,
    *,
    base_stock: Path | None = None,
) -> tuple[Path, str]:
    """Extract & SHA-256 verify init_boot/boot from a Full or Delta OTA .zip or payload.bin (CrAU v2)."""
    if not source_path.is_file():
        raise FileNotFoundError(f"OTA source not found: {source_path}")

    def _run_stream(pf: io.IOBase) -> str:
        magic = pf.read(4)
        if magic != b"CrAU":
            raise ValueError("Invalid CrAU payload.bin magic")
        version = struct.unpack(">Q", pf.read(8))[0]
        if version != 2:
            raise ValueError(f"Unsupported payload.bin version {version} (expected 2)")
        manifest_size = struct.unpack(">Q", pf.read(8))[0]
        sig_size = struct.unpack(">I", pf.read(4))[0]
        manifest_bytes = pf.read(manifest_size)
        pf.read(sig_size)
        data_offset = 24 + manifest_size + sig_size

        block_size, partitions = _pb_parse_manifest(manifest_bytes)
        part = partitions.get(partition) or partitions.get("init_boot") or partitions.get("boot")
        if part is None:
            raise RuntimeError(f"Partition '{partition}' (or fallback boot) not found in payload.bin")

        ops: list[dict[str, object]] = part["ops"]  # type: ignore[assignment]
        old_data: bytes | None = None
        if any(int(op["type"]) == 4 for op in ops):  # SOURCE_COPY
            old_hash: bytes = part["old_hash"]  # type: ignore[assignment]
            if base_stock is not None and base_stock.is_file():
                cand = base_stock.read_bytes()
                if not old_hash or hashlib.sha256(cand).digest() == old_hash:
                    old_data = cand
            if old_data is None:
                raise RuntimeError(
                    f"Delta OTA requires base stock image matching SHA-256 {old_hash.hex()}"
                )

        new_size = int(part["new_size"])  # type: ignore[arg-type]
        if new_size <= 0:
            raise ValueError(f"Invalid new_size={new_size} for partition {part['name']}")
        buf = bytearray(new_size)
        for op in ops:
            t = int(op["type"])  # type: ignore[arg-type]
            dst_extents: list[tuple[int, int]] = op["dst_extents"]  # type: ignore[assignment]
            if t == 6:  # ZERO
                chunk = b"\x00" * sum(nb * block_size for _, nb in dst_extents)
            elif t == 4:  # SOURCE_COPY
                assert old_data is not None
                src_extents: list[tuple[int, int]] = op["src_extents"]  # type: ignore[assignment]
                chunk = b"".join(old_data[sb * block_size : (sb + nb) * block_size] for sb, nb in src_extents)
            else:
                pf.seek(data_offset + int(op["data_offset"]))  # type: ignore[arg-type]
                data_len = int(op["data_length"])  # type: ignore[arg-type]
                raw = pf.read(data_len)
                if len(raw) != data_len:
                    raise RuntimeError(f"Short read in payload.bin for {part['name']}")
                if t == 0:  # REPLACE
                    chunk = raw
                elif t == 1:  # REPLACE_BZ
                    chunk = bz2.decompress(raw)
                elif t == 8:  # REPLACE_XZ
                    chunk = lzma.decompress(raw)
                else:
                    raise RuntimeError(f"Unsupported payload InstallOperation type={t} in {part['name']}")

            pos = 0
            for sb, nb in dst_extents:
                off = sb * block_size
                ln = nb * block_size
                buf[off : off + ln] = chunk[pos : pos + ln]
                pos += ln

        img_bytes = bytes(buf)
        new_hash: bytes = part["new_hash"]  # type: ignore[assignment]
        if new_hash:
            got = hashlib.sha256(img_bytes).digest()
            if got != new_hash:
                raise RuntimeError(
                    f"SHA-256 mismatch for {part['name']}: got {got.hex()} != expected {new_hash.hex()}"
                )

        out_img.parent.mkdir(parents=True, exist_ok=True)
        part_tmp = out_img.with_name(f"{out_img.name}.part")
        part_tmp.write_bytes(img_bytes)
        os.replace(part_tmp, out_img)

        detected_kmi = ""
        boot_part = partitions.get("boot")
        if boot_part is not None:
            for op in boot_part["ops"]:  # type: ignore[attr-defined]
                t = int(op["type"])
                if t not in (0, 1, 8):
                    continue
                pf.seek(data_offset + int(op["data_offset"]))
                raw = pf.read(int(op["data_length"]))
                try:
                    chunk = raw if t == 0 else (bz2.decompress(raw) if t == 1 else lzma.decompress(raw))
                except Exception:
                    continue
                m = re.search(rb"Linux version (\d+\.\d+)\.\d+-android(\d+)", chunk)
                if m:
                    detected_kmi = f"android{m.group(2).decode()}-{m.group(1).decode()}"
                    break
        return detected_kmi

    if zipfile.is_zipfile(source_path):
        with zipfile.ZipFile(source_path, "r") as zf:
            if "payload.bin" not in zf.namelist():
                raise FileNotFoundError(f"No payload.bin found inside {source_path}")
            info = zf.getinfo("payload.bin")
            with zf.open("payload.bin", "r") as zpf:
                if info.compress_type == zipfile.ZIP_STORED:
                    kmi = _run_stream(zpf)
                else:
                    kmi = _run_stream(io.BytesIO(zpf.read()))
    else:
        with source_path.open("rb") as f:
            kmi = _run_stream(f)

    return out_img, kmi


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
            if entry.is_file() and (name_low.endswith(".tgz") or name_low.endswith(".tar.gz") or name_low.endswith(".zip")):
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
            _atomic_download(url, out_path)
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
    partition: str = "",
    allow_major_fallback: bool = False,
    repo: str = "3114asi/POCOROOTNext",
    tag: str = "boots",
) -> Path | None:
    """Download stock init_boot/boot image for codename+ROM from GitHub Releases."""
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
    r_low = rom_version.strip().lower()
    h_num = hos_tag.replace("HOS", "").lower()

    chosen = None
    part_suffix = f"-{partition.lower()}.img" if partition else ""

    def _matches(name: str) -> bool:
        if not name.endswith(".img"):
            return False
        if part_suffix:
            return name.endswith(part_suffix)
        return True

    # 1. Exact codename + rom_version token-boundary match
    if r_low:
        exact_prefixes = (f"{c_low}-{r_low}-", f"{c_low}-{r_low}.")
        for a in assets:
            name = a.get("name", "").lower()
            if name.startswith(exact_prefixes) and _matches(name):
                chosen = a
                break
    # 2. Optional fallback ONLY when rom_version is unknown and explicitly allowed
    if chosen is None and not r_low and allow_major_fallback and h_num:
        for a in assets:
            name = a.get("name", "").lower()
            if name.startswith(f"{c_low}-os{h_num}") and _matches(name):
                chosen = a
                break

    if chosen is None:
        return None

    if out_img.is_file() and out_img.stat().st_size == chosen.get("size"):
        return out_img

    print(f"[*] Downloading stock boot from GitHub Release ({chosen['name']})...")
    return download_with_progress(
        chosen["browser_download_url"],
        out_img,
        expected_size=chosen.get("size"),
        label=chosen["name"],
    )


def pull_boot_from_device(
    adb_bin: str,
    out_img: Path,
    partition: str = "init_boot",
    *,
    repo_root: Path | None = None,
    allow_patched: bool = False,
) -> Path:
    """Pull stock init_boot (or boot) from connected device, rejecting already-patched images by default."""
    uid_out = adb_shell(adb_bin, "id", check=False)
    use_su = "uid=0" not in uid_out
    if use_su:
        su_uid = adb_shell(adb_bin, "id", su=True, check=False)
        if "uid=0" not in su_uid:
            raise RuntimeError(
                "Cannot dump partition from stock non-rooted Android without custom recovery."
            )

    mb_bin: str | None = None
    if repo_root is not None:
        try:
            mb_bin = find_tool("magiskboot", repo_root)
        except ToolNotFoundError:
            mb_bin = None

    out_img.parent.mkdir(parents=True, exist_ok=True)
    part_path = out_img.with_name(f"{out_img.name}.part")

    if use_su and not allow_patched:
        cur_fp = adb_shell(adb_bin, "getprop ro.build.fingerprint", check=False).strip()
        staged_fp = adb_shell(adb_bin, "cat /data/adb/pocoroot/stock_init_boot.fp 2>/dev/null || true", su=True, check=False).strip()
        if cur_fp and staged_fp == cur_fp:
            staged_tmp = "/data/local/tmp/pocoroot_staged_stock.img"
            cp_out = adb_shell(
                adb_bin,
                f"[ -s /data/adb/pocoroot/stock_init_boot.img ] && cp -f /data/adb/pocoroot/stock_init_boot.img {staged_tmp} && chmod 644 {staged_tmp} && echo OK",
                su=True,
                check=False,
            )
            if cp_out.strip() == "OK":
                try:
                    run_cmd([adb_bin, "pull", staged_tmp, str(part_path)], check=True)
                finally:
                    adb_shell(adb_bin, f"rm -f {staged_tmp}", su=True, check=False)
                if has_boot_magic(part_path) and not is_ksu_patched_image(part_path, mb_bin):
                    os.replace(part_path, out_img)
                    return out_img
                part_path.unlink(missing_ok=True)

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
    try:
        run_cmd([adb_bin, "pull", remote_tmp, str(part_path)], check=True)
    finally:
        adb_shell(adb_bin, f"rm -f {remote_tmp}", su=use_su, check=False)

    if not has_boot_magic(part_path):
        part_path.unlink(missing_ok=True)
        raise RuntimeError(f"Pulled image from {block_path} is missing ANDROID! boot header.")
    if not allow_patched and is_ksu_patched_image(part_path, mb_bin):
        part_path.unlink(missing_ok=True)
        raise RuntimeError(f"Partition {block_path} is already patched with KernelSU; refusing to use as stock image.")

    os.replace(part_path, out_img)
    return out_img


def resolve_stock_image(
    source_path: Path,
    partition: str,
    work_dir: Path,
    *,
    base_stock: Path | None = None,
) -> Path:
    """Resolve a stock image from a raw .img, extracted ROM dir, Fastboot .tgz/.tar.gz, OTA .zip, or payload.bin."""
    if source_path.is_file() and source_path.suffix == ".img":
        return source_path

    if source_path.is_file() and (source_path.suffix.lower() == ".zip" or source_path.name == "payload.bin"):
        extracted = work_dir / f"{partition}.img"
        out, _kmi = extract_boot_from_ota_payload(source_path, partition, extracted, base_stock=base_stock)
        return out

    if source_path.is_dir():
        for cand in (
            source_path / f"{partition}.img",
            source_path / "images" / f"{partition}.img",
            source_path / "boot.img",
            source_path / "images" / "boot.img",
        ):
            if cand.is_file():
                return cand
        payload_cand = source_path / "payload.bin"
        if payload_cand.is_file():
            extracted = work_dir / f"{partition}.img"
            out, _kmi = extract_boot_from_ota_payload(payload_cand, partition, extracted, base_stock=base_stock)
            return out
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
    kmi_hint: str = "",
    base_stock: Path | None = None,
) -> Path:
    """Patch a stock init_boot/boot image (idempotently) with KernelSU-Next (--allow-shell) and verify output."""
    out_img.parent.mkdir(parents=True, exist_ok=True)
    effective_hint = kmi_hint or _kmi_to_hint(kmi)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stock_img = resolve_stock_image(stock_source, partition, work, base_stock=base_stock)
        local_stock = work / "stock_init_boot.img"
        shutil.copy2(stock_img, local_stock)

        ksud_path = ksud_bin if (ksud_bin and ksud_bin.is_file()) else ensure_ksud(repo_root)
        magiskboot = ensure_magiskboot(repo_root)
        ksuinit_path, ko_path = extract_ksud_lkm_blobs(ksud_path, work, kmi_hint=effective_hint, kmi=kmi)

        ksu_cfg = work / "ksu_config"
        ksu_cfg.write_text("allow_shell=1 force_feature=su_compat:1,shell_su_adb_only:0 bundled=1", encoding="utf-8")

        subprocess.run([magiskboot, "unpack", str(local_stock)], cwd=work, check=True, capture_output=True)
        has_init_real = (
            subprocess.run(
                [magiskboot, "cpio", "ramdisk.cpio", "exists init.real"],
                cwd=work,
                check=False,
                capture_output=True,
            ).returncode
            == 0
        )
        cpio_args = [] if has_init_real else ["mv init init.real"]
        cpio_args.extend([
            f"add 0755 init {ksuinit_path}",
            f"add 0755 kernelsu.ko {ko_path}",
            f"add 0644 ksu_config {ksu_cfg}",
        ])
        subprocess.run([magiskboot, "cpio", "ramdisk.cpio", *cpio_args], cwd=work, check=True, capture_output=True)
        subprocess.run(
            [magiskboot, "repack", str(local_stock), str(out_img)],
            cwd=work,
            check=True,
            capture_output=True,
        )

        if has_boot_magic(local_stock):
            if not has_boot_magic(out_img):
                raise RuntimeError(f"Repacked image missing ANDROID! magic: {out_img}")
            if out_img.stat().st_size != local_stock.stat().st_size:
                raise RuntimeError(
                    f"Repacked image size mismatch ({out_img.stat().st_size} != {local_stock.stat().st_size})"
                )
            verify_dir = work / "verify"
            verify_dir.mkdir()
            subprocess.run([magiskboot, "unpack", str(out_img)], cwd=verify_dir, check=True, capture_output=True)
            for req in ("init.real", "kernelsu.ko"):
                chk = subprocess.run(
                    [magiskboot, "cpio", "ramdisk.cpio", f"exists {req}"],
                    cwd=verify_dir,
                    check=False,
                    capture_output=True,
                )
                if chk.returncode != 0:
                    raise RuntimeError(f"Repacked image is missing required ramdisk entry '{req}'")
            subprocess.run([magiskboot, "cpio", "ramdisk.cpio", "extract init init.out"], cwd=verify_dir, check=True, capture_output=True)
            subprocess.run([magiskboot, "cpio", "ramdisk.cpio", "extract init.real init.real.out"], cwd=verify_dir, check=True, capture_output=True)
            init_bytes = (verify_dir / "init.out").read_bytes()
            init_real_bytes = (verify_dir / "init.real.out").read_bytes()
            if init_bytes != ksuinit_path.read_bytes():
                raise RuntimeError("Repacked init does not match ksuinit")
            if init_bytes == init_real_bytes:
                raise RuntimeError("CRITICAL: init.real equals ksuinit (PID-1 bootloop risk)")

    return out_img
