#!/usr/bin/env python3
"""Automated repository & stack integrity verification for POCOROOTNext."""

from __future__ import annotations

import json
import py_compile
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    # 1. Python syntax check
    for py_file in [*sorted((REPO_ROOT / "core").glob("*.py")), *sorted((REPO_ROOT / "tools").glob("*.py"))]:
        py_compile.compile(str(py_file), doraise=True)

    # 2. Shell syntax check
    sh_files = [REPO_ROOT / "install.sh", *sorted((REPO_ROOT / "config" / "settings").glob("*.sh"))]
    for sh_file in sh_files:
        subprocess.run(["sh", "-n", str(sh_file)], check=True)

    # 3. Verify 20 languages in i18n
    sys.path.insert(0, str(REPO_ROOT / "core"))
    from i18n import SUPPORTED_LANGS, detect_host_lang  # noqa: E402
    assert len(SUPPORTED_LANGS) == 20, f"Expected 20 languages, got {len(SUPPORTED_LANGS)}"
    assert detect_host_lang("xx_XX") == "en", "Fallback to 'en' failed"

    # 4. Verify boot_patcher embeds allow_shell=1 & su_compat:1 and pocoroot passes dynamic kmi
    bp_text = (REPO_ROOT / "core" / "boot_patcher.py").read_text(encoding="utf-8")
    assert "allow_shell=1" in bp_text and "su_compat:1" in bp_text, "Missing allow_shell/su_compat in boot_patcher.py"
    for sym in ("is_ksu_patched_image", "extract_boot_from_ota_payload", "exists init.real"):
        assert sym in bp_text, f"Missing '{sym}' hardening in boot_patcher.py"
    ota_sh = (REPO_ROOT / "config" / "settings" / "ota-autopatch.sh").read_text(encoding="utf-8")
    for token in ("flock", "update-completed-on-boot-id", "is_cleanup_only", "detect_target_kmi", "su_compat=1", "--out-name out.img", "SWAPPED_FLAG"):
        assert token in ota_sh, f"Missing '{token}' in config/settings/ota-autopatch.sh"
    dg_text = (REPO_ROOT / "core" / "device_guard.py").read_text(encoding="utf-8")
    assert "is_gki_kernel" in dg_text, "Missing is_gki_kernel guard in device_guard.py"
    pr_text = (REPO_ROOT / "core" / "pocoroot.py").read_text(encoding="utf-8")
    assert "kmi=effective_kmi" in pr_text and "kmi=kmi" in pr_text, "pocoroot.py must pass dynamic kmi to patch_init_boot"

    # 5. Verify HOS4 universal profile & non-downgrade SUSFS
    prof = json.loads((REPO_ROOT / "profiles" / "HOS4" / "profile.json").read_text(encoding="utf-8"))
    assert prof["root"]["susfs"] >= "2.3.0", f"SUSFS downgraded: {prof['root']['susfs']}"

    # 6. Verify KSU-Next 33455+ source in apps.manifest
    manifest = (REPO_ROOT / "config" / "apps.manifest").read_text(encoding="utf-8")
    assert "com.rifsxd.ksunext|github|3114asi/POCOROOTNext@tools" in manifest, "apps.manifest must point to @tools"

    # 7. Verify default island wallpaper exists
    for fname in ("home.webp", "lock.webp", "wallpaper_info.xml"):
        assert (REPO_ROOT / "config" / "wallpaper" / fname).is_file(), f"Missing wallpaper file: {fname}"

    # 8. Verify power_button_long_press is 1 (Power Menu), never 0 (Nothing)
    for rel in ("core/pocoroot.py", "config/settings/ota-heal.sh"):
        txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "power_button_long_press 1" in txt, f"Missing power_button_long_press 1 in {rel}"
        assert "power_button_long_press 0" not in txt, f"Broken power_button_long_press 0 in {rel}"

    # 9. Run offline unit & integration test suite
    subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(REPO_ROOT / "tests"), "-v"],
        check=True,
    )

    print("[+] All POCOROOTNext integrity checks PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
