# Boot / init_boot Images for `onyx_HOS4` (POCO F7 · HyperOS 4)

Place the device-specific patched boot image here before flashing:
- `init_boot-onyx_HOS4-ksunext-lkm.img`

### Option A: Release Archive (Recommended)
Pre-built profile release archives (`POCOROOTNext-onyx_HOS4.zip`) from GitHub Releases already include the patched `init_boot-onyx_HOS4-ksunext-lkm.img` in this folder.

### Option B: Patch Your Own Stock `init_boot.img`
Extract `init_boot.img` from your exact HyperOS 4 Fastboot ROM and run:
- **Linux / macOS:** `./install.sh --profile onyx_HOS4 --patch-boot /path/to/init_boot.img`
- **Windows:** `install.bat --profile onyx_HOS4 --patch-boot C:\path\to\init_boot.img`
