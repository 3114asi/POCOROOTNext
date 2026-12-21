<div align="center">

# 🛡️ POCOROOTNext — Suite Root, Debloat & Play Integrity Otomatis untuk POCO

**Alat lintas platform (Windows · macOS · Linux) untuk root bersih KernelSU-Next + SUSFS, hapus iklan, optimasi sistem, dan penyembunyian detektor di perangkat POCO & Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Baca dalam bahasa lain (20 bahasa):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · **Bahasa Indonesia** · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Mengapa POCOROOTNext?

Mengatur ponsel **POCO / Xiaomi HyperOS** yang baru di-flash secara manual memakan waktu berjam-jam: mem-patch `init_boot.img`, flash ke slot A/B yang tepat, menghapus bloatware tanpa merusak pembaruan sistem, serta menyetel Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** meringkas semuanya menjadi **satu perintah otomatis yang aman**:

* 🛡️ **Proteksi Anti-Brick (Model Guard):** Sebelum flash, `device_guard.py` memeriksa `fastboot getvar product` dan `adb getprop ro.product.device` (`HOS4` → `onyx`). Salah flash perangkat lain **tidak mungkin terjadi**.
* 💻 **Lintas Platform:** Python 3 murni (`core/pocoroot.py`) dengan `install.bat` (Windows) dan `install.sh` (Linux / macOS).
* 🧹 **Hanya Aplikasi Dasar:** Menjaga **100% aplikasi standar** (Pembaruan, Pembersih, Telepon & Pesan Xiaomi, Galeri, Kamera, Play Store) sambil menghapus iklan, MSA, analitik, dan game preload tak dikenal (whitelist).
* 🧩 **Stack Modul Lengkap:** Memasang dan mengatur **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font**, dan **POCOCNLauncher**.
* 🎨 **CLI Modern + Tampilan HOSF7:** Bilah progres langsung, **wallpaper Island**, **AOD/Layar kunci** (tanpa ikon kamera), **Blur**, **grid 4×6 dengan bilah pencarian ringkas**, **layar tetap menyala di USB**, **tanpa peringatan volume tinggi**, dan **senter/menu tombol daya**.
* ⚡ **Auto-Patch OTA Instan:** `service.d/zz-ota-autopatch.sh` mendeteksi perubahan SHA256 slot tidak aktif saat `update_engine_lazy` selesai dan langsung mem-patch via `ksud boot-patch --ota --flash --allow-shell` sebelum reboot.

---

## 🔥 Sebelum vs. Sesudah

| Fitur | HyperOS Stock Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Penyembunyian Kernel** | ❌ Tidak ada | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Detektor** | ❌ Gagal saat bootloader terbuka | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Iklan & Bloatware** | 📢 MSA, analitik, game | 🧹 **100% Bersih (Dapat dipulihkan, app standar aman)** |
| **Pengaturan HyperOS** | ⚠️ Peringatan volume, kamera kunci | ⚙️ **Otomatis (volume, cari ringkas, USB, senter)** |
| **Proteksi Salah Model** | ❌ Risiko manual | 🛡️ **Cek ketat `codename` & OS di Fastboot & ADB** |
| **Dukungan OS PC** | Hanya bash Linux | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Profil Perangkat & OS (`profiles/`)

Profil universal dengan unduhan otomatis `init_boot.img` stock 8 MB dari GitHub Release `boots`:

| ID Profil | Perangkat | Codename | OS / Android | Root / KMI | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Siap |
| `_template` | *POCO / Xiaomi apa saja* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Templat |

---

## 📥 Mulai Cepat (Windows · macOS · Linux)

### ⚠️ Syarat Wajib Sebelum Mulai
1. **Instalasi bersih HyperOS via Fastboot:** Flash terlebih dahulu ROM resmi HyperOS yang bersih melalui Fastboot.
2. **Bootloader Terbuka (Unlocked):** Bootloader perangkat harus sudah di-unlock.
3. **Masuk ke Android & Aktifkan ADB (USB Debugging):**
   * Lewati pengaturan awal dengan cepat (Wi‑Fi dan akun bisa dilewati).
   * Buka **Setelan → Tentang ponsel** dan ketuk **Versi OS** 7 kali.
   * Buka **Setelan → Setelan tambahan → Opsi pengembang → USB debugging**.
   * Hubungkan kabel USB dan ketuk **"Selalu izinkan dari komputer ini"**.

### 1. Unduh & Ekstrak
Unduh arsip (mis. `POCOROOTNext-HOS4.zip`) dari [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) atau clone repositori:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Jalankan Instalasi Otomatis
Pastikan ponsel berada di **Android (ADB aktif dan diizinkan)**, lalu jalankan:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Skrip akan mengunduh dan mem-patch `init_boot.img`, reboot ke Fastboot untuk flash, kembali ke Android, membersihkan bloatware, memasang modul, menerapkan setelan, dan reboot terakhir. *(Jangan cabut kabel USB sampai selesai.)*

### 3. Flag Utama
| Flag | Fungsi |
| :--- | :--- |
| *(tanpa flag)* / `--auto` | Instalasi otomatis penuh dari Android (ADB): patch/flash `init_boot`, debloat, modul, setelan & detektor |
| `--check` | Cek baca-saja: model, HyperOS, root (`ksud`) & SUSFS |
| `--flash` | Verifikasi codename & unlock di Fastboot lalu flash `init_boot` |
| `--debloat` / `--debloat-restore` | Hapus iklan/MSA/preload (atau pulihkan aplikasi sistem) |
| `--settings` | Terapkan ulang setelan visual, launcher, layar kunci, volume & tombol daya |
| `--detectors` | Terapkan ulang Play Integrity (IB/PIF/TSOSS), HMA, fitur KSU & SUSFS |
| `--dry-run` | Pratinjau tanpa mengubah perangkat *(lihat `--help` untuk flag lanjutan)* |

---

## 🌍 20 Bahasa

Dokumentasi tersedia dalam **20 bahasa** (`en` sebagai cadangan):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Dukung Proyek

**POCOROOTNext** dibuat dari puluhan jam pengujian kernel/LKM dan Play Integrity — **100% gratis, open-source, dan bebas iklan**.

> 💭 *Dukungan kecil sekalipun memotivasi kami mendukung lebih banyak perangkat POCO dan Xiaomi.*

* 💳 **Kartu Internasional (Mastercard):** `5324 1030 0026 8490`
* 💳 **Kartu Rusia (МИР):** `2204 3206 8152 8073`
* 🌐 **Halaman Dukungan:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Detail lengkap:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ FAQ & Detail Teknis

<details>
<summary><b>Bagaimana proteksi salah perangkat bekerja?</b></summary>

Sebelum flash di Fastboot, `core/device_guard.py` mengecek `product` dan `unlocked`; di ADB mengecek `ro.product.device` dan `ro.mi.os.version.incremental`. Jika tidak cocok, proses langsung dihentikan.
</details>

<details>
<summary><b>Apakah debloat merusak Pembaruan Sistem, Telepon, atau Play Store?</b></summary>

Tidak. `config/debloat.keep` melindungi `com.xiaomi.discover`, Telepon, Pesan, Galeri, Kamera, Keamanan, `com.android.vending`, dan `com.google.android.gms`. Semuanya dapat dipulihkan via `--debloat-restore`.
</details>
