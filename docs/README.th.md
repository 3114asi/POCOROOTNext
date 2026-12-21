<div align="center">

# 🛡️ POCOROOTNext — ชุดเครื่องมือ Root, Debloat และ Play Integrity อัตโนมัติสำหรับ POCO

**เครื่องมือข้ามแพลตฟอร์ม (Windows · macOS · Linux) สำหรับรูทสะอาดด้วย KernelSU-Next + SUSFS ลบโฆษณา ปรับแต่งระบบ และซ่อนรูทบน POCO และ Xiaomi HyperOS**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **อ่านเป็นภาษาอื่น (20 ภาษา):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · **ไทย** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ ทำไมต้อง POCOROOTNext?

การตั้งค่ามือถือ **POCO / Xiaomi HyperOS** ที่เพิ่งแฟลชใหม่ด้วยตนเองใช้เวลานานและเสี่ยงพลาด: ต้องแพตช์ `init_boot.img` แฟลชให้ถูก slot A/B ลบแอปขยะโดยไม่ทำลายตัวอัปเดตระบบ และตั้งค่า Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS

**POCOROOTNext** รวมทุกขั้นตอนไว้ใน **คำสั่งเดียวที่ปลอดภัยและอัตโนมัติ**:

* 🛡️ **ป้องกันเครื่องดับ (Model Guard):** ก่อนแฟลช `device_guard.py` จะตรวจ `fastboot getvar product` และ `adb getprop ro.product.device` (`HOS4` → `onyx`) จึง **ไม่มีทางแฟลชผิดรุ่น**
* 💻 **ข้ามแพลตฟอร์มแท้จริง:** Python 3 ล้วน (`core/pocoroot.py`) พร้อม `install.bat` (Windows) และ `install.sh` (Linux / macOS)
* 🧹 **เหลือเฉพาะแอปพื้นฐาน:** คง **แอปมาตรฐาน 100%** (ตัวอัปเดตระบบ, ล้างขยะ, โทรศัพท์/ข้อความ Xiaomi, แกลเลอรี, กล้อง, Play Store) ลบโฆษณา MSA และเกมติดตั้งล่วงหน้าที่ไม่รู้จัก (Whitelist)
* 🧩 **ชุดโมดูลครบวงจร:** ติดตั้งและตั้งค่า **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** และ **POCOCNLauncher**
* 🎨 **CLI ทันสมัย + หน้าตา HOSF7:** แถบดาวน์โหลดสด, **วอลเปเปอร์ Island**, **AOD/หน้าจอล็อก** (ลบไอคอนกล้อง), **Blur**, **หน้าจอ 4×6 พร้อมแถบค้นหากะทัดรัด**, **จอไม่ดับเมื่อเสียบ USB**, **ไม่มีเตือนเสียงดัง** และ **ไฟฉาย/เมนูเปิดปิดที่ปุ่ม Power**
* ⚡ **แพตช์ OTA อัตโนมัติทันที:** `service.d/zz-ota-autopatch.sh` ตรวจจับการเปลี่ยน SHA256 ของ slot สำรองเมื่อ `update_engine_lazy` เสร็จสิ้น แล้วรัน `ksud boot-patch --ota --flash --allow-shell` ก่อนรีบูต

---

## 🔥 ก่อน vs. หลัง

| คุณสมบัติ | HyperOS เดิม Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root และการซ่อนระดับ Kernel** | ❌ ไม่มี | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & ตัวตรวจจับ** | ❌ ไม่ผ่านเมื่อปลดล็อก | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **โฆษณาและแอปขยะ** | 📢 MSA, วิเคราะห์, เกม | 🧹 **สะอาด 100% (กู้คืนได้ แอปหลักอยู่ครบ)** |
| **การตั้งค่า HyperOS** | ⚠️ เตือนเสียงดัง, กล้องหน้าจอล็อก | ⚙️ **ตั้งให้อัตโนมัติ (เสียง, ค้นหากะทัดรัด, USB, ไฟฉาย)** |
| **ป้องกันแฟลชผิดรุ่น** | ❌ เสี่ยงทำพลาดเอง | 🛡️ **ตรวจ `codename` และ OS เข้มงวดทั้ง Fastboot & ADB** |
| **รองรับ OS คอมพิวเตอร์** | เฉพาะ bash บน Linux | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 โปรไฟล์อุปกรณ์และ OS (`profiles/`)

โปรไฟล์สากลที่ดาวน์โหลด `init_boot.img` เดิมขนาด 8 MB อัตโนมัติจาก GitHub Release `boots`:

| รหัสโปรไฟล์ | อุปกรณ์ | Codename | OS / Android | Root / KMI | สถานะ |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ พร้อม |
| `_template` | *POCO / Xiaomi ทุกรุ่น* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 แม่แบบ |

---

## 📥 เริ่มต้นใช้งานอย่างรวดเร็ว (Windows · macOS · Linux)

### ⚠️ ข้อกำหนดเบื้องต้น (จำเป็น)
1. **ติดตั้ง HyperOS แบบคลีนผ่าน Fastboot:** แฟลชรอมทางการแบบคลีนผ่าน Fastboot ก่อน เพื่อไม่ให้มีโมดูลเก่าค้างอยู่
2. **ปลดล็อก Bootloader แล้ว:** เครื่องต้องปลดล็อก Bootloader แล้ว
3. **เข้า Android และเปิด ADB (แก้ไขข้อบกพร่อง USB):**
   * ข้ามการตั้งค่าเริ่มต้นอย่างรวดเร็ว (ข้าม Wi‑Fi และบัญชีได้)
   * ไปที่ **การตั้งค่า → เกี่ยวกับโทรศัพท์** แตะ **เวอร์ชัน OS** 7 ครั้ง
   * ไปที่ **การตั้งค่า → การตั้งค่าเพิ่มเติม → ตัวเลือกนักพัฒนา → การแก้ไขข้อบกพร่อง USB**
   * เสียบสาย USB และกด **"อนุญาตจากคอมพิวเตอร์เครื่องนี้เสมอ"**

### 1. ดาวน์โหลดและแตกไฟล์
ดาวน์โหลดไฟล์ (เช่น `POCOROOTNext-HOS4.zip`) จาก [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) หรือ clone รีโป:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. รันการติดตั้งอัตโนมัติ
เปิดเครื่องไว้ในโหมด **Android (เปิดและอนุญาต ADB แล้ว)** จากนั้นรัน:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 สคริปต์จะดาวน์โหลดและแพตช์ `init_boot.img` รีบูตเข้า Fastboot เพื่อแฟลช กลับมาที่ Android ลบแอปขยะ ติดตั้งโมดูล ตั้งค่า และรีบูตเมื่อเสร็จ *(ห้ามถอดสาย USB จนกว่าจะเสร็จสิ้น)*

### 3. แฟล็กที่จำเป็น
| แฟล็ก | หน้าที่ |
| :--- | :--- |
| *(ไม่ใส่แฟล็ก)* / `--auto` | ติดตั้งอัตโนมัติเต็มรูปแบบจาก Android (ADB): แพตช์/แฟลช `init_boot`, debloat, โมดูล, ตั้งค่า และซ่อนรูท |
| `--check` | ตรวจสอบแบบอ่านอย่างเดียว: รุ่น, HyperOS, root (`ksud`) และ SUSFS |
| `--flash` | ตรวจ codename และสถานะปลดล็อกใน Fastboot แล้วแฟลช `init_boot` |
| `--debloat` / `--debloat-restore` | ลบโฆษณา/MSA/แอปแถม (หรือกู้คืนแอปที่ลบไป) |
| `--settings` | ตั้งค่าหน้าตา Launcher, หน้าจอล็อก, เสียง และปุ่ม Power ใหม่ |
| `--detectors` | ตั้งค่า Play Integrity (IB/PIF/TSOSS), HMA, KSU และ SUSFS ใหม่ |
| `--dry-run` | ดูตัวอย่างการทำงานโดยไม่แก้ไขเครื่อง *(ดู `--help` สำหรับแฟล็กขั้นสูง)* |

---

## 🌍 20 ภาษา

เอกสารครบถ้วนใน **20 ภาษา** (ค่าเริ่มต้น `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 สนับสนุนโปรเจกต์

**POCOROOTNext** เกิดจากการทดสอบเคอร์เนล/LKM และ Play Integrity หลายสิบชั่วโมง — **ฟรี 100% โอเพนซอร์ส ไม่มีโฆษณา**

> 💭 *กำลังใจเล็กๆ ช่วยให้เราพัฒนาต่อและรองรับมือถือ POCO / Xiaomi ได้มากขึ้น*

* 💳 **บัตรต่างประเทศ (Mastercard):** `5324 1030 0026 8490`
* 💳 **บัตรรัสเซีย (МИР):** `2204 3206 8152 8073`
* 🌐 **หน้าสนับสนุน:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **รายละเอียดทั้งหมด:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ คำถามที่พบบ่อย

<details>
<summary><b>ระบบป้องกันแฟลชผิดรุ่นทำงานอย่างไร?</b></summary>

ก่อนแฟลชใน Fastboot `core/device_guard.py` ตรวจ `product` และ `unlocked` ส่วนใน ADB ตรวจ `ro.product.device` และ `ro.mi.os.version.incremental` หากไม่ตรงจะหยุดทันที
</details>

<details>
<summary><b>การลบแอปขยะจะทำให้อัปเดตระบบ โทรศัพท์ หรือ Play Store พังไหม?</b></summary>

ไม่ `config/debloat.keep` ป้องกัน `com.xiaomi.discover`, โทรศัพท์, ข้อความ, แกลเลอรี, กล้อง, ความปลอดภัย, `com.android.vending` และ `com.google.android.gms` กู้คืนได้ด้วย `--debloat-restore`
</details>
