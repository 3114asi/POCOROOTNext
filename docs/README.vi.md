<div align="center">

# 🛡️ POCOROOTNext — Bộ Cài Đặt Root, Debloat & Play Integrity Tự Động cho POCO

**Công cụ đa nền tảng (Windows · macOS · Linux) giúp root sạch với KernelSU-Next + SUSFS, gỡ quảng cáo, tinh chỉnh hệ thống và ẩn trình phát hiện cho POCO & Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Đọc bằng ngôn ngữ khác (20 ngôn ngữ):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · **Tiếng Việt** · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Tại sao chọn POCOROOTNext?

Thiết lập thủ công một chiếc **POCO / Xiaomi HyperOS** mới flash mất hàng giờ và dễ lỗi: patch `init_boot.img`, flash đúng slot A/B, xóa rác mà không làm hỏng trình cập nhật hệ thống, và tinh chỉnh Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** gói gọn toàn bộ quy trình thành **một lệnh tự động an toàn**:

* 🛡️ **Bảo Vệ Chống Brick (Model Guard):** Trước khi flash, `device_guard.py` kiểm tra `fastboot getvar product` và `adb getprop ro.product.device` (`HOS4` → `onyx`). Không thể flash nhầm máy khác.
* 💻 **Đa Nền Tảng:** Python 3 thuần (`core/pocoroot.py`) kèm `install.bat` (Windows) và `install.sh` (Linux / macOS).
* 🧹 **Chỉ Giữ Ứng Dụng Cơ Bản:** Giữ **100% app gốc** (Cập nhật hệ thống, Dọn dẹp, Điện thoại & Tin nhắn Xiaomi, Thư viện, Máy ảnh, Play Store), xóa quảng cáo, MSA, phân tích và game cài sẵn lạ (danh sách trắng).
* 🧩 **Đầy Đủ Module & Ẩn Root:** Cài đặt và cấu hình **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** và **POCOCNLauncher**.
* 🎨 **CLI Hiện Đại + Giao Diện HOSF7:** Thanh tiến trình trực tiếp, **hình nền Island**, **AOD/Màn hình khóa** (bỏ phím tắt camera), **Blur**, **lưới 4×6 với thanh tìm kiếm gọn**, **sáng màn hình khi cắm USB**, **tắt cảnh báo âm lượng cao** và **đèn pin/menu nút nguồn**.
* ⚡ **Tự Động Patch OTA Tức Thì:** `service.d/zz-ota-autopatch.sh` phát hiện thay đổi SHA256 ở slot dự phòng khi `update_engine_lazy` xong và chạy `ksud boot-patch --ota --flash --allow-shell` trước khi khởi động lại.

---

## 🔥 Trước vs. Sau

| Tính năng | HyperOS Gốc Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Ẩn Trong Kernel** | ❌ Không | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Trình Kiểm Tra** | ❌ Lỗi khi mở khóa bootloader | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Quảng Cáo & Rác Hệ Thống** | 📢 MSA, phân tích, game | 🧹 **Sạch 100% (Khôi phục được, app gốc nguyên vẹn)** |
| **Tinh Chỉnh HyperOS** | ⚠️ Cảnh báo âm lượng, camera khóa | ⚙️ **Tự động (âm lượng, tìm kiếm gọn, USB, đèn pin)** |
| **Chống Flash Nhầm Máy** | ❌ Rủi ro thủ công | 🛡️ **Kiểm tra chặt `codename` & OS ở Fastboot & ADB** |
| **Hỗ Trợ Hệ Điều Hành PC** | Chỉ bash trên Linux | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Hồ Sơ Thiết Bị & OS (`profiles/`)

Hồ sơ phổ quát tự động tải `init_boot.img` gốc 8 MB từ GitHub Release `boots`:

| ID Hồ Sơ | Thiết Bị | Codename | OS / Android | Root / KMI | Trạng Thái |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Sẵn sàng |
| `_template` | *Mọi POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Mẫu |

---

## 📥 Bắt Đầu Nhanh (Windows · macOS · Linux)

### ⚠️ Yêu Cầu Bắt Buộc Trước Khi Chạy
1. **Cài sạch HyperOS qua Fastboot:** Hãy flash ROM HyperOS chính thức sạch qua Fastboot trước để tránh xung đột module cũ.
2. **Đã mở khóa Bootloader:** Bootloader phải được unlock.
3. **Vào Android và bật ADB (Gỡ lỗi USB):**
   * Hoàn tất nhanh màn hình chào (có thể bỏ qua Wi‑Fi và tài khoản).
   * Vào **Cài đặt → Giới thiệu điện thoại**, chạm 7 lần vào **Phiên bản OS**.
   * Vào **Cài đặt → Cài đặt bổ sung → Tùy chọn nhà phát triển → Gỡ lỗi USB**.
   * Cắm cáp USB và chọn **"Luôn cho phép từ máy tính này"**.

### 1. Tải & Giải Nén
Tải tệp (vd `POCOROOTNext-HOS4.zip`) tại [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) hoặc clone repo:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Chạy Cài Đặt Tự Động
Giữ điện thoại ở **Android (đã bật và cấp quyền ADB)**, sau đó chạy:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Script sẽ tự tải và patch `init_boot.img`, vào Fastboot để flash, quay lại Android, xóa rác, cài module, áp dụng thiết lập và khởi động lại. *(Không rút cáp USB cho đến khi hoàn tất.)*

### 3. Các Cờ Quan Trọng
| Cờ | Chức năng |
| :--- | :--- |
| *(không cờ)* / `--auto` | Cài đặt tự động hoàn toàn từ Android (ADB): patch/flash `init_boot`, debloat, module, thiết lập & ẩn root |
| `--check` | Kiểm tra chỉ đọc: máy, HyperOS, root (`ksud`) & SUSFS |
| `--flash` | Kiểm tra codename & unlock ở Fastboot và flash `init_boot` |
| `--debloat` / `--debloat-restore` | Gỡ quảng cáo/MSA/preload (hoặc khôi phục app hệ thống) |
| `--settings` | Áp dụng lại giao diện, launcher, màn hình khóa, âm lượng & nút nguồn |
| `--detectors` | Áp dụng lại Play Integrity (IB/PIF/TSOSS), HMA, KSU & SUSFS |
| `--dry-run` | Xem trước thao tác mà không sửa máy *(xem `--help` cho cờ nâng cao)* |

---

## 🌍 20 Ngôn Ngữ

Tài liệu đầy đủ bằng **20 ngôn ngữ** (mặc định `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Ủng Hộ Dự Án

**POCOROOTNext** là thành quả hàng chục giờ thử nghiệm kernel/LKM và Play Integrity — **100% miễn phí, mã nguồn mở, không quảng cáo**.

> 💭 *Mọi đóng góp nhỏ đều là động lực để chúng tôi hỗ trợ thêm nhiều máy POCO & Xiaomi.*

* 💳 **Thẻ Quốc Tế (Mastercard):** `5324 1030 0026 8490`
* 💳 **Thẻ Nga (МИР):** `2204 3206 8152 8073`
* 🌐 **Trang Ủng Hộ:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Chi tiết đầy đủ:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ Câu Hỏi Thường Gặp

<details>
<summary><b>Bảo vệ chống flash nhầm máy hoạt động thế nào?</b></summary>

Trước khi flash ở Fastboot, `core/device_guard.py` kiểm tra `product` và `unlocked`; ở ADB kiểm tra `ro.product.device` và `ro.mi.os.version.incremental`. Nếu sai sẽ dừng ngay lập tức.
</details>

<details>
<summary><b>Debloat có làm hỏng Cập nhật hệ thống, Điện thoại hay Play Store không?</b></summary>

Không. `config/debloat.keep` bảo vệ `com.xiaomi.discover`, Điện thoại, Tin nhắn, Thư viện, Máy ảnh, Bảo mật, `com.android.vending` và `com.google.android.gms`. Mọi thứ đều khôi phục được bằng `--debloat-restore`.
</details>
