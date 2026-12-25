"""Comprehensive multi-layer offline unit & integration tests for POCOROOTNext."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "core"))
sys.path.insert(0, str(REPO_ROOT / "tools"))

import adb_fastboot  # noqa: E402
import boot_patcher  # noqa: E402
import build_release  # noqa: E402
import device_guard  # noqa: E402
import i18n  # noqa: E402
import pocoroot  # noqa: E402
import sync_boots  # noqa: E402
import update_stack_versions  # noqa: E402


class TestAdbFastbootLayer(unittest.TestCase):
    def test_adb_shell_quoting_and_root_check(self) -> None:
        cp = subprocess.CompletedProcess(["adb"], 0, stdout="uid=0(root)\r\n", stderr="")
        with mock.patch.object(adb_fastboot, "run_cmd", return_value=cp) as m_run:
            out = adb_fastboot.adb_shell("adb", "echo 'hi'", su=True)
            self.assertEqual(out, "uid=0(root)")
            self.assertIn("su -c", m_run.call_args[0][0][2])
            self.assertTrue(adb_fastboot.adb_has_root("adb"))

    def test_wait_for_adb_retries_and_timeout(self) -> None:
        with mock.patch.object(adb_fastboot, "adb_available", side_effect=[False, True, True]), \
             mock.patch.object(adb_fastboot, "adb_shell", side_effect=["0", "1"]), \
             mock.patch("time.sleep"):
            adb_fastboot.wait_for_adb("adb", timeout_sec=10)

    def test_download_with_progress_multithreaded_16_threads(self) -> None:
        import http.server
        import threading

        payload = bytes((i % 251 for i in range(1_500_000)))
        small_payload = b"hello-small-range-file" * 100
        range_requests: list[str] = []
        lock = threading.Lock()

        class RangeHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                data = small_payload if self.path == "/small" else payload
                rng = self.headers.get("Range")
                if rng and rng.startswith("bytes="):
                    with lock:
                        range_requests.append(rng)
                    s_str, e_str = rng[6:].split("-", 1)
                    s = int(s_str)
                    e = int(e_str) if e_str else len(data) - 1
                    chunk = data[s : e + 1]
                    self.send_response(206)
                    self.send_header("Content-Range", f"bytes {s}-{e}/{len(data)}")
                    self.send_header("Content-Length", str(len(chunk)))
                    self.end_headers()
                    self.wfile.write(chunk)
                else:
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)

            def log_message(self, *_args: object) -> None:
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), RangeHandler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            port = srv.server_address[1]
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "big.bin"
                adb_fastboot.download_with_progress(
                    f"http://127.0.0.1:{port}/big",
                    dest,
                    expected_size=len(payload),
                    threads=16,
                )
                self.assertEqual(dest.read_bytes(), payload)
                # 1 probe + 16 worker range requests
                self.assertGreaterEqual(len(range_requests), 17)

                small_dest = Path(tmp) / "small.bin"
                adb_fastboot.download_with_progress(
                    f"http://127.0.0.1:{port}/small",
                    small_dest,
                    expected_size=None,
                    threads=16,
                )
                self.assertEqual(small_dest.read_bytes(), small_payload)
        finally:
            srv.shutdown()
            srv.server_close()

        with mock.patch.object(adb_fastboot, "adb_available", return_value=False), \
             mock.patch("time.sleep"), \
             mock.patch("time.time", side_effect=[0.0, 1.0, 999.0]):
            with self.assertRaises(TimeoutError):
                adb_fastboot.wait_for_adb("adb", timeout_sec=5)


class TestDeviceGuardLayer(unittest.TestCase):
    def test_parse_hos_tag(self) -> None:
        self.assertEqual(device_guard.parse_hos_tag("OS4.0.2.0.XOLMIXM"), "HOS4")
        self.assertEqual(device_guard.parse_hos_tag("OS3.0.304.0.WOLRUXM"), "HOS3")
        self.assertEqual(device_guard.parse_hos_tag("unknown"), "")

    def test_verify_fastboot_blocks_wrong_device_and_locked(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        with mock.patch.object(device_guard, "get_fastboot_info", return_value={"product": "onyx", "unlocked": "yes", "slot": "a"}):
            info = device_guard.verify_fastboot("fastboot", profile, expected_codename="onyx")
            self.assertEqual(info["product"], "onyx")

        with mock.patch.object(device_guard, "get_fastboot_info", return_value={"product": "peridot", "unlocked": "yes", "slot": "a"}):
            with self.assertRaises(device_guard.DeviceMismatchError):
                device_guard.verify_fastboot("fastboot", profile, expected_codename="onyx")

        with mock.patch.object(device_guard, "get_fastboot_info", return_value={"product": "onyx", "unlocked": "no", "slot": "a"}):
            with self.assertRaises(device_guard.DeviceMismatchError):
                device_guard.verify_fastboot("fastboot", profile, expected_codename="onyx", require_unlocked=True)

    def test_verify_adb_blocks_wrong_os_branch(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        good = {"device": "onyx", "vendor_device": "onyx", "codename": "onyx", "model": "POCO F7", "android": "17", "os_version": "OS4.0.2.0.XOLMIXM", "hos_tag": "HOS4", "kernel": "6.6.118"}
        with mock.patch.object(device_guard, "get_adb_info", return_value=good):
            device_guard.verify_adb("adb", profile, expected_codename="onyx", strict_os=True)

        bad_os = {**good, "os_version": "OS3.0.304.0.WOLRUXM", "android": "16"}
        with mock.patch.object(device_guard, "get_adb_info", return_value=bad_os):
            with self.assertRaises(device_guard.DeviceMismatchError):
                device_guard.verify_adb("adb", profile, expected_codename="onyx", strict_os=True)

    def test_resolve_profile_auto_detects_adb_and_fastboot(self) -> None:
        adb_info = {"device": "onyx", "vendor_device": "onyx", "codename": "onyx", "model": "POCO F7", "android": "17", "os_version": "OS4.0.2.0.XOLMIXM", "hos_tag": "HOS4", "kernel": "6.6.118"}
        with mock.patch.object(device_guard, "fastboot_available", return_value=False), \
             mock.patch.object(device_guard, "adb_available", return_value=True), \
             mock.patch.object(device_guard, "get_adb_info", return_value=adb_info):
            prof, code = device_guard.resolve_profile_and_device(REPO_ROOT / "profiles", "adb", "fastboot")
            self.assertEqual(prof["id"], "HOS4")
            self.assertEqual(code, "onyx")

        with mock.patch.object(device_guard, "fastboot_available", return_value=True), \
             mock.patch.object(device_guard, "get_fastboot_info", return_value={"product": "onyx", "unlocked": "yes", "slot": "a"}):
            prof, code = device_guard.resolve_profile_and_device(REPO_ROOT / "profiles", "adb", "fastboot")
            self.assertEqual(prof["id"], "HOS4")
            self.assertEqual(code, "onyx")

        with mock.patch.object(device_guard, "fastboot_available", return_value=False), \
             mock.patch.object(device_guard, "adb_available", return_value=False):
            with self.assertRaises(RuntimeError):
                device_guard.resolve_profile_and_device(REPO_ROOT / "profiles", "adb", "fastboot")

    def test_detect_kernel_kmi_and_flash_partition(self) -> None:
        self.assertEqual(device_guard.detect_kernel_kmi("6.6.118-android15-8-g0908354dac1b"), "android15-6.6")
        self.assertEqual(device_guard.detect_kernel_kmi("6.1.75-android14-11-g123456"), "android14-6.1")
        self.assertEqual(device_guard.detect_kernel_kmi("5.15.148-android13-5"), "android13-5.15")
        self.assertEqual(device_guard.detect_kernel_kmi("custom-non-gki", fallback="android14-6.1"), "android14-6.1")

        # Fastboot without init_boot falls back to boot
        with mock.patch.object(device_guard, "fastboot_available", return_value=True), \
             mock.patch.object(device_guard, "run_cmd", side_effect=[
                 mock.Mock(stdout="", stderr="getvar:partition-type:init_boot FAILED"),
                 mock.Mock(stdout="", stderr="partition-type:boot: raw\n"),
             ]):
            self.assertEqual(device_guard.detect_flash_partition("adb", "fastboot"), "boot")

        # ADB with first_api_level < 33 falls back to boot
        with mock.patch.object(device_guard, "fastboot_available", return_value=False), \
             mock.patch.object(device_guard, "adb_available", return_value=True), \
             mock.patch.object(device_guard, "adb_shell", side_effect=["", "", "31"]):
            self.assertEqual(device_guard.detect_flash_partition("adb", "fastboot"), "boot")

    def test_hos3_and_hos2_profiles_and_fallback(self) -> None:
        hos3 = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS3")
        hos2 = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS2")
        for android_ver in ("15", "16"):
            info = {"codename": "peridot", "model": "POCO F6", "os_version": "OS3.0.10.0.VNPMIXM", "android": android_ver}
            with mock.patch.object(device_guard, "get_adb_info", return_value=info):
                device_guard.verify_adb("adb", hos3, expected_codename="peridot", strict_os=True)

        info2 = {"codename": "marble", "model": "POCO F5", "os_version": "OS2.0.5.0.VMRMIXM", "android": "14"}
        with mock.patch.object(device_guard, "get_adb_info", return_value=info2):
            device_guard.verify_adb("adb", hos2, expected_codename="marble", strict_os=True)

        # Profile file inheritance falls back to HOS4 defaults
        self.assertTrue(pocoroot._resolve_profile_file(hos3, "pif", "target.txt").is_file())
        self.assertTrue(pocoroot._resolve_profile_file(hos2, "detectors", "kknd-scope.json").is_file())


class TestBootPatcherLayer(unittest.TestCase):
    def test_atomic_download_rejects_truncated_file(self) -> None:
        class FakeStream:
            def __init__(self, data: bytes, total: int) -> None:
                self._buf = io.BytesIO(data)
                self.headers = {"Content-Length": str(total)}

            def read(self, n: int = -1) -> bytes:
                return self._buf.read(n)

            def __enter__(self) -> FakeStream:
                return self

            def __exit__(self, *_args: object) -> None:
                pass

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "ksud"
            with mock.patch("urllib.request.urlopen", return_value=FakeStream(b"short", 1000)):
                with self.assertRaises(RuntimeError):
                    boot_patcher._atomic_download("https://example.com/ksud", dest, expected_size=1000)
            self.assertFalse(dest.exists())
            self.assertFalse((Path(tmp) / "ksud.part").exists())

            with mock.patch("urllib.request.urlopen", return_value=FakeStream(b"A" * 1000, 1000)):
                out = boot_patcher._atomic_download("https://example.com/ksud", dest, expected_size=1000)
                self.assertEqual(out.stat().st_size, 1000)

    def test_resolve_stock_image_from_tgz_and_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tgz_path = tmp_path / "onyx_global_images_OS4.tgz"
            with tarfile.open(tgz_path, "w:gz") as tf:
                payload = b"INIT_BOOT_DATA"
                ti = tarfile.TarInfo("onyx_global_images_OS4/images/init_boot.img")
                ti.size = len(payload)
                tf.addfile(ti, io.BytesIO(payload))

            work = tmp_path / "work"
            work.mkdir()
            extracted = boot_patcher.resolve_stock_image(tgz_path, "init_boot", work)
            self.assertEqual(extracted.read_bytes(), b"INIT_BOOT_DATA")

            rom_dir = tmp_path / "rom_dir" / "images"
            rom_dir.mkdir(parents=True)
            (rom_dir / "init_boot.img").write_bytes(b"DIR_DATA")
            self.assertEqual(boot_patcher.resolve_stock_image(rom_dir.parent, "init_boot", work).read_bytes(), b"DIR_DATA")

    def test_extract_ksud_lkm_blobs_and_corrupt_rejection(self) -> None:
        def raw_deflate(raw: bytes) -> bytes:
            c = zlib.compressobj(level=6, wbits=-15)
            return c.compress(raw) + c.flush()

        fake_ksuinit = b"\x7fELF" + b"\x00" * 64 + b"init.real /kernelsu.ko"
        fake_ko = b"\x7fELF" + b"\x00" * 64 + b"name=kernelsu\x00 vermagic=6.6.118"
        blob = b"\x00" * 0x30010 + raw_deflate(fake_ksuinit) + b"\x00" * 100 + raw_deflate(fake_ko) + b"\x00" * 600

        with tempfile.TemporaryDirectory() as tmp:
            ksud_bin = Path(tmp) / "ksud"
            ksud_bin.write_bytes(blob)
            out_dir = Path(tmp) / "out"
            out_dir.mkdir()
            k_init, k_ko = boot_patcher.extract_ksud_lkm_blobs(ksud_bin, out_dir)
            self.assertEqual(k_init.read_bytes(), fake_ksuinit)
            self.assertEqual(k_ko.read_bytes(), fake_ko)

            bad_ksud = Path(tmp) / "bad_ksud"
            bad_ksud.write_bytes(b"\x00" * 1024)
            with self.assertRaises(RuntimeError):
                boot_patcher.extract_ksud_lkm_blobs(bad_ksud, out_dir)


class TestI18nLayer(unittest.TestCase):
    def test_20_languages_and_en_fallback(self) -> None:
        self.assertEqual(len(i18n.SUPPORTED_LANGS), 20)
        for lang in i18n.SUPPORTED_LANGS:
            self.assertIn(lang, i18n.MESSAGES)
            self.assertIn("using_profile", i18n.MESSAGES[lang])

        self.assertEqual(i18n._normalize_lang("ru_RU.UTF-8"), "ru")
        self.assertEqual(i18n._normalize_lang("zh_CN.UTF-8"), "zh-CN")
        self.assertEqual(i18n._normalize_lang("zh_HK"), "zh-TW")
        self.assertEqual(i18n._normalize_lang("pt_BR"), "pt-BR")
        self.assertEqual(i18n._normalize_lang("in_ID"), "id")
        self.assertEqual(i18n._normalize_lang("xx_XX"), "en")

        tr = i18n.Translator("xx_XX")
        self.assertEqual(tr.lang, "en")
        self.assertIn("OS profile:", tr("using_profile", profile="HOS4", os_name="HyperOS 4", codename="onyx"))


class TestPocorootOrchestratorLayer(unittest.TestCase):
    def test_download_github_asset_prefers_release_and_caches(self) -> None:
        fake_release = {
            "assets": [
                {"name": "Module-debug.zip", "size": 10, "browser_download_url": "https://example.com/debug.zip"},
                {"name": "KernelSU_Next-spoofed.apk", "size": 10, "browser_download_url": "https://example.com/spoof.apk"},
                {"name": "Module-release.zip", "size": 12, "browser_download_url": "https://example.com/release.zip"},
                {"name": "vpnhide-kmod-android15-6.6.zip", "size": 15, "browser_download_url": "https://example.com/kmod.zip"},
            ]
        }

        class FakeResp:
            def __init__(self, data: bytes) -> None:
                self._data = data

            def read(self) -> bytes:
                return self._data

            def __enter__(self) -> FakeResp:
                return self

            def __exit__(self, *_args: object) -> None:
                pass

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            with mock.patch("urllib.request.urlopen", return_value=FakeResp(json.dumps(fake_release).encode())), \
                 mock.patch.object(pocoroot, "download_with_progress", side_effect=lambda _u, p, **_kw: (Path(p).write_bytes(b"X" * 12), Path(p))[1]) as m_dl:
                out = pocoroot._download_github_asset("org/repo", ".zip", dest)
                self.assertEqual(out.name, "Module-release.zip")
                self.assertEqual(m_dl.call_count, 1)

                out2 = pocoroot._download_github_asset("org/repo", ".zip", dest)
                self.assertEqual(out2, out)
                self.assertEqual(m_dl.call_count, 1)

            with mock.patch("urllib.request.urlopen", return_value=FakeResp(json.dumps(fake_release).encode())), \
                 mock.patch.object(pocoroot, "download_with_progress", side_effect=lambda _u, p, **_kw: (Path(p).write_bytes(b"Y" * 15), Path(p))[1]):
                kmod = pocoroot._download_github_asset("okhsunrog/vpnhide", ".zip", dest, hint="kmod-android15-6.6")
                self.assertEqual(kmod.name, "vpnhide-kmod-android15-6.6.zip")

    def test_debloat_never_removes_keep_list(self) -> None:
        keep = set(pocoroot._read_lines(REPO_ROOT / "config" / "debloat.keep"))
        sys_pkgs = set(pocoroot._read_lines(REPO_ROOT / "config" / "debloat-system.txt"))
        usr_pkgs = set(pocoroot._read_lines(REPO_ROOT / "config" / "debloat-user.txt"))
        targets = (sys_pkgs | usr_pkgs) - keep
        for essential in (
            "com.xiaomi.discover",
            "com.miui.cleaner",
            "com.android.contacts",
            "com.android.incallui",
            "com.xiaomi.incallui",
            "com.android.mms",
            "com.android.vending",
            "com.google.android.gms",
        ):
            self.assertIn(essential, keep)
            self.assertNotIn(essential, targets)
        for bloat in (
            "com.google.android.dialer",
            "com.google.android.contacts",
            "com.google.android.apps.messaging",
            "com.google.android.apps.chromecast.app",
        ):
            self.assertIn(bloat, targets)

    def test_cmd_debloat_uses_root_for_system_apps(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        installed = "package:com.google.android.dialer\npackage:com.android.contacts\npackage:com.android.mms\n"
        with mock.patch.object(pocoroot, "verify_adb"), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "adb_shell", side_effect=lambda _b, cmd, **_kw: installed if "pm list packages" in cmd else "Success") as m_sh:
            pocoroot.cmd_debloat(profile, "onyx", "adb")
            su_calls = [c for c in m_sh.call_args_list if c.kwargs.get("su") is True]
            self.assertTrue(any("pm uninstall -k --user 0 com.google.android.dialer" in c[0][1] for c in su_calls))
            self.assertTrue(any("android.app.role.DIALER com.android.contacts" in c[0][1] for c in su_calls))

    def test_cmd_debloat_removes_unknown_preload_but_keeps_play_store_apps(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        all_pkgs = (
            "package:com.unknown.casino.game\n"
            "package:com.user.telegram\n"
            "package:com.miui.notes\n"
            "package:com.rifsxd.ksunext\n"
        )
        third_party = (
            "package:com.unknown.casino.game  installer=null\n"
            "package:com.user.telegram  installer=com.android.vending\n"
            "package:com.miui.notes  installer=null\n"
            "package:com.rifsxd.ksunext  installer=null\n"
        )

        def fake_shell(_b: str, cmd: str, **_kw: object) -> str:
            if "pm list packages -i -3" in cmd:
                return third_party
            if "pm list packages --user 0" in cmd:
                return all_pkgs
            return "Success"

        with mock.patch.object(pocoroot, "verify_adb"), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "adb_shell", side_effect=fake_shell) as m_sh:
            pocoroot.cmd_debloat(profile, "onyx", "adb")
            uninstalled = [c[0][1] for c in m_sh.call_args_list if "pm uninstall" in c[0][1]]
            self.assertTrue(any("com.unknown.casino.game" in u for u in uninstalled))
            self.assertFalse(any("com.user.telegram" in u for u in uninstalled))
            self.assertFalse(any("com.miui.notes" in u for u in uninstalled))
            self.assertFalse(any("com.rifsxd.ksunext" in u for u in uninstalled))

    def test_is_stack_installed_checks_all_layers(self) -> None:
        mods = '[{"id":"hybrid_mount"},{"id":"zygisksu"},{"id":"zygisk_vector"},{"id":"hma_oss_zygisk"},{"id":"integrity-box"},{"id":"susfs4ksu"}]'
        pkgs = "\n".join(
            f"package:{line.split('|')[0]}"
            for line in pocoroot._read_lines(REPO_ROOT / "config" / "apps.manifest")
        )
        with mock.patch.object(pocoroot, "adb_available", return_value=True), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "adb_shell", side_effect=[mods, pkgs, "OK"]):
            self.assertTrue(pocoroot.is_stack_installed("adb"))

        with mock.patch.object(pocoroot, "adb_available", return_value=True), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "adb_shell", side_effect=[mods, pkgs, ""]):
            self.assertFalse(pocoroot.is_stack_installed("adb"))

    def test_cmd_modules_reboots_after_hybrid_mount_and_uses_explicit_ksud(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        with tempfile.TemporaryDirectory() as tmp:
            fake_zip = Path(tmp) / "Hybrid-Mount.zip"
            with zipfile.ZipFile(fake_zip, "w") as zf:
                zf.writestr("module.prop", "id=hybrid_mount\n")
                zf.writestr("sepolicy.rule", "allow init * * *\n")

            with mock.patch.object(pocoroot, "verify_adb"), \
                 mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
                 mock.patch.object(pocoroot, "adb_shell", return_value="[]") as m_sh, \
                 mock.patch.object(pocoroot, "_download_github_asset", return_value=fake_zip), \
                 mock.patch.object(pocoroot, "run_cmd", return_value=subprocess.CompletedProcess(["adb"], 0)) as m_run, \
                 mock.patch.object(pocoroot, "wait_for_adb") as m_wait:
                pocoroot.cmd_modules(profile, "onyx", "adb")
                self.assertEqual(m_wait.call_count, 2)
                cmds = [" ".join(c[0][0]) for c in m_run.call_args_list]
                self.assertTrue(any("/data/adb/ksud module install" in c for c in cmds))
                self.assertTrue(any("zn_sepolicy.rule" in c for c in cmds))
                self.assertTrue(any("adb reboot" in c for c in cmds))
                self.assertTrue(any("/data/adb/ksud module list" in str(c) for c in m_sh.call_args_list))
                self.assertTrue(any("/data/adb/ksud module risk disable" in str(c) for c in m_sh.call_args_list))

            with mock.patch.object(pocoroot, "verify_adb"), \
                 mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
                 mock.patch.object(pocoroot, "adb_shell", return_value="[]"), \
                 mock.patch.object(pocoroot, "run_cmd", return_value=subprocess.CompletedProcess(["adb"], 1, stdout="", stderr="err")), \
                 mock.patch.object(pocoroot, "_download_github_asset", return_value=None):
                with self.assertRaises(SystemExit):
                    pocoroot.cmd_modules(profile, "onyx", "adb")

    def test_prepare_unattended_ib_zip_removes_getevent_and_caps_key_sh(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "ib.zip"
            out = Path(tmp) / "ib-out.zip"
            with zipfile.ZipFile(src, "w") as zf:
                zf.writestr(
                    "customize.sh",
                    'sh "$SCRIPT/key.sh"\nread -r -t "$timeout_seconds" line < <(getevent -ql | awk \'/KEY_VOLUME/ {print; exit}\')\n',
                )
                zf.writestr("hash", "customize.sh|deadbeef\n")
            res = pocoroot._prepare_unattended_ib_zip(src, out)
            self.assertEqual(res, out)
            with zipfile.ZipFile(out, "r") as zf:
                cust = zf.read("customize.sh").decode("utf-8")
                self.assertNotIn("getevent -ql", cust)
                self.assertIn('timeout 20 sh "$SCRIPT/key.sh" || true', cust)
                self.assertNotIn("deadbeef", zf.read("hash").decode("utf-8"))

    def test_cmd_settings_pushes_wallpaper_and_ota_scripts(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        with mock.patch.object(pocoroot, "verify_adb"), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "_download_github_asset", return_value=None), \
             mock.patch.object(pocoroot, "run_cmd") as m_run, \
             mock.patch.object(pocoroot, "adb_shell") as m_sh:
            pocoroot.cmd_settings(profile, "onyx", "adb")
            pushed = [c[0][0][2] for c in m_run.call_args_list if len(c[0][0]) >= 3 and c[0][0][1] == "push"]
            self.assertTrue(any("ota-autopatch.sh" in p for p in pushed))
            self.assertTrue(any("ota-heal.sh" in p for p in pushed))
            self.assertTrue(any("zz-blur.sh" in p for p in pushed))
            self.assertTrue(any("zz-ime-nav-bar.sh" in p for p in pushed))
            self.assertTrue(any("zz-usb-stay-awake.sh" in p for p in pushed))
            self.assertTrue(any("launcher4x6.db" in p for p in pushed))
            self.assertTrue(any("home.webp" in p for p in pushed))
            self.assertTrue(any("wallpaper_info.xml" in p for p in pushed))
            sh_cmds = [c[0][1] for c in m_sh.call_args_list]
            self.assertTrue(any("/data/system/users/0/wallpaper" in s for s in sh_cmds))
            self.assertTrue(any("com.miui.miwallpaper" in s for s in sh_cmds))
            self.assertTrue(any("double_click_power_key turn_on_torch" in s for s in sh_cmds))
            self.assertTrue(any("power_button_long_press 1" in s for s in sh_cmds))
            self.assertFalse(any("power_button_long_press 0" in s for s in sh_cmds))
            self.assertTrue(any("double_tap_to_wake 1" in s for s in sh_cmds))
            self.assertTrue(any("open_personal_assistant 0" in s for s in sh_cmds))
            self.assertTrue(any("notification_bar" in s for s in sh_cmds))
            self.assertTrue(any("auto_add_app_shortcut 0" in s for s in sh_cmds))
            self.assertTrue(any("app_category_enable 0" in s for s in sh_cmds))
            self.assertTrue(any("sysui_qs_tiles" in s for s in sh_cmds))
            self.assertTrue(any("battery_tip_constants app_restriction_enabled=false" in s for s in sh_cmds))
            self.assertTrue(any("keyguard_shortcut_right" in s for s in sh_cmds))
            self.assertTrue(any("key_home_screen_search_bar 2" in s for s in sh_cmds))
            self.assertTrue(any("stay_on_while_plugged_in 2" in s for s in sh_cmds))
            self.assertTrue(any("use_control_panel 1" in s for s in sh_cmds))

    def test_verify_and_heal_settings_fixes_power_button_drift(self) -> None:
        responses = [
            "0",  # power_button_long_press
            "",   # heal power_button_long_press
            "none",  # long_press_power_key
            "turn_on_torch",  # double_click_power_key
            "1",  # support_double_press_mode
            "2",  # stay_on_while_plugged_in
            "2",  # key_home_screen_search_bar
            "2",  # audio_safe_volume_state
            "0",  # bt_on_boot_safety_volume
            "mLongPressOnPowerBehavior=LONG_PRESS_POWER_NOTHING",  # dumpsys window policy
            "",   # re-apply power_button_long_press=1
            '{"isOverlay":false,"isSystemDefault":false}',  # keyguard_shortcut_right
            "",   # chmod boot scripts
            "[]", # ksud module list
        ]
        with mock.patch.object(pocoroot, "adb_shell", side_effect=responses) as m_sh:
            needs_reboot = pocoroot.verify_and_heal_settings("adb")
            self.assertFalse(needs_reboot)
            sh_cmds = [c[0][1] for c in m_sh.call_args_list]
            self.assertTrue(any("settings put global power_button_long_press 1" in s for s in sh_cmds))

        # Verify zygisksu disabled triggers heal + needs_reboot=True
        heal_responses = [
            "1", "none", "turn_on_torch", "1", "2", "2", "2", "0",
            "mLongPressOnPowerBehavior=LONG_PRESS_POWER_GLOBAL_ACTIONS",
            '{"isOverlay":false,"isSystemDefault":false}',
            "",
            '[{"id": "zygisksu", "enabled": "false"}]',
            "",
        ]
        with mock.patch.object(pocoroot, "adb_shell", side_effect=heal_responses) as m_sh2:
            self.assertTrue(pocoroot.verify_and_heal_settings("adb"))
            self.assertTrue(any("ksud module enable zygisksu" in c[0][1] for c in m_sh2.call_args_list))

    def test_cmd_detectors_pushes_pif_ksu_and_susfs(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        with mock.patch.object(pocoroot, "verify_adb"), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "run_cmd") as m_run, \
             mock.patch.object(pocoroot, "adb_shell") as m_sh:
            pocoroot.cmd_detectors(profile, "onyx", "adb")
            sh_cmds = [c[0][1] for c in m_sh.call_args_list]
            pushed = [" ".join(c[0][0]) for c in m_run.call_args_list]
            self.assertTrue(any("/data/adb/ksud feature set kernel_umount 1" in s for s in sh_cmds))
            self.assertTrue(any("kknd-sus_path.txt" in p for p in pushed))
            self.assertTrue(any("target.txt" in p for p in pushed))
            self.assertTrue(any("zz-ib-adapt.sh" in p for p in pushed))
            self.assertTrue(any("zz-tsoss.sh" in p for p in pushed))
            self.assertTrue(any("zz-kknd-clean.sh" in p for p in pushed))
            self.assertTrue(any("/data/adb/susfs4ksu/sus_path.txt" in s for s in sh_cmds))
            self.assertTrue(any("com.google.android.gms.unstable" in s for s in sh_cmds))

    def test_auto_requires_adb_and_rejects_fastboot_start(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        with mock.patch.object(sys, "argv", ["pocoroot.py", "--auto"]), \
             mock.patch.object(pocoroot, "find_tool", side_effect=lambda name, _root: name), \
             mock.patch.object(pocoroot, "resolve_profile_and_device", return_value=(profile, "onyx")), \
             mock.patch.object(pocoroot, "is_stack_installed", return_value=False), \
             mock.patch.object(pocoroot, "adb_available", return_value=False), \
             mock.patch.object(pocoroot, "fastboot_available", return_value=True):
            with self.assertRaises(SystemExit) as ctx:
                pocoroot.main()
            self.assertEqual(ctx.exception.code, 1)

    def test_auto_runs_final_debloat_before_reboot(self) -> None:
        profile = device_guard.load_profile(REPO_ROOT / "profiles" / "HOS4")
        events: list[str] = []
        with mock.patch.object(sys, "argv", ["pocoroot.py", "--auto"]), \
             mock.patch.object(pocoroot, "find_tool", side_effect=lambda name, _root: name), \
             mock.patch.object(pocoroot, "resolve_profile_and_device", return_value=(profile, "onyx")), \
             mock.patch.object(pocoroot, "is_stack_installed", return_value=False), \
             mock.patch.object(pocoroot, "adb_available", return_value=True), \
             mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
             mock.patch.object(pocoroot, "ensure_ksu_manager_and_shell_su"), \
             mock.patch.object(pocoroot, "cmd_install_userspace"), \
             mock.patch.object(pocoroot, "cmd_debloat", side_effect=lambda *a, **kw: events.append("debloat")), \
             mock.patch.object(pocoroot, "cmd_modules"), \
             mock.patch.object(pocoroot, "cmd_xposed_and_apps"), \
             mock.patch.object(pocoroot, "cmd_settings"), \
             mock.patch.object(pocoroot, "cmd_detectors", side_effect=lambda *a, **kw: events.append("detectors")), \
             mock.patch.object(pocoroot, "run_cmd", side_effect=lambda cmd, **kw: events.append(" ".join(cmd))), \
             mock.patch.object(pocoroot, "wait_for_adb"), \
             mock.patch.object(pocoroot, "verify_and_heal_settings", return_value=False), \
             mock.patch.object(pocoroot, "cmd_check"):
            rc = pocoroot.main()
        self.assertEqual(rc, 0)
        self.assertEqual(events, ["debloat", "detectors", "debloat", "adb reboot"])


class TestToolsLayer(unittest.TestCase):
    def test_update_stack_never_downgrades(self) -> None:
        self.assertGreater(update_stack_versions._ver_tuple("2.3.0"), update_stack_versions._ver_tuple("1.5.2"))
        self.assertGreater(update_stack_versions._ver_tuple("v54"), update_stack_versions._ver_tuple("v53"))

    def test_sync_boots_loads_registered_devices(self) -> None:
        devs = sync_boots.load_registered_devices()
        self.assertTrue(any(d["codename"] == "onyx" for d in devs))

    def test_build_release_zip_creates_clean_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_zip = build_release.build_profile_zip("HOS4", Path(tmp), device_codename="onyx")
            self.assertTrue(out_zip.is_file())
            with zipfile.ZipFile(out_zip) as zf:
                names = zf.namelist()
                self.assertIn("core/pocoroot.py", names)
                self.assertIn("config/wallpaper/home.webp", names)
                self.assertIn("profiles/HOS4/profile.json", names)


class TestUiLayer(unittest.TestCase):
    def test_ui_renders_clean_cards_and_respects_no_color(self) -> None:
        import contextlib
        import io
        import os
        import ui

        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}, clear=False), \
             contextlib.redirect_stdout(buf):
            ui.banner("POCOROOTNext", "OS: HOS4 | Device: onyx")
            ui.step_header(1, 7, "Root")
            ui.kv_card("Status", [("Device", "onyx"), ("Root", "ACTIVE")])
            ui.ok("Done")
            bar = ui.render_progress("Integrity-Box.zip", 500, 1000, 250.0, "2s", adb_fastboot._fmt_size)

        out = buf.getvalue()
        self.assertNotIn("\x1b[", out)
        self.assertIn("POCOROOTNext", out)
        self.assertIn("[1/7]", out)
        self.assertIn("onyx", out)
        self.assertIn("✔", out)
        self.assertIn("50.0%", bar)
        self.assertIn("ETA 2s", bar)

        with mock.patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=False):
            os.environ.pop("NO_COLOR", None)
            colored_bar = ui.render_progress("Integrity-Box.zip", 500, 1000, 250.0, "2s", adb_fastboot._fmt_size)
        self.assertIn("50.0%", colored_bar)
        self.assertNotIn("\x1b[1;97m", colored_bar)

    def test_sync_ksu_tools_release_never_downgrades_and_syncs_pair(self) -> None:
        old_upstream = {
            "tag_name": "v3.4.2",
            "assets": [
                {"name": "ksud-aarch64-linux-android", "browser_download_url": "https://example.com/ksud"},
                {"name": "KernelSU_Next_v3.4.2_33355-release.apk", "browser_download_url": "https://example.com/old.apk"},
            ],
        }
        with mock.patch.object(update_stack_versions, "fetch_latest_release", return_value=old_upstream):
            self.assertIsNone(update_stack_versions.sync_ksu_tools_release("tok", 33455, dry_run=True))

        new_upstream = {
            "tag_name": "v3.5.0",
            "assets": [
                {"name": "ksud-aarch64-linux-android", "browser_download_url": "https://example.com/ksud350"},
                {"name": "KernelSU_Next_v3.5.0_33500-release.apk", "browser_download_url": "https://example.com/new.apk"},
            ],
        }
        with mock.patch.object(update_stack_versions, "fetch_latest_release", return_value=new_upstream):
            res = update_stack_versions.sync_ksu_tools_release("tok", 33455, dry_run=True)
            self.assertEqual(res, ("v3.5.0", 33500))

    def test_ensure_ksu_manager_upgrades_outdated_version_even_with_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_apk = Path(tmp) / "KernelSU_Next_v3.4.2-100-ga6c81fa4_33455-release.apk"
            fake_apk.write_bytes(b"APK")
            with mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
                 mock.patch.object(pocoroot, "adb_shell", side_effect=[
                     "package:com.rifsxd.ksunext",
                     "versionCode=33355 minSdk=26 targetSdk=36",
                 ]), \
                 mock.patch.object(pocoroot, "_download_github_asset", return_value=fake_apk) as m_dl, \
                 mock.patch.object(pocoroot, "run_cmd") as m_run:
                pocoroot.ensure_ksu_manager_and_shell_su("adb", min_version_code=33455)
                m_dl.assert_called_once()
                m_run.assert_called_once()
                self.assertIn("install", m_run.call_args[0][0])


class TestUniversalPocoStateLayer(unittest.TestCase):
    def test_is_gki_kernel_and_kmi_to_hint(self) -> None:
        self.assertTrue(device_guard.is_gki_kernel("6.6.118-android15-8-g0908354dac1b"))
        self.assertTrue(device_guard.is_gki_kernel("6.1.75-android14-11-g1234"))
        self.assertTrue(device_guard.is_gki_kernel("5.15.148-android13-8-g5678"))
        self.assertTrue(device_guard.is_gki_kernel("5.10.198-android12-9-g9abc"))
        self.assertTrue(device_guard.is_gki_kernel(""))  # Fastboot unknown fallback
        self.assertFalse(device_guard.is_gki_kernel("4.19.157-perf-g1234567"))
        self.assertFalse(device_guard.is_gki_kernel("5.4.210-qgki-g1234567"))

        self.assertEqual(device_guard.kmi_to_hint("android15-6.6"), "6.6.")
        self.assertEqual(device_guard.kmi_to_hint("android14-6.1"), "6.1.")
        self.assertEqual(device_guard.kmi_to_hint("android13-5.15"), "5.15.")
        self.assertEqual(device_guard.kmi_to_hint("android12-5.10"), "5.10.")
        self.assertEqual(device_guard.kmi_to_hint("android16-6.12"), "6.12.")

    def test_ksud_extracts_all_gki_kmi_blobs(self) -> None:
        ksud_bin = REPO_ROOT / "userspace" / "ksud-uapi6-arm64"
        if not ksud_bin.is_file():
            self.skipTest("userspace/ksud-uapi6-arm64 not present")
        for kmi in ("android12-5.10", "android13-5.15", "android14-6.1", "android15-6.6", "android16-6.12"):
            hint = boot_patcher._kmi_to_hint(kmi)
            with tempfile.TemporaryDirectory() as tmp:
                ksuinit_p, ko_p = boot_patcher.extract_ksud_lkm_blobs(ksud_bin, Path(tmp), kmi_hint=hint, kmi=kmi)
                self.assertTrue(ksuinit_p.is_file())
                self.assertTrue(ko_p.is_file())
                self.assertIn(f"vermagic={hint}".encode(), ko_p.read_bytes())

    def test_non_gki_kernel_rejected_by_resolve_device_kmi(self) -> None:
        profile = {"id": "HOS2", "os": {"kernel_kmi": "android14-6.1"}}
        with mock.patch.object(pocoroot, "adb_available", return_value=True), \
             mock.patch.object(pocoroot, "adb_shell", return_value="4.19.157-perf-g1234"):
            with self.assertRaises(SystemExit) as ctx:
                pocoroot._resolve_device_kmi(profile, "adb")
            self.assertNotEqual(ctx.exception.code, 0)

    def test_ensure_patched_boot_passes_dynamic_kmi_and_repatches_on_kmi_change(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            prof_dir = Path(tmp) / "HOS2"
            prof_dir.mkdir(parents=True)
            profile = {
                "id": "HOS2",
                "_dir": str(prof_dir),
                "_boots": {},
                "os": {"hos_tag": "HOS2", "kernel_kmi": "android14-6.1"},
            }
            calls: list[dict[str, object]] = []

            def fake_patch(src: Path, out: Path, repo_root: Path, **kwargs: object) -> Path:
                calls.append({"partition": kwargs.get("partition"), "kmi": kwargs.get("kmi")})
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(b"PATCHED")
                return out

            def fake_dl(codename: str, rom_ver: str, hos_tag: str, out_img: Path, partition: str = "init_boot", **_kw: object) -> Path:
                out_img.parent.mkdir(parents=True, exist_ok=True)
                out_img.write_bytes(b"STOCK")
                return out_img

            with mock.patch.object(pocoroot, "adb_available", return_value=True), \
                 mock.patch.object(pocoroot, "detect_flash_partition", return_value="boot"), \
                 mock.patch.object(pocoroot, "adb_shell", side_effect=[
                     "OS2.0.5.0.UNLMIXM", "6.1.75-android14-11-g123",
                     "OS2.0.5.0.UNLMIXM", "6.1.75-android14-11-g123",
                     "OS2.0.5.0.UNLMIXM", "6.6.118-android15-8-g456",
                 ]), \
                 mock.patch.object(pocoroot, "pull_boot_from_device", side_effect=RuntimeError("no root")), \
                 mock.patch.object(pocoroot, "download_stock_boot_from_release", side_effect=fake_dl), \
                 mock.patch.object(pocoroot, "patch_init_boot", side_effect=fake_patch):
                # 1. Initial patch for duchamp (6.1 + boot)
                out1 = pocoroot.ensure_patched_boot(profile, "duchamp", "adb")
                self.assertEqual(out1.name, "boot.img")
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0], {"partition": "boot", "kmi": "android14-6.1"})

                # 2. Cached hit (same ROM + same KMI) -> no repatch
                out2 = pocoroot.ensure_patched_boot(profile, "duchamp", "adb")
                self.assertEqual(out2, out1)
                self.assertEqual(len(calls), 1)

                # 3. KMI changed -> must repatch with new KMI
                pocoroot.ensure_patched_boot(profile, "duchamp", "adb")
                self.assertEqual(len(calls), 2)
                self.assertEqual(calls[1], {"partition": "boot", "kmi": "android15-6.6"})

    def test_cmd_settings_stock_marker_only_written_when_downloaded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            prof_dir = Path(tmp) / "HOS3"
            prof_dir.mkdir(parents=True)
            profile = {
                "id": "HOS3",
                "_dir": str(prof_dir),
                "_boots": {},
                "os": {"hos_tag": "HOS3", "kernel_kmi": "android15-6.6"},
            }
            with mock.patch.object(pocoroot, "verify_adb"), \
                 mock.patch.object(pocoroot, "adb_has_root", return_value=True), \
                 mock.patch.object(pocoroot, "detect_flash_partition", return_value="boot"), \
                 mock.patch.object(pocoroot, "adb_shell", return_value="OS3.0.10.0.WNLMIXM"), \
                 mock.patch.object(pocoroot, "run_cmd"), \
                 mock.patch.object(pocoroot, "download_stock_boot_from_release", return_value=None), \
                 mock.patch.object(pocoroot, "verify_and_heal_settings", return_value=False):
                pocoroot.cmd_settings(profile, "duchamp", "adb")
                marker = prof_dir / "boots" / "duchamp" / ".stock_rom_version"
                self.assertFalse(marker.exists())

    def test_auto_already_installed_state_skips_flashing_and_runs_check(self) -> None:
        profile = {
            "id": "HOS4",
            "_dir": str(REPO_ROOT / "profiles" / "HOS4"),
            "_boots": {},
            "os": {"name": "HyperOS 4", "hos_tag": "HOS4", "kernel_kmi": "android15-6.6"},
            "root": {"version_code": 33455},
        }
        with mock.patch.object(pocoroot, "find_tool", side_effect=["adb", "fastboot"]), \
             mock.patch.object(pocoroot, "resolve_profile_and_device", return_value=(profile, "rodin")), \
             mock.patch.object(pocoroot, "is_stack_installed", return_value=True), \
             mock.patch.object(pocoroot, "cmd_check") as m_check, \
             mock.patch.object(pocoroot, "cmd_flash") as m_flash, \
             mock.patch.object(sys, "argv", ["pocoroot.py", "--auto"]):
            rc = pocoroot.main()
            self.assertEqual(rc, 0)
            m_check.assert_called_once()
            m_flash.assert_not_called()


class TestBootPatcherOtaHardening(unittest.TestCase):
    @staticmethod
    def _enc_varint(val: int) -> bytes:
        out = bytearray()
        while True:
            b = val & 0x7F
            val >>= 7
            if val:
                out.append(b | 0x80)
            else:
                out.append(b)
                return bytes(out)

    @classmethod
    def _pb_varint(cls, field: int, val: int) -> bytes:
        return cls._enc_varint((field << 3) | 0) + cls._enc_varint(val)

    @classmethod
    def _pb_bytes(cls, field: int, data: bytes) -> bytes:
        return cls._enc_varint((field << 3) | 2) + cls._enc_varint(len(data)) + data

    @classmethod
    def _build_payload_zip(
        cls,
        zip_path: Path,
        partitions: list[tuple[str, int, bytes, bytes, list[bytes]]],
        blobs: bytes,
        block_size: int = 4096,
    ) -> None:
        import struct

        manifest = cls._pb_varint(3, block_size)
        for name, new_size, new_hash, old_hash, ops in partitions:
            pmsg = cls._pb_bytes(1, name.encode("utf-8"))
            if old_hash:
                pmsg += cls._pb_bytes(6, cls._pb_varint(1, new_size) + cls._pb_bytes(2, old_hash))
            pmsg += cls._pb_bytes(7, cls._pb_varint(1, new_size) + cls._pb_bytes(2, new_hash))
            for op in ops:
                pmsg += cls._pb_bytes(8, op)
            manifest += cls._pb_bytes(13, pmsg)
        header = b"CrAU" + struct.pack(">QQI", 2, len(manifest), 0)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
            zf.writestr("payload.bin", header + manifest + blobs)

    @classmethod
    def _build_op(
        cls,
        op_type: int,
        dst_extents: list[tuple[int, int]],
        data_offset: int = 0,
        data_length: int = 0,
        src_extents: list[tuple[int, int]] | None = None,
    ) -> bytes:
        msg = cls._pb_varint(1, op_type)
        if data_length:
            msg += cls._pb_varint(2, data_offset) + cls._pb_varint(3, data_length)
        for sb, nb in src_extents or []:
            msg += cls._pb_bytes(4, cls._pb_varint(1, sb) + cls._pb_varint(2, nb))
        for sb, nb in dst_extents:
            msg += cls._pb_bytes(6, cls._pb_varint(1, sb) + cls._pb_varint(2, nb))
        return msg

    def test_extract_ksud_disambiguates_android13_vs_android14_5_15(self) -> None:
        def raw_deflate(raw: bytes) -> bytes:
            c = zlib.compressobj(level=6, wbits=-15)
            return c.compress(raw) + c.flush()

        fake_ksuinit = b"\x7fELF" + b"\x00" * 64 + b"init.real /kernelsu.ko"
        ko_a13 = b"\x7fELF" + b"\x00" * 64 + b"name=kernelsu\x00 vermagic=5.15.202-android13-5.15.202_r00-dirty SMP\x00"
        ko_a14 = b"\x7fELF" + b"\x00" * 64 + b"name=kernelsu\x00 vermagic=5.15.202-dirty SMP\x00"
        blob = b"\x00" * 0x30010 + raw_deflate(fake_ksuinit) + b"\x00" * 80 + raw_deflate(ko_a13) + b"\x00" * 80 + raw_deflate(ko_a14) + b"\x00" * 600

        with tempfile.TemporaryDirectory() as tmp:
            ksud_bin = Path(tmp) / "ksud"
            ksud_bin.write_bytes(blob)
            _, ko13 = boot_patcher.extract_ksud_lkm_blobs(ksud_bin, Path(tmp), kmi_hint="5.15.", kmi="android13-5.15")
            ko13_bytes = ko13.read_bytes()
            _, ko14 = boot_patcher.extract_ksud_lkm_blobs(ksud_bin, Path(tmp), kmi_hint="5.15.", kmi="android14-5.15")
            ko14_bytes = ko14.read_bytes()
            self.assertIn(b"android13", ko13_bytes)
            self.assertNotIn(b"android13", ko14_bytes)

        real_ksud = REPO_ROOT / "userspace" / "ksud-uapi6-arm64"
        if real_ksud.is_file():
            with tempfile.TemporaryDirectory() as tmp:
                _, r13 = boot_patcher.extract_ksud_lkm_blobs(real_ksud, Path(tmp), kmi_hint="5.15.", kmi="android13-5.15")
                r13_bytes = r13.read_bytes()
                _, r14 = boot_patcher.extract_ksud_lkm_blobs(real_ksud, Path(tmp), kmi_hint="5.15.", kmi="android14-5.15")
                r14_bytes = r14.read_bytes()
                self.assertIn(b"android13", r13_bytes)
                self.assertNotIn(b"android13", r14_bytes)
                self.assertNotEqual(r13_bytes, r14_bytes)

    def test_download_stock_boot_rejects_wrong_rom_version(self) -> None:
        release = {
            "assets": [
                {"name": "onyx-OS4.0.2.0.XOLMIXM-init_boot.img", "size": 8388608, "browser_download_url": "https://example.com/old.img"},
            ]
        }

        class FakeResp:
            def read(self) -> bytes:
                return json.dumps(release).encode("utf-8")

            def __enter__(self) -> FakeResp:
                return self

            def __exit__(self, *_args: object) -> None:
                pass

        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch("urllib.request.urlopen", return_value=FakeResp()), \
             mock.patch.object(boot_patcher, "download_with_progress") as m_dl:
            out = Path(tmp) / "stock_init_boot.img"
            res = boot_patcher.download_stock_boot_from_release(
                "onyx", "OS4.0.5.0.XOLMIXM", "HOS4", out, partition="init_boot", allow_major_fallback=False,
            )
            self.assertIsNone(res)
            m_dl.assert_not_called()

    def test_pull_boot_prefers_staged_stock_and_rejects_patched_partition(self) -> None:
        clean_stock = b"ANDROID!CLEAN_STOCK" + b"\x00" * 4077
        patched_img = b"ANDROID!PATCHED_kernelsu.ko" + b"\x00" * 4069

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "stock.img"

            def fake_pull_clean(cmd: list[str], **_kw: object) -> subprocess.CompletedProcess[str]:
                if len(cmd) >= 4 and cmd[1] == "pull":
                    Path(cmd[3]).write_bytes(clean_stock)
                return subprocess.CompletedProcess(cmd, 0)

            with mock.patch.object(boot_patcher, "adb_shell", side_effect=[
                "uid=2000(shell)",
                "uid=0(root)",
                "fp1",
                "fp1",
                "OK",
                "",
            ]), mock.patch.object(boot_patcher, "run_cmd", side_effect=fake_pull_clean):
                got = boot_patcher.pull_boot_from_device("adb", out, partition="init_boot")
                self.assertEqual(got.read_bytes(), clean_stock)

            def fake_pull_patched(cmd: list[str], **_kw: object) -> subprocess.CompletedProcess[str]:
                if len(cmd) >= 4 and cmd[1] == "pull":
                    Path(cmd[3]).write_bytes(patched_img)
                return subprocess.CompletedProcess(cmd, 0)

            with mock.patch.object(boot_patcher, "adb_shell", side_effect=[
                "uid=2000(shell)",
                "uid=0(root)",
                "fp1",
                "",
                "_b",
                "/dev/block/by-name/init_boot_b",
                "",
                "",
            ]), mock.patch.object(boot_patcher, "run_cmd", side_effect=fake_pull_patched):
                with self.assertRaises(RuntimeError) as ctx:
                    boot_patcher.pull_boot_from_device("adb", out, partition="init_boot")
                self.assertIn("already patched", str(ctx.exception))

    def test_extract_boot_from_full_and_delta_ota_payload_zip(self) -> None:
        import bz2
        import hashlib
        import lzma

        bs = 4096
        img = b"ANDROID!INIT" + b"A" * (bs - 12) + b"B" * bs + b"C" * bs + b"\x00" * bs
        img_hash = hashlib.sha256(img).digest()
        b0 = img[0:bs]
        b1 = bz2.compress(img[bs : 2 * bs])
        b2 = lzma.compress(img[2 * bs : 3 * bs])
        boot_chunk = b"ANDROID!BOOT\0Linux version 6.12.76-android16-2-gabc #1 SMP\0"
        boot_chunk += b"\x00" * (bs - len(boot_chunk))
        blobs = b0 + b1 + b2 + boot_chunk
        ops = [
            self._build_op(0, [(0, 1)], 0, len(b0)),
            self._build_op(1, [(1, 1)], len(b0), len(b1)),
            self._build_op(8, [(2, 1)], len(b0) + len(b1), len(b2)),
            self._build_op(6, [(3, 1)]),
        ]
        boot_ops = [self._build_op(0, [(0, 1)], len(b0) + len(b1) + len(b2), len(boot_chunk))]

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            full_zip = td / "full.zip"
            self._build_payload_zip(
                full_zip,
                [
                    ("init_boot", len(img), img_hash, b"", ops),
                    ("boot", len(boot_chunk), hashlib.sha256(boot_chunk).digest(), b"", boot_ops),
                ],
                blobs,
            )
            out_full, kmi = boot_patcher.extract_boot_from_ota_payload(full_zip, "init_boot", td / "out_full.img")
            self.assertEqual(out_full.read_bytes(), img)
            self.assertEqual(kmi, "android16-6.12")

            # Delta SOURCE_COPY + REPLACE
            base_path = td / "base.img"
            base_path.write_bytes(img)
            delta_blob = img[bs : 2 * bs]
            delta_ops = [
                self._build_op(4, [(0, 1)], src_extents=[(0, 1)]),
                self._build_op(0, [(1, 1)], 0, len(delta_blob)),
                self._build_op(4, [(2, 2)], src_extents=[(2, 2)]),
            ]
            delta_zip = td / "delta.zip"
            self._build_payload_zip(
                delta_zip,
                [("init_boot", len(img), img_hash, img_hash, delta_ops)],
                delta_blob,
            )
            out_delta, _ = boot_patcher.extract_boot_from_ota_payload(
                delta_zip, "init_boot", td / "out_delta.img", base_stock=base_path,
            )
            self.assertEqual(out_delta.read_bytes(), img)

            # Tampered hash must raise RuntimeError
            bad_zip = td / "bad.zip"
            self._build_payload_zip(bad_zip, [("init_boot", len(img), b"\xaa" * 32, b"", ops)], blobs)
            with self.assertRaises(RuntimeError) as ctx:
                boot_patcher.extract_boot_from_ota_payload(bad_zip, "init_boot", td / "bad.img")
            self.assertIn("SHA-256", str(ctx.exception))

    def test_fastboot_underscore_slot_normalization(self) -> None:
        with mock.patch.object(device_guard, "run_cmd", side_effect=[
            subprocess.CompletedProcess(["fastboot"], 0, stdout="", stderr="product: onyx\n"),
            subprocess.CompletedProcess(["fastboot"], 0, stdout="", stderr="unlocked: yes\n"),
            subprocess.CompletedProcess(["fastboot"], 0, stdout="", stderr="current-slot: _b\n"),
        ]):
            info = device_guard.get_fastboot_info("fastboot")
            self.assertEqual(info["slot"], "b")

    def test_real_magiskboot_and_ksud_idempotent_patch_and_kmi(self) -> None:
        import struct

        mb = REPO_ROOT / "tools" / "magiskboot"
        ksud = REPO_ROOT / "userspace" / "ksud-uapi6-arm64"
        if not (mb.is_file() and ksud.is_file()):
            self.skipTest("requires local tools/magiskboot and userspace/ksud-uapi6-arm64")

        def _cpio_entry(name: str, data: bytes, mode: int) -> bytes:
            name_b = name.encode("utf-8") + b"\x00"
            hdr = (
                f"070701{1:08x}{mode:08x}{0:08x}{0:08x}{1:08x}{0:08x}"
                f"{len(data):08x}{0:08x}{0:08x}{0:08x}{0:08x}{len(name_b):08x}{0:08x}"
            ).encode("ascii")
            rec = hdr + name_b
            rec += b"\x00" * ((4 - len(rec) % 4) % 4)
            rec += data
            rec += b"\x00" * ((4 - len(rec) % 4) % 4)
            return rec

        orig_init = b"\x7fELF\x02\x01\x01\x00ORIG_STOCK_INIT_PAYLOAD" + b"\x00" * 64
        ramdisk = _cpio_entry("init", orig_init, 0o100755) + _cpio_entry("TRAILER!!!", b"", 0)
        # Android boot image v4 header (1580 bytes, padded to 4096 page)
        hdr = bytearray(4096)
        hdr[0:8] = b"ANDROID!"
        struct.pack_into("<IIIII", hdr, 8, 0, len(ramdisk), 0, 1580, 0)
        struct.pack_into("<I", hdr, 40, 4)  # header_version = 4
        rd_pad = ramdisk + b"\x00" * ((4096 - len(ramdisk) % 4096) % 4096)
        raw_img = bytes(hdr) + rd_pad
        raw_img += b"\x00" * (2 * 1024 * 1024 - len(raw_img))

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            stock_img = td / "stock_init_boot.img"
            stock_img.write_bytes(raw_img)
            self.assertFalse(boot_patcher.is_ksu_patched_image(stock_img, str(mb)))

            p1 = td / "patched1.img"
            boot_patcher.patch_init_boot(stock_img, p1, REPO_ROOT, ksud_bin=ksud, kmi="android15-6.6")
            self.assertTrue(boot_patcher.is_ksu_patched_image(p1, str(mb)))
            self.assertEqual(p1.stat().st_size, stock_img.stat().st_size)

            # Re-patching an already-patched image must preserve original init.real!
            p2 = td / "patched2.img"
            boot_patcher.patch_init_boot(p1, p2, REPO_ROOT, ksud_bin=ksud, kmi="android16-6.12")
            vdir = td / "verify_p2"
            vdir.mkdir()
            subprocess.run([str(mb), "unpack", str(p2)], cwd=vdir, check=True, capture_output=True)
            subprocess.run([str(mb), "cpio", "ramdisk.cpio", "extract init.real init_real.bin"], cwd=vdir, check=True, capture_output=True)
            subprocess.run([str(mb), "cpio", "ramdisk.cpio", "extract kernelsu.ko ko.bin"], cwd=vdir, check=True, capture_output=True)
            self.assertEqual((vdir / "init_real.bin").read_bytes(), orig_init)
            self.assertIn(b"vermagic=6.12.", (vdir / "ko.bin").read_bytes())


class TestOtaAutopatchDaemon(unittest.TestCase):
    def test_all_11_full_delta_and_legacy_boot_scenarios(self) -> None:
        import shutil
        import time

        flock_bin = shutil.which("flock")
        if not flock_bin:
            self.skipTest("flock not installed")
        bb_bin = shutil.which("busybox") or ""
        shell_cmd = [bb_bin, "sh"] if bb_bin else ["sh"]

        src_script = (REPO_ROOT / "config" / "settings" / "ota-autopatch.sh").read_text(encoding="utf-8")

        with tempfile.TemporaryDirectory(prefix="pocoroot_ota_") as tmp:
            td = Path(tmp)
            p_dir = td / "pocoroot"
            svc_dir = td / "service.d"
            ue_log = td / "ue_log"
            (ue_log / "update_log").mkdir(parents=True)
            ue_prefs = td / "ue_prefs"
            dl_rom = td / "downloaded_rom"
            for d in (p_dir, svc_dir, ue_prefs, dl_rom):
                d.mkdir(parents=True, exist_ok=True)

            script = svc_dir / "zz-ota-autopatch.sh"
            patched = (
                src_script
                .replace("/data/adb/pocoroot", str(p_dir))
                .replace("/data/adb/service.d/zz-ota-autopatch.sh", str(script))
                .replace("/data/adb/ksud", str(td / "ksud"))
                .replace("/data/adb/ksu/bin/busybox", bb_bin or "/nonexistent/busybox")
                .replace("/dev/block/by-name", str(td))
                .replace("/dev/pocoroot-ota-watch.health", str(td / "ota.health"))
                .replace("/data/misc/update_engine_log", str(ue_log))
                .replace("/data/misc/update_engine/prefs", str(ue_prefs))
                .replace("/proc/sys/kernel/random/boot_id", str(td / "boot_id"))
                .replace("/proc/stat", str(td / "proc_stat"))
                .replace("/system/bin/flock", flock_bin)
                .replace("sleep 0.25", "sleep 0.05")
            )
            script.write_text(patched, encoding="utf-8")
            script.chmod(0o755)

            getprop = td / "getprop"
            getprop.write_text(
                f"""#!/bin/sh
case "$1" in
  ro.boot.slot_suffix) cat "{td}/cur_slot" ;;
  ro.build.fingerprint) cat "{td}/cur_fp" ;;
  init.svc.update_engine_lazy) cat "{td}/engine" ;;
  init.svc.update_engine_resident) echo stopped ;;
  sys.powerctl) echo "" ;;
esac
""",
                encoding="utf-8",
            )
            getprop.chmod(0o755)

            ksud = td / "ksud"
            ksud.write_text(
                f"""#!/bin/sh
in_img=""
out_dir="."
out_name="out.img"
kmi=""
feat=""
while [ $# -gt 0 ]; do
  case "$1" in
    boot-patch) shift ;;
    -b|--boot) in_img="$2"; shift 2 ;;
    -o|--out) out_dir="$2"; shift 2 ;;
    --out-name) out_name="$2"; shift 2 ;;
    --kmi) kmi="$2"; shift 2 ;;
    --force-feature) feat="${{feat}}${{2}};"; shift 2 ;;
    --allow-shell) shift ;;
    *) shift ;;
  esac
done
printf 'kmi=%s feat=%s\\n' "$kmi" "$feat" >> "{td}/calls"
[ -e "{td}/fail" ] && exit 1
if [ -e "{td}/noop" ]; then cp "$in_img" "$out_dir/$out_name"; exit 0; fi
if [ -e "{td}/corrupt" ]; then
  printf 'CORRUPT!' > "$out_dir/$out_name"
  dd if=/dev/zero bs=1 count=4088 >> "$out_dir/$out_name" 2>/dev/null
  exit 0
fi
in_sz=$(stat -c %s "$in_img")
printf 'ANDROID!PATCHED_%s_kernelsu.ko_' "$kmi" > "$out_dir/$out_name"
hsz=$(stat -c %s "$out_dir/$out_name")
dd if="$in_img" bs=1 skip="$hsz" count=$((in_sz - hsz)) 2>/dev/null >> "$out_dir/$out_name"
exit 0
""",
                encoding="utf-8",
            )
            ksud.chmod(0o755)

            env = dict(**__import__("os").environ)
            env["PATH"] = f"{td}:{env.get('PATH', '')}"

            def make_img(path: Path, tag: str) -> None:
                data = f"ANDROID!{tag}".encode("utf-8")
                data += b"\x00" * (4096 - len(data))
                tmp_p = path.with_name(f"{path.name}.mktmp")
                tmp_p.write_bytes(data)
                tmp_p.replace(path)

            def make_boot(path: Path, kver: str) -> None:
                data = f"ANDROID!BOOT\0Linux version {kver} (kleaf@host) #1 SMP\0".encode("utf-8")
                data += b"\x00" * (8192 - len(data))
                tmp_p = path.with_name(f"{path.name}.mktmp")
                tmp_p.write_bytes(data)
                tmp_p.replace(path)

            health_f = td / "ota.health"
            calls_f = td / "calls"

            def await_health(state: str) -> None:
                for _ in range(80):
                    if health_f.is_file() and health_f.read_text(encoding="utf-8").strip().endswith(f" {state}"):
                        return
                    time.sleep(0.05)
                self.fail(f"Timeout waiting for health={state}, got={health_f.read_text() if health_f.exists() else None}")

            def await_calls(n: int) -> None:
                for _ in range(80):
                    if calls_f.is_file() and len(calls_f.read_text(encoding="utf-8").splitlines()) >= n:
                        return
                    time.sleep(0.05)
                got = len(calls_f.read_text().splitlines()) if calls_f.exists() else 0
                self.fail(f"Timeout waiting for {n} ksud calls (got {got})")

            (td / "cur_slot").write_text("_b\n", encoding="utf-8")
            (td / "cur_fp").write_text("fp1\n", encoding="utf-8")
            (td / "engine").write_text("stopped\n", encoding="utf-8")
            (td / "boot_id").write_text("boot-aaaa-1111\n", encoding="utf-8")
            (td / "proc_stat").write_text(f"btime {int(time.time()) - 30}\n", encoding="utf-8")
            make_img(td / "init_boot_a", "STOCK_A_V1")
            make_img(td / "init_boot_b", "PATCHED_B_V1_kernelsu.ko")
            make_boot(td / "boot_a", "6.6.118-android15-8-g0908354dac1b-4k")
            make_boot(td / "boot_b", "6.6.118-android15-8-g0908354dac1b-4k")
            make_img(p_dir / "stock_init_boot.img", "STOCK_B_V1")
            (p_dir / "stock_init_boot.fp").write_text("fp1\n", encoding="utf-8")
            (p_dir / "ota_autopatch.pid").write_text("999999\n", encoding="utf-8")

            # 1. Stale PID rejected, worker acquires flock and reports ok
            self.assertNotEqual(subprocess.run([*shell_cmd, str(script), "--status"], env=env, capture_output=True).returncode, 0)
            proc = subprocess.Popen([*shell_cmd, str(script), "--worker"], env=env)
            try:
                await_health("ok")
                self.assertEqual(subprocess.run([*shell_cmd, str(script), "--status"], env=env, capture_output=True).returncode, 0)
                # Duplicate worker exits cleanly
                self.assertEqual(subprocess.run([*shell_cmd, str(script), "--worker"], env=env, timeout=3).returncode, 0)

                # 2. CleanupPreviousUpdateAction never swaps active slot
                (ue_log / "update_engine.20261226-000001").write_text(
                    "Scheduling CleanupPreviousUpdateAction.\nCleanupSuccessfulUpdate()\n", encoding="utf-8",
                )
                (td / "engine").write_text("running\n", encoding="utf-8")
                time.sleep(0.25)
                self.assertFalse((p_dir / "swapped_active_to_stock_b").exists())
                self.assertIn(b"PATCHED_B_V1_kernelsu.ko", (td / "init_boot_b").read_bytes())
                (td / "engine").write_text("stopped\n", encoding="utf-8")
                (ue_log / "update_engine.20261226-000001").unlink()
                await_health("ok")

                # 3. Idle stale ZIP never swaps active slot
                (dl_rom / "stale.zip").write_bytes(b"zip")
                time.sleep(0.2)
                self.assertFalse((p_dir / "swapped_active_to_stock_b").exists())
                (dl_rom / "stale.zip").unlink()

                # 4. Standard Full/Delta OTA (engine stops)
                (ue_log / "update_engine.20261226-000002").write_text(
                    "Starting a new update fd://16\nActionProcessor: starting DownloadAction\n", encoding="utf-8",
                )
                (td / "engine").write_text("running\n", encoding="utf-8")
                await_health("waiting")
                self.assertTrue((p_dir / "swapped_active_to_stock_b").exists())
                self.assertEqual((td / "init_boot_b").read_bytes(), (p_dir / "stock_init_boot.img").read_bytes())
                make_img(td / "init_boot_a", "STOCK_A_V2")
                (td / "engine").write_text("stopped\n", encoding="utf-8")
                await_calls(1)
                await_health("ok")
                self.assertIn("kmi=android15-6.6", calls_f.read_text(encoding="utf-8"))
                self.assertIn(b"kernelsu.ko", (td / "init_boot_a").read_bytes())
                self.assertIn(b"STOCK_A_V2", (p_dir / "next_stock_init_boot.img").read_bytes())
                self.assertEqual((p_dir / "next_stock_init_boot.slot").read_text(encoding="utf-8").strip(), "_a")
                self.assertFalse((p_dir / "swapped_active_to_stock_b").exists())

                # 5. Live ue_log/ + boot_id while update_engine_lazy stays running
                (ue_log / "update_engine.20261226-000003").write_text(
                    "Starting a new update fd://16\nActionProcessor: starting DownloadAction\n", encoding="utf-8",
                )
                (td / "engine").write_text("running\n", encoding="utf-8")
                await_health("waiting")
                make_img(td / "init_boot_a", "STOCK_A_V3")
                (ue_prefs / "update-completed-on-boot-id").write_text("boot-aaaa-1111\n", encoding="utf-8")
                with (ue_log / "update_engine.20261226-000003").open("a", encoding="utf-8") as f:
                    f.write("ActionProcessor: finished last action PostinstallRunnerAction with code ErrorCode::kSuccess\n")
                    f.write("Update successfully applied, waiting to reboot.\n")
                await_calls(2)
                await_health("ok")
                self.assertFalse((p_dir / "swapped_active_to_stock_b").exists())
                # Appending teardown lines must not trigger a duplicate patch
                with (ue_log / "update_engine.20261226-000003").open("a", encoding="utf-8") as f:
                    f.write("UnmapAllPartitions done\n")
                time.sleep(0.2)
                self.assertEqual(len(calls_f.read_text(encoding="utf-8").splitlines()), 2)
                (ue_prefs / "update-completed-on-boot-id").unlink()
                (td / "engine").write_text("stopped\n", encoding="utf-8")

                # 6. Dynamic KMI upgrade on target boot_a (android16-6.12)
                make_boot(td / "boot_a", "6.12.76-android16-2-gabcdef-4k")
                make_img(td / "init_boot_a", "STOCK_A_A16")
                await_calls(3)
                await_health("ok")
                self.assertIn("kmi=android16-6.12", calls_f.read_text(encoding="utf-8").splitlines()[-1])

                # 7. Aborted OTA restores active slot immediately while engine running
                (ue_log / "update_engine.20261226-000004").write_text(
                    "Starting a new update fd://16\nActionProcessor: starting DownloadAction\n", encoding="utf-8",
                )
                (td / "engine").write_text("running\n", encoding="utf-8")
                await_health("waiting")
                self.assertTrue((p_dir / "swapped_active_to_stock_b").exists())
                with (ue_log / "update_engine.20261226-000004").open("a", encoding="utf-8") as f:
                    f.write("ActionProcessor: finished last action DownloadAction with code ErrorCode::kDownloadTransferError\n")
                    f.write("Aborting processing due to failure\n")
                await_health("ok")
                self.assertFalse((p_dir / "swapped_active_to_stock_b").exists())
                (td / "engine").write_text("stopped\n", encoding="utf-8")

                # 8. Failure, corrupt, noop rejection + --patch-now recovery
                (td / "fail").write_text("1", encoding="utf-8")
                make_img(td / "init_boot_a", "STOCK_A_FAIL")
                orig_sha = __import__("hashlib").sha256((td / "init_boot_a").read_bytes()).hexdigest()
                await_calls(4)
                await_health("error")
                self.assertEqual(__import__("hashlib").sha256((td / "init_boot_a").read_bytes()).hexdigest(), orig_sha)
                (td / "fail").unlink()

                (td / "corrupt").write_text("1", encoding="utf-8")
                make_img(td / "init_boot_a", "STOCK_A_CORRUPT")
                await_calls(5)
                await_health("error")
                (td / "corrupt").unlink()

                (td / "noop").write_text("1", encoding="utf-8")
                make_img(td / "init_boot_a", "STOCK_A_NOOP")
                await_calls(6)
                await_health("error")
                (td / "noop").unlink()

                pn = subprocess.run([*shell_cmd, str(script), "--patch-now"], env=env, text=True, capture_output=True)
                self.assertEqual(pn.returncode, 0, pn.stdout + pn.stderr)
                self.assertTrue(pn.stdout.startswith("OK patched "))
                await_health("ok")
            finally:
                proc.terminate()
                proc.wait(timeout=5)

            # 9. Unchanged-hash OTA patched once (after restart with baseline matching stock)
            make_img(td / "init_boot_a", "SAME_HASH_STOCK")
            same_sha = __import__("hashlib").sha256((td / "init_boot_a").read_bytes()).hexdigest()
            (p_dir / "ota_autopatch.state").write_text(f"_a {same_sha} ok - -\n", encoding="utf-8")
            (ue_log / "update_engine.20261226-000004").unlink()
            (ue_log / "update_engine.20261226-000003").unlink()
            proc = subprocess.Popen([*shell_cmd, str(script), "--worker"], env=env)
            try:
                await_health("ok")
                before = len(calls_f.read_text(encoding="utf-8").splitlines())
                (ue_log / "update_engine.20261226-000005").write_text(
                    "Starting a new update fd://16\nUpdate successfully applied, waiting to reboot.\n", encoding="utf-8",
                )
                (ue_prefs / "update-completed-on-boot-id").write_text("boot-aaaa-1111\n", encoding="utf-8")
                health_f.unlink(missing_ok=True)
                (td / "engine").write_text("running\n", encoding="utf-8")
                await_calls(before + 1)
                await_health("ok")
                self.assertIn(b"kernelsu.ko", (td / "init_boot_a").read_bytes())
                (ue_prefs / "update-completed-on-boot-id").unlink()
                (td / "engine").write_text("stopped\n", encoding="utf-8")
            finally:
                proc.terminate()
                proc.wait(timeout=5)

            # 10. Same-fp .slot promotion, crash recovery & poisoned stock purge
            (td / "cur_slot").write_text("_a\n", encoding="utf-8")
            (td / "cur_fp").write_text("fp1\n", encoding="utf-8")
            make_img(td / "init_boot_a", "STOCK_A_AFTER_CRASH")
            make_img(p_dir / "next_stock_init_boot.img", "PROMOTED_FOR_SAME_FP")
            (p_dir / "next_stock_init_boot.slot").write_text("_a\n", encoding="utf-8")
            make_img(p_dir / "patched_init_boot_a.img", "RECOVERED_A_kernelsu.ko")
            (p_dir / "swapped_active_to_stock_a").write_text("deadbeef\n", encoding="utf-8")
            for f in ue_log.glob("update_engine.*"):
                f.unlink()
            proc = subprocess.Popen([*shell_cmd, str(script), "--worker"], env=env)
            try:
                await_health("ok")
                self.assertIn(b"PROMOTED_FOR_SAME_FP", (p_dir / "stock_init_boot.img").read_bytes())
                self.assertFalse((p_dir / "swapped_active_to_stock_a").exists())
                self.assertIn(b"RECOVERED_A_kernelsu.ko", (td / "init_boot_a").read_bytes())
            finally:
                proc.terminate()
                proc.wait(timeout=5)

            make_img(p_dir / "stock_init_boot.img", "POISONED_kernelsu.ko")
            proc = subprocess.Popen([*shell_cmd, str(script), "--worker"], env=env)
            try:
                await_health("ok")
                self.assertFalse((p_dir / "stock_init_boot.img").exists())
                self.assertFalse((p_dir / "stock_init_boot.fp").exists())
            finally:
                proc.terminate()
                proc.wait(timeout=5)

            # 11. Legacy boot-only POCO device (no init_boot_a/b partitions)
            (td / "init_boot_a").unlink()
            (td / "init_boot_b").unlink()
            (td / "cur_slot").write_text("_b\n", encoding="utf-8")
            make_boot(td / "boot_a", "6.1.75-android14-11-g1234")
            make_boot(td / "boot_b", "6.1.75-android14-11-g1234")
            (p_dir / "ota_autopatch.state").unlink(missing_ok=True)
            proc = subprocess.Popen([*shell_cmd, str(script), "--worker"], env=env)
            try:
                await_health("ok")
                before = len(calls_f.read_text(encoding="utf-8").splitlines())
                health_f.unlink(missing_ok=True)
                make_boot(td / "boot_a", "6.1.80-android14-11-g5678")
                await_calls(before + 1)
                await_health("ok")
                self.assertIn("kmi=android14-6.1", calls_f.read_text(encoding="utf-8").splitlines()[-1])
                self.assertIn(b"PATCHED_android14-6.1_kernelsu.ko", (td / "boot_a").read_bytes())
            finally:
                proc.terminate()
                proc.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
