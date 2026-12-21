# Boot / init_boot Images for POCOF7_HOS4

Place the device-specific patched boot image here before flashing:
- `init_boot-POCOF7_HOS4-ksunext-lkm.img`

### Option A: Release Archive (Recommended)
Pre-built profile release archives (`POCOROOTNext-POCOF7_HOS4.zip`) from GitHub Releases already include the patched `init_boot-POCOF7_HOS4-ksunext-lkm.img` in this folder.

### Option B: Patch Your Own Stock `init_boot.img`
Extract `init_boot.img` from your exact HyperOS 4 Fastboot ROM and run:
- **Linux / macOS:** `./install.sh --profile POCOF7_HOS4 --patch-boot /path/to/init_boot.img`
- **Windows:** `install.bat --profile POCOF7_HOS4 --patch-boot C:\path\to\init_boot.img`
