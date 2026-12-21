<div align="center">

# 🛡️ POCOROOTNext — POCO İçin Tek Tıkla Temiz Root, Debloat ve Play Integrity Paketi

**POCO ve Xiaomi HyperOS cihazlar için çoklu platform (Windows · macOS · Linux) KernelSU-Next + SUSFS root, reklam temizleme, ayar optimizasyonu ve dedektör gizleme aracı.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Diğer dillerde oku (20 dil):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · **Türkçe** · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Neden POCOROOTNext?

Yeni kurulan bir **POCO / Xiaomi HyperOS** telefonu elle ayarlamak saatler sürer: `init_boot.img` yamalama, doğru A/B slotunu flaşlama, sistem güncelleyiciyi bozmadan reklamları temizleme ve Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS ayarları.

**POCOROOTNext** tüm kurulumu **tek bir güvenli otomatik komuta** indirger:

* 🛡️ **Anti-Brick Model Koruması:** Flaşlamadan önce `device_guard.py` `fastboot getvar product` ve `adb getprop ro.product.device` değerlerini kontrol eder (`HOS4` → `onyx`). Yanlış cihazı flaşlamak **imkansızdır**.
* 💻 **Tam Çapraz Platform:** Saf Python 3 (`core/pocoroot.py`) ile `install.bat` (Windows) ve `install.sh` (Linux / macOS).
* 🧹 **Sadece Temel Uygulamalar:** **Standart Xiaomi/Google uygulamalarını %100 korur** (Güncelleyici, Temizleyici, Xiaomi Arama/Mesajlar, Galeri, Kamera, Play Store); reklamları, MSA'yı ve bilinmeyen ön yüklü oyunları beyaz liste ile siler.
* 🧩 **Tam Modül ve Gizleme Yığını:** **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** ve **POCOCNLauncher** kurar ve ayarlar.
* 🎨 **Modern CLI + HOSF7 Görünümü:** Canlı indirme çubukları, **Island duvar kağıdı**, **AOD/Kilit ekranı** (kamera kısayolu olmadan), **Blur**, **4×6 masaüstü ve kompakt arama çubuğu**, **USB'de ekran açık**, **yüksek ses uyarısı yok** ve **güç tuşu el feneri/menüsü**.
* ⚡ **Anında OTA Otomatik Yamalayıcı:** `service.d/zz-ota-autopatch.sh`, `update_engine_lazy` bittiğinde pasif slot SHA256 değişimini algılar ve yeniden başlatmadan önce `ksud boot-patch --ota --flash --allow-shell` uygular.

---

## 🔥 Önce vs. Sonra

| Özellik | Stock HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Çekirdek Gizleme** | ❌ Yok | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Dedektörler** | ❌ Açık bootloader'da başarısız | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Sistem Reklamları & Bloatware** | 📢 MSA, analiz, oyunlar | 🧹 **%100 Temiz (Geri alınabilir, sistem uygulamaları sağlam)** |
| **HyperOS Ayarları** | ⚠️ Ses uyarısı, kilit kamerası | ⚙️ **Otomatik (ses, kompakt arama, USB ekran, el feneri)** |
| **Yanlış Cihaz Koruması** | ❌ Elle risk | 🛡️ **Fastboot ve ADB'de sıkı `codename` & OS kontrolü** |
| **Bilgisayar Desteği** | Sadece Linux bash | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Cihaz & OS Profilleri (`profiles/`)

GitHub Release `boots` üzerinden 8 MB stok `init_boot.img` otomatik indiren evrensel profiller:

| Profil ID | Cihaz | Codename | OS / Android | Root / KMI | Durum |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Hazır |
| `_template` | *Herhangi bir POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Şablon |

---

## 📥 Hızlı Başlangıç (Windows · macOS · Linux)

### ⚠️ Başlamadan Önce (Zorunlu)
1. **Fastboot ile temiz HyperOS kurulumu:** Önce Fastboot üzerinden temiz bir resmi HyperOS ROM flaşlayın.
2. **Kilidi Açılmış Bootloader:** Cihazın bootloader kilidi açık olmalıdır.
3. **Android'i açın ve ADB'yi (USB Hata Ayıklama) etkinleştirin:**
   * İlk kurulumu hızlıca geçin (Wi‑Fi ve hesapları atlayabilirsiniz).
   * **Ayarlar → Telefon hakkında → OS sürümü** üzerine 7 kez dokunun.
   * **Ayarlar → Ek ayarlar → Geliştirici seçenekleri → USB hata ayıklama**'yı açın.
   * USB kablosunu bağlayın ve ekranda **"Bu bilgisayardan her zaman izin ver"** seçeneğini onaylayın.

### 1. İndir ve Çıkar
[**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) sayfasından arşivi (`POCOROOTNext-HOS4.zip`) indirin veya depoyu klonlayın:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Otomatik Kurulumu Başlat
Telefonu **Android modunda (ADB açık ve onaylı)** tutun ve çalıştırın:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Betik `init_boot.img` indirip yamalar, Fastboot'a alıp flaşlar, Android'e döner, gereksizleri siler, modülleri ve ayarları uygular ve yeniden başlatır. *(Bitene kadar USB kablosunu çıkarmayın.)*

### 3. Temel Bayraklar
| Bayrak | Açıklama |
| :--- | :--- |
| *(bayraksız)* / `--auto` | Android (ADB) üzerinden tam otomatik kurulum: `init_boot` yama/flaş, debloat, modüller, ayarlar ve dedektörler |
| `--check` | Salt okunur kontrol: model, HyperOS, root (`ksud`) ve SUSFS |
| `--flash` | Fastboot'ta codename ve kilit kontrolü yapıp `init_boot` flaşlar |
| `--debloat` / `--debloat-restore` | Reklamları/MSA'yı/ön yüklüleri kaldırır (veya geri yükler) |
| `--settings` | Görsel, başlatıcı, kilit ekranı, ses ve güç tuşu ayarlarını yeniden uygular |
| `--detectors` | Play Integrity (IB/PIF/TSOSS), HMA, KSU ve SUSFS kurallarını yeniden uygular |
| `--dry-run` | Cihazı değiştirmeden önizleme *(gelişmiş bayraklar için `--help`)* |

---

## 🌍 20 Dil

Tüm dokümantasyon **20 dilde** mevcuttur (`en` yedek):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Projeyi Destekle

**POCOROOTNext**, onlarca saatlik çekirdek/LKM ve Play Integrity testlerinin ürünüdür — **%100 ücretsiz, açık kaynak ve reklamsız**.

> 💭 *Küçük bir destek bile daha fazla POCO ve Xiaomi cihazı eklememiz için büyük motivasyondur.*

* 💳 **Uluslararası Kart (Mastercard):** `5324 1030 0026 8490`
* 💳 **Rus Kartı (МИР):** `2204 3206 8152 8073`
* 🌐 **Destek Sayfası:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Tam detaylar:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ SSS & Teknik Detaylar

<details>
<summary><b>Yanlış cihaz flaşlama koruması nasıl çalışır?</b></summary>

Flaşlamadan önce `core/device_guard.py` Fastboot'ta `product` ve `unlocked`, ADB'de `ro.product.device` ve `ro.mi.os.version.incremental` değerlerini doğrular. Uyuşmazsa işlemi durdurur.
</details>

<details>
<summary><b>Debloat Sistem Güncelleyiciyi, Telefonu veya Play Store'u bozar mı?</b></summary>

Hayır. `config/debloat.keep` `com.xiaomi.discover`, Telefon, Mesajlar, Galeri, Kamera, Güvenlik, `com.android.vending` ve `com.google.android.gms` paketlerini korur. `--debloat-restore` ile geri alınabilir.
</details>
