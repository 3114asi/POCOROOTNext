<div align="center">

# 🛡️ POCOROOTNext — POCO के लिए वन-क्लिक क्लीन Root, Debloat और Play Integrity सूट

**POCO और Xiaomi HyperOS डिवाइस के लिए क्रॉस-प्लेटफ़ॉर्म (Windows · macOS · Linux) KernelSU-Next + SUSFS रूट, विज्ञापन हटाने, सिस्टम ट्विक्स और डिटेक्टर हाइडिंग टूल।**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **अन्य भाषा में पढ़ें (20 भाषाएँ):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · **हिन्दी** · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ POCOROOTNext ही क्यों?

नए फ्लैश किए गए **POCO / Xiaomi HyperOS** फोन को मैन्युअल सेट करने में घंटों लगते हैं: `init_boot.img` पैच करना, सही A/B स्लॉट फ्लैश करना, सिस्टम अपडेटर को तोड़े बिना ब्लोटवेयर हटाना, और Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS सेट करना।

**POCOROOTNext** यह सब **एक सुरक्षित ऑटोमैटिक कमांड** से कर देता है:

* 🛡️ **एंटी-ब्रिक सुरक्षा (Model Guard):** फ्लैश करने से पहले `device_guard.py` `fastboot getvar product` और `adb getprop ro.product.device` (`HOS4` → `onyx`) जांचता है। गलत मॉडल फ्लैश करना **असंभव** है।
* 💻 **क्रॉस-प्लेटफ़ॉर्म:** शुद्ध Python 3 (`core/pocoroot.py`) के साथ `install.bat` (Windows) और `install.sh` (Linux / macOS)।
* 🧹 **केवल ज़रूरी ऐप्स:** **100% स्टैंडर्ड ऐप्स सुरक्षित** (अपडेटर, क्लीनर, Xiaomi डायलर/मैसेज, गैलरी, कैमरा, Play Store) और विज्ञापन, MSA व अनजान प्रीलोडेड गेम्स (वाइटलिस्ट) हटाता है।
* 🧩 **पूरा मॉड्यूल स्टैक:** **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** और **POCOCNLauncher** इंस्टॉल करता है।
* 🎨 **आधुनिक CLI + HOSF7 लुक:** लाइव प्रोग्रेस बार, **Island वॉलपेपर**, **AOD/लॉकस्क्रीन** (कैमरा शॉर्टकट के बिना), **Blur**, **कॉम्पैक्ट सर्च बार के साथ 4×6 लेआउट**, **USB पर स्क्रीन ऑन**, **बिना वॉल्यूम चेतावनी** और **पावर बटन टॉर्च/मेनू**।
* ⚡ **त्वरित OTA ऑटो-पैचर:** `service.d/zz-ota-autopatch.sh` `update_engine_lazy` पूरा होने पर इनएक्टिव स्लॉट के SHA256 बदलाव को पहचानकर रीबूट से पहले `ksud boot-patch --ota --flash --allow-shell` चला देता है।

---

## 🔥 पहले बनाम बाद में

| फ़ीचर | स्टॉक HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root और कर्नेल हाइडिंग** | ❌ नहीं | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity और डिटेक्टर्स** | ❌ अनलॉक बूटलोडर पर फेल | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **विज्ञापन और ब्लोटवेयर** | 📢 MSA, एनालिटिक्स, गेम्स | 🧹 **100% साफ (वापस लाया जा सकता है, मूल ऐप्स सुरक्षित)** |
| **HyperOS सेटिंग्स** | ⚠️ वॉल्यूम चेतावनी, लॉक कैमरा | ⚙️ **ऑटो-सेट (वॉल्यूम, कॉम्पैक्ट सर्च, USB, टॉर्च)** |
| **गलत डिवाइस सुरक्षा** | ❌ मैन्युअल जोखिम | 🛡️ **Fastboot और ADB में सख्त `codename` और OS जांच** |
| **PC OS सपोर्ट** | केवल Linux bash | 💻 **Windows (`install.bat`), macOS और Linux (`install.sh`)** |

---

## 📦 डिवाइस और OS प्रोफाइल (`profiles/`)

GitHub Release `boots` से 8 MB स्टॉक `init_boot.img` अपने-आप डाउनलोड करने वाले यूनिवर्सल प्रोफाइल:

| प्रोफाइल ID | डिवाइस | Codename | OS / Android | Root / KMI | स्थिति |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ तैयार |
| `_template` | *कोई भी POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 टेम्पलेट |

---

## 📥 क्विक स्टार्ट (Windows · macOS · Linux)

### ⚠️ शुरू करने से पहले (अनिवार्य)
1. **Fastboot से क्लीन HyperOS इंस्टॉल:** पहले Fastboot से साफ़ आधिकारिक HyperOS ROM फ्लैश करें ताकि पुराने रूट मॉड्यूल न रहें।
2. **अनलॉक्ड बूटलोडर:** डिवाइस का बूटलोडर अनलॉक होना चाहिए।
3. **Android बूट करें और ADB (USB Debugging) चालू करें:**
   * शुरुआती सेटअप जल्दी पूरा करें (Wi‑Fi और अकाउंट छोड़ सकते हैं)।
   * **Settings → About phone** में **OS version** पर 7 बार टैप करें।
   * **Settings → Additional settings → Developer options → USB debugging** चालू करें।
   * USB से जोड़ें और **"Always allow from this computer"** स्वीकार करें।

### 1. डाउनलोड और एक्सट्रैक्ट करें
[**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) से आर्काइव (`POCOROOTNext-HOS4.zip`) डाउनलोड करें या रेपो क्लोन करें:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. ऑटोमैटिक सेटअप चलाएँ
फोन को **Android (ADB चालू और अधिकृत)** में रखें और चलाएँ:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 स्क्रिप्ट `init_boot.img` डाउनलोड/पैच करेगी, Fastboot में फ्लैश करेगी, Android में लौटकर ब्लोटवेयर हटाएगी, मॉड्यूल व सेटिंग्स लगाकर रीबूट करेगी। *(पूरा होने तक USB केबल न हटाएँ।)*

### 3. मुख्य फ्लैग्स
| फ्लैग | कार्य |
| :--- | :--- |
| *(बिना फ्लैग)* / `--auto` | Android (ADB) से पूरा ऑटोमैटिक सेटअप: `init_boot` पैच/फ्लैश, debloat, मॉड्यूल, सेटिंग्स और डिटेक्टर्स |
| `--check` | केवल पढ़ने योग्य जांच: मॉडल, HyperOS, root (`ksud`) और SUSFS |
| `--flash` | Fastboot में codename और अनलॉक जांचकर `init_boot` फ्लैश करें |
| `--debloat` / `--debloat-restore` | विज्ञापन/MSA/प्रीलोड हटाएँ (या हटाए गए सिस्टम ऐप्स वापस लाएँ) |
| `--settings` | विज़ुअल, लॉन्चर, लॉकस्क्रीन, वॉल्यूम और पावर बटन सेटिंग्स फिर से लगाएँ |
| `--detectors` | Play Integrity (IB/PIF/TSOSS), HMA, KSU और SUSFS नियम फिर से लगाएँ |
| `--dry-run` | डिवाइस बदले बिना प्रीव्यू *(अधिक विकल्पों के लिए `--help` देखें)* |

---

## 🌍 20 भाषाएँ

दस्तावेज़ **20 भाषाओं** में उपलब्ध हैं (डिफ़ॉल्ट `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 प्रोजेक्ट का समर्थन करें

**POCOROOTNext** के पीछे दर्जनों घंटों की कर्नेल/LKM और Play Integrity टेस्टिंग है — **100% मुफ़्त, ओपन-सोर्स और विज्ञापन-रहित**।

> 💭 *छोटा सा सहयोग भी हमें और अधिक POCO और Xiaomi डिवाइस जोड़ने के लिए प्रेरित करता है।*

* 💳 **अंतर्राष्ट्रीय कार्ड (Mastercard):** `5324 1030 0026 8490`
* 💳 **रूसी कार्ड (МИР):** `2204 3206 8152 8073`
* 🌐 **सपोर्ट पेज:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **पूरा विवरण:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ सामान्य प्रश्न

<details>
<summary><b>गलत डिवाइस फ्लैश सुरक्षा कैसे काम करती है?</b></summary>

फ्लैश करने से पहले `core/device_guard.py` Fastboot में `product`/`unlocked` और ADB में `ro.product.device`/`ro.mi.os.version.incremental` जांचता है। मेल न खाने पर तुरंत रुक जाता है।
</details>

<details>
<summary><b>क्या debloat से सिस्टम अपडेटर, डायलर या Play Store टूटेंगे?</b></summary>

नहीं। `config/debloat.keep` `com.xiaomi.discover`, डायलर, मैसेज, गैलरी, कैमरा, सिक्योरिटी, `com.android.vending` और `com.google.android.gms` को सुरक्षित रखता है। `--debloat-restore` से सब वापस आ सकता है।
</details>
