<div align="center">

# 🛡️ POCOROOTNext — حزمة Root وDebloat وPlay Integrity التلقائية لأجهزة POCO

**أداة متعددة المنصات (Windows · macOS · Linux) لتثبيت Root نظيف عبر KernelSU-Next + SUSFS وإزالة الإعلانات وضبط النظام والإخفاء عن أدوات الكشف لأجهزة POCO وXiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **اقرأ بلغة أخرى (20 لغة):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · **العربية** · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ لماذا POCOROOTNext؟

إعداد هاتف **POCO / Xiaomi HyperOS** بعد التفليش النظيف يدوياً يستغرق ساعات: تعديل `init_boot.img`، تفليش فتحة A/B الصحيحة، إزالة الإعلانات دون تعطيل محدّث النظام، وضبط Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** يختصر كل ذلك في **أمر تلقائي واحد وآمن**:

* 🛡️ **حماية من الأعطال (Model Guard):** قبل أي تفليش يتحقق `device_guard.py` من `fastboot getvar product` و`adb getprop ro.product.device` (`HOS4` → `onyx`). تفليش جهاز خاطئ **مستحيل**.
* 💻 **متعدد المنصات:** مكتوب بـ Python 3 قياسي (`core/pocoroot.py`) مع `install.bat` (Windows) و`install.sh` (Linux / macOS).
* 🧹 **الأساسيات فقط:** يحافظ على **100% من تطبيقات النظام القياسية** (المحدّث، المنظف، هاتف ورسائل Xiaomi، المعرض، الكاميرا، Play Store) ويزيل الإعلانات وMSA والألعاب المثبتة مسبقاً عبر القائمة البيضاء.
* 🧩 **حزمة وحدات كاملة:** يثبّت ويضبط **KernelSU-Next (uapi 6)** و**SUSFS 2.3.0** و**Hybrid-Mount** و**Zygisk-Next** و**Vector** و**HMA-OSS** و**Integrity-Box** و**Keybox AutoPilot** و**iOS Font** و**POCOCNLauncher**.
* 🎨 **واجهة CLI حديثة + مظهر HOSF7:** أشرطة تقدم مباشرة، **خلفية Island**، **AOD/شاشة القفل** (بدون أيقونة الكاميرا)، **Blur**، **شبكة 4×6 مع شريط بحث مضغوط**، **بقاء الشاشة نشطة عبر USB**، **بدون تحذير الصوت العالي**، و**كشاف/قائمة زر الطاقة**.
* ⚡ **تعديل OTA تلقائي فوري:** يراقب `service.d/zz-ota-autopatch.sh` تغير SHA256 للفتحة غير النشطة بعد انتهاء `update_engine_lazy` وينفذ `ksud boot-patch --ota --flash --allow-shell` قبل إعادة التشغيل.

---

## 🔥 قبل vs. بعد

| الميزة | HyperOS الرسمي Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root وإخفاء النواة** | ❌ لا يوجد | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity والكواشف** | ❌ يفشل عند فتح البوتلودر | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **الإعلانات والتطبيقات الزائدة** | 📢 MSA، تحليلات، ألعاب | 🧹 **نظيف 100% (قابل للاسترجاع، التطبيقات الأساسية سليمة)** |
| **إعدادات HyperOS** | ⚠️ تحذير الصوت، كاميرا القفل | ⚙️ **تلقائي (الصوت، بحث مضغوط، USB، الكشاف)** |
| **حماية الطراز الخاطئ** | ❌ مخاطرة يدوية | 🛡️ **تحقق صارم من `codename` والنظام في Fastboot وADB** |
| **أنظمة الكمبيوتر** | سكربتات bash لـ Linux فقط | 💻 **Windows (`install.bat`) وmacOS وLinux (`install.sh`)** |

---

## 📦 ملفات الأجهزة والنظام (`profiles/`)

ملفات شاملة تحمل تلقائياً `init_boot.img` الأصلي (8 MB) من GitHub Release `boots`:

| المعرّف | الجهاز | Codename | النظام / Android | Root / KMI | الحالة |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ جاهز |
| `_template` | *أي جهاز POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 قالب |

---

## 📥 البدء السريع (Windows · macOS · Linux)

### ⚠️ متطلبات إلزامية قبل البدء
1. **تثبيت HyperOS نظيف عبر Fastboot:** فلّش روم HyperOS رسمي نظيف عبر Fastboot أولاً لتجنب تعارض الوحدات القديمة.
2. **بوتلودر مفتوح (Unlocked):** يجب أن يكون البوتلودر مفتوحاً.
3. **تشغيل Android وتفعيل ADB (تصحيح أخطاء USB):**
   * تجاوز الإعداد الأولي سريعاً (يمكن تخطي Wi‑Fi والحسابات).
   * افتح **الإعدادات → حول الهاتف** واضغط 7 مرات على **إصدار OS**.
   * افتح **الإعدادات → الإعدادات الإضافية → خيارات المطور → تصحيح أخطاء USB**.
   * وصّل كابل USB واضغط **«السماح دائماً من هذا الكمبيوتر»**.

### 1. التنزيل وفك الضغط
نزّل الأرشيف (مثل `POCOROOTNext-HOS4.zip`) من [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) أو انسخ المستودع:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. تشغيل التثبيت التلقائي
أبقِ الهاتف في وضع **Android (مع تفعيل وتفويض ADB)** ثم شغّل:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 سيقوم السكربت بتنزيل وتعديل `init_boot.img` وإعادة التشغيل إلى Fastboot للتفليش ثم العودة إلى Android وتنظيف البرامج الزائدة وتثبيت الوحدات وتطبيق الإعدادات ثم إعادة التشغيل. *(لا تفصل كابل USB حتى الانتهاء.)*

### 3. الخيارات الأساسية
| الخيار | الوظيفة |
| :--- | :--- |
| *(بدون خيارات)* / `--auto` | إعداد تلقائي كامل من Android (ADB): تعديل/تفليش `init_boot`، التنظيف، الوحدات، الإعدادات والإخفاء |
| `--check` | فحص للقراءة فقط: الطراز، HyperOS، الروت (`ksud`) وSUSFS |
| `--flash` | التحقق من الطراز والفتح في Fastboot وتفليش `init_boot` |
| `--debloat` / `--debloat-restore` | إزالة الإعلانات/MSA/التطبيقات المسبقة (أو استعادة تطبيقات النظام) |
| `--settings` | إعادة تطبيق المظهر، المشغل، شاشة القفل، الصوت وزر الطاقة |
| `--detectors` | إعادة تطبيق Play Integrity (IB/PIF/TSOSS) وHMA وKSU وSUSFS |
| `--dry-run` | معاينة دون تعديل الجهاز *(راجع `--help` للخيارات المتقدمة)* |

---

## 🌍 20 لغة

التوثيق متاح بـ **20 لغة** (`en` كافتراضي):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 دعم المشروع

**POCOROOTNext** ثمرة عشرات الساعات من اختبار النواة وPlay Integrity — **مجاني 100% ومفتوح المصدر وبدون إعلانات**.

> 💭 *أي مساهمة بسيطة تشجعنا على دعم المزيد من أجهزة POCO وXiaomi.*

* 💳 **بطاقة دولية (Mastercard):** `5324 1030 0026 8490`
* 💳 **بطاقة روسية (МИР):** `2204 3206 8152 8073`
* 🌐 **صفحة الدعم:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **التفاصيل الكاملة:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ الأسئلة الشائعة

<details>
<summary><b>كيف تعمل الحماية ضد تفليش طراز خاطئ؟</b></summary>

قبل التفليش في Fastboot يتحقق `core/device_guard.py` من `product` و`unlocked`، وفي ADB يتحقق من `ro.product.device` و`ro.mi.os.version.incremental`، ويتوقف فوراً عند عدم التطابق.
</details>

<details>
<summary><b>هل يعطل التنظيف محدّث النظام أو الهاتف أو Play Store؟</b></summary>

لا. يحمي `config/debloat.keep` كلا من `com.xiaomi.discover` والهاتف والرسائل والمعرض والكاميرا والأمان و`com.android.vending` و`com.google.android.gms`، ويمكن استرجاع كل شيء عبر `--debloat-restore`.
</details>
