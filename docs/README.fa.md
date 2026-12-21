<div align="center">

# 🛡️ POCOROOTNext — مجموعه خودکار Root، پاک‌سازی و Play Integrity برای POCO

**ابزار چندسکویی (Windows · macOS · Linux) برای روت تمیز با KernelSU-Next + SUSFS، حذف تبلیغات، تنظیمات سیستم و مخفی‌سازی از ردیاب‌ها روی POCO و Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **خواندن به زبان دیگر (20 زبان):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **فارسی**

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ چرا POCOROOTNext؟

تنظیم دستی گوشی **POCO / Xiaomi HyperOS** پس از فلش تمیز ساعت‌ها زمان می‌برد: پچ `init_boot.img`، فلش اسلات صحیح A/B، حذف برنامه‌های اضافی بدون خراب کردن آپدیتر سیستم و تنظیم Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** تمام این مراحل را به **یک دستور خودکار و ایمن** تبدیل می‌کند:

* 🛡️ **محافظت ضد بریک (Model Guard):** پیش از هر فلش، `device_guard.py` مقادیر `fastboot getvar product` و `adb getprop ro.product.device` (`HOS4` → `onyx`) را بررسی می‌کند. فلش گوشی اشتباه **غیرممکن** است.
* 💻 **چندسکویی واقعی:** پایتون ۳ خالص (`core/pocoroot.py`) همراه با `install.bat` (ویندوز) و `install.sh` (لینوکس / مک).
* 🧹 **فقط برنامه‌های پایه:** **۱۰۰٪ برنامه‌های استاندارد** (آپدیتر، پاک‌کننده، تلفن و پیامک شیائومی، گالری، دوربین، Play Store) حفظ می‌شوند و تبلیغات، MSA و بازی‌های پیش‌فرض ناشناس (لیست سفید) حذف می‌گردند.
* 🧩 **پشته کامل ماژول‌ها:** نصب و پیکربندی **KernelSU-Next (uapi 6)**، **SUSFS 2.3.0**، **Hybrid-Mount**، **Zygisk-Next**، **Vector**، **HMA-OSS**، **Integrity-Box**، **Keybox AutoPilot**، **iOS Font** و **POCOCNLauncher**.
* 🎨 **CLI مدرن + ظاهر HOSF7:** نوار پیشرفت زنده، **والپیپر Island**، **AOD/صفحه قفل** (بدون میان‌بر دوربین)، **Blur**، **چیدمان ۴×۶ با نوار جستجوی فشرده**، **روشن ماندن صفحه در USB**، **حذف هشدار صدای بلند** و **چراغ‌قوه/منوی دکمه پاور**.
* ⚡ **آپدیت خودکار OTA بدون وقفه:** `service.d/zz-ota-autopatch.sh` تغییر SHA256 اسلات غیرفعال را پس از پایان `update_engine_lazy` تشخیص داده و پیش از ریبوت `ksud boot-patch --ota --flash --allow-shell` را اجرا می‌کند.

---

## 🔥 قبل و بعد

| ویژگی | HyperOS رسمی Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root و مخفی‌سازی کرنل** | ❌ ندارد | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity و ردیاب‌ها** | ❌ با بوت‌لودر باز رد می‌شود | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **تبلیغات و برنامه‌های اضافی** | 📢 MSA، آنالیتیکس، بازی‌ها | 🧹 **۱۰۰٪ پاک‌سازی (قابل بازگشت، برنامه‌های اصلی سالم)** |
| **تنظیمات HyperOS** | ⚠️ هشدار صدا، دوربین صفحه قفل | ⚙️ **خودکار (صدا، جستجوی فشرده، USB، چراغ‌قوه)** |
| **محافظت از مدل اشتباه** | ❌ ریسک دستی | 🛡️ **کنترل دقیق `codename` و OS در Fastboot و ADB** |
| **پشتیبانی سیستم‌عامل PC** | فقط bash لینوکس | 💻 **Windows (`install.bat`)، macOS و Linux (`install.sh`)** |

---

## 📦 پروفایل دستگاه و سیستم‌عامل (`profiles/`)

پروفایل‌های همگانی با دانلود خودکار `init_boot.img` استوک ۸ مگابایتی از GitHub Release `boots`:

| شناسه پروفایل | دستگاه | Codename | سیستم / Android | Root / KMI | وضعیت |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ آماده |
| `_template` | *هر دستگاه POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 الگو |

---

## 📥 شروع سریع (Windows · macOS · Linux)

### ⚠️ پیش‌نیازهای الزامی پیش از شروع
1. **نصب تمیز HyperOS از طریق Fastboot:** ابتدا رام رسمی تمیز HyperOS را از طریق Fastboot فلش کنید تا ماژول قدیمی باقی نماند.
2. **بوت‌لودر آنلاک (Unlocked):** بوت‌لودر دستگاه باید باز باشد.
3. **ورود به اندروید و فعال‌سازی ADB (اشکال‌زدایی USB):**
   * راه‌اندازی اولیه را سریع رد کنید (Wi‑Fi و حساب کاربری قابل رد شدن است).
   * به **تنظیمات → درباره تلفن** بروید و ۷ بار روی **نسخه OS** ضربه بزنید.
   * به **تنظیمات → تنظیمات بیشتر → گزینه‌های برنامه‌نویس → اشکال‌زدایی USB** بروید و فعالش کنید.
   * کابل USB را وصل کرده و **«همیشه از این کامپیوتر اجازه بده»** را تایید کنید.

### ۱. دانلود و استخراج
فایل (مثلاً `POCOROOTNext-HOS4.zip`) را از [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) دانلود یا مخزن را کلون کنید:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### ۲. اجرای نصب خودکار
گوشی را در حالت **Android (با ADB فعال و مجاز)** نگه دارید و اجرا کنید:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 اسکریپت `init_boot.img` را دانلود و پچ می‌کند، برای فلش به Fastboot می‌رود، به اندروید برمی‌گردد، برنامه‌های اضافی را پاک می‌کند، ماژول‌ها و تنظیمات را اعمال کرده و ریبوت نهایی را انجام می‌دهد. *(تا پایان کار کابل USB را جدا نکنید.)*

### ۳. گزینه‌های ضروری
| گزینه | عملکرد |
| :--- | :--- |
| *(بدون گزینه)* / `--auto` | راه‌اندازی خودکار کامل از Android (ADB): پچ/فلش `init_boot`، پاک‌سازی، ماژول‌ها، تنظیمات و ردیاب‌ها |
| `--check` | بررسی فقط خواندنی: مدل، HyperOS، روت (`ksud`) و SUSFS |
| `--flash` | بررسی codename و آنلاک در Fastboot و فلش `init_boot` |
| `--debloat` / `--debloat-restore` | حذف تبلیغات/MSA/برنامه‌های پیش‌فرض (یا بازگردانی برنامه‌های سیستمی) |
| `--settings` | اعمال مجدد تنظیمات ظاهری، لانچر، صفحه قفل، صدا و دکمه پاور |
| `--detectors` | اعمال مجدد Play Integrity (IB/PIF/TSOSS)، HMA، KSU و SUSFS |
| `--dry-run` | پیش‌نمایش بدون تغییر دستگاه *(گزینه‌های پیشرفته در `--help`)* |

---

## 🌍 ۲۰ زبان

مستندات کامل به **۲۰ زبان** موجود است (`en` به عنوان پیش‌فرض):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 حمایت از پروژه

**POCOROOTNext** حاصل ده‌ها ساعت تست کرنل/LKM و Play Integrity است — **۱۰۰٪ رایگان، متن‌باز و بدون تبلیغات**.

> 💭 *حتی یک حمایت کوچک انگیزه‌ای بزرگ برای پشتیبانی از مدل‌های بیشتر POCO و Xiaomi است.*

* 💳 **کارت بین‌المللی (Mastercard):** `5324 1030 0026 8490`
* 💳 **کارت روسی (МИР):** `2204 3206 8152 8073`
* 🌐 **صفحه حمایت:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **جزئیات کامل:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ پرسش‌های متداول

<details>
<summary><b>محافظت در برابر فلش دستگاه اشتباه چگونه کار می‌کند؟</b></summary>

پیش از فلش در Fastboot، `core/device_guard.py` مقادیر `product` و `unlocked` را و در ADB مقادیر `ro.product.device` و `ro.mi.os.version.incremental` را بررسی کرده و در صورت عدم تطابق متوقف می‌شود.
</details>

<details>
<summary><b>آیا پاک‌سازی به آپدیتر سیستم، تلفن یا Play Store آسیب می‌زند؟</b></summary>

خیر. `config/debloat.keep` از `com.xiaomi.discover`، تلفن، پیامک، گالری، دوربین، امنیت، `com.android.vending` و `com.google.android.gms` محافظت می‌کند و با `--debloat-restore` قابل بازگشت است.
</details>
