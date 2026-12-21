<div align="center">

# 🛡️ POCOROOTNext — Automatyczny Root, Debloat i Play Integrity dla POCO

**Wieloplatformowe narzędzie (Windows · macOS · Linux) do czystego roota KernelSU-Next + SUSFS, usuwania reklam, konfiguracji i ukrywania przed detektorami na POCO oraz Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Czytaj w innym języku (20 języków):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · **Polski** · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Dlaczego POCOROOTNext?

Ręczna konfiguracja świeżo wgranego **POCO / Xiaomi HyperOS** zajmuje godziny: patchowanie `init_boot.img`, flashowanie właściwego slotu A/B, czyszczenie zbędnych aplikacji bez psucia aktualizacji systemowych oraz strojenie Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** zamienia to w **jedno bezpieczne, automatyczne polecenie**:

* 🛡️ **Ochrona Anti-Brick (Model Guard):** Przed każdym flashem `device_guard.py` sprawdza `fastboot getvar product` i `adb getprop ro.product.device` (`HOS4` → `onyx`). Wgranie obrazu z innego modelu jest **niemożliwe**.
* 💻 **Wieloplatformowy:** Czysty Python 3 (`core/pocoroot.py`) ze skryptami `install.bat` (Windows) oraz `install.sh` (Linux / macOS).
* 🧹 **Tylko Podstawa:** Zachowuje **100% standardowych aplikacji** (Aktualizator, Sprzątacz, Telefon i Wiadomości Xiaomi, Galeria, Aparat, Play Store), usuwając reklamy, MSA, analitykę i nieznane gry preload (biała lista).
* 🧩 **Pełny Zestaw Modułów:** Instaluje i konfiguruje **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** oraz **POCOCNLauncher**.
* 🎨 **Nowoczesne CLI + Wygląd HOSF7:** Kolorowe paski postępu, **tapeta Island**, **AOD/ekran blokady** (bez ikony aparatu), **Blur**, **siatka 4×6 z kompaktowym paskiem wyszukiwania**, **ekran aktywny po USB**, **brak ostrzeżeń głośności** i **latarka/menu pod przyciskiem zasilania**.
* ⚡ **Natychmiastowy Auto-Patch OTA:** `service.d/zz-ota-autopatch.sh` wykrywa zmianę SHA256 nieaktywnego slotu po zakończeniu `update_engine_lazy` i patchuje go przez `ksud boot-patch --ota --flash --allow-shell` przed restartem.

---

## 🔥 Przed vs. Po

| Funkcja | Stock HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root i Ukrywanie w Jądrze** | ❌ Brak | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity i Detektory** | ❌ Błąd po odblokowaniu | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Reklamy i Bloatware** | 📢 MSA, analityka, gry | 🧹 **100% wyczyszczone (odwracalne, standardowe apki całe)** |
| **Ustawienia HyperOS** | ⚠️ Ostrzeżenia głośności, aparat na blokadzie | ⚙️ **Automatyczne (głośność, wyszukiwarka, USB, latarka)** |
| **Ochrona Modelu** | ❌ Ryzyko ręczne | 🛡️ **Ścisła kontrola `codename` i OS w Fastboot i ADB** |
| **Systemy Operacyjne** | Tylko bash na Linuksie | 💻 **Windows (`install.bat`), macOS i Linux (`install.sh`)** |

---

## 📦 Profile Urządzeń i OS (`profiles/`)

Uniwersalne profile z automatycznym pobieraniem 8 MB stockowego `init_boot.img` z GitHub Release `boots`:

| ID Profilu | Urządzenie | Codename | OS / Android | Root / KMI | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Gotowy |
| `_template` | *Dowolne POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Szablon |

---

## 📥 Szybki Start (Windows · macOS · Linux)

### ⚠️ Wymagania Wstępne (Obowiązkowe)
1. **Czysta instalacja HyperOS przez Fastboot:** Najpierw wgraj czysty oficjalny ROM HyperOS przez Fastboot (bez starych modułów root).
2. **Odblokowany Bootloader:** Bootloader urządzenia musi być odblokowany.
3. **Uruchom Androida i włącz ADB (Debugowanie USB):**
   * Szybko przejdź wstępną konfigurację (możesz pominąć Wi‑Fi i konta).
   * Otwórz **Ustawienia → O telefonie** i kliknij 7× **Wersja systemu**.
   * Otwórz **Ustawienia → Dodatkowe ustawienia → Opcje programisty → Debugowanie USB**.
   * Podłącz kabel USB do PC i zatwierdź **„Zawsze zezwalaj z tego komputera”**.

### 1. Pobierz i Rozpakuj
Pobierz archiwum (np. `POCOROOTNext-HOS4.zip`) z [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) lub sklonuj repozytorium:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Uruchom Automatyczną Instalację
Zostaw telefon w **Androidzie z włączonym i autoryzowanym ADB**, a następnie uruchom:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Skrypt pobierze i spatchuje `init_boot.img`, zrestartuje do Fastboot, wgra obraz, wróci do Androida, usunie bloatware, zainstaluje moduły, zastosuje ustawienia i zrestartuje na koniec. *(Nie odłączaj kabla USB przed zakończeniem.)*

### 3. Najważniejsze Flagi
| Flaga | Działanie |
| :--- | :--- |
| *(brak flag)* / `--auto` | Pełna automatyczna instalacja z Androida (ADB): patch/flash `init_boot`, debloat, moduły, ustawienia i detektory |
| `--check` | Sprawdzenie tylko do odczytu: model, HyperOS, root (`ksud`) i SUSFS |
| `--flash` | Sprawdzenie codename i odblokowania w Fastboot oraz flash `init_boot` |
| `--debloat` / `--debloat-restore` | Usunięcie reklam/MSA/preload (lub przywrócenie aplikacji systemowych) |
| `--settings` | Ponowne zastosowanie ustawień wyglądu, launchera, ekranu blokady, głośności i zasilania |
| `--detectors` | Ponowne zastosowanie Play Integrity (IB/PIF/TSOSS), HMA, funkcji KSU i SUSFS |
| `--dry-run` | Podgląd działań bez zmian na urządzeniu *(zaawansowane opcje w `--help`)* |

---

## 🌍 20 Języków

Dokumentacja dostępna w **20 językach** (`en` jako zapasowy):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Wesprzyj Projekt

**POCOROOTNext** to dziesiątki godzin testów jądra/LKM i Play Integrity — **100% za darmo, open-source i bez reklam**.

> 💭 *Nawet drobne wsparcie motywuje nas do dodawania kolejnych modeli POCO i Xiaomi.*

* 💳 **Karta Międzynarodowa (Mastercard):** `5324 1030 0026 8490`
* 💳 **Karta Rosyjska (МИР):** `2204 3206 8152 8073`
* 🌐 **Strona Wsparcia:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Pełne dane:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ FAQ i Szczegóły

<details>
<summary><b>Jak działa ochrona przed wgraniem złego modelu?</b></summary>

Przed flashem w Fastboot `core/device_guard.py` sprawdza `product` i `unlocked`, a w ADB `ro.product.device` i `ro.mi.os.version.incremental`. W razie niezgodności natychmiast przerywa.
</details>

<details>
<summary><b>Czy debloat zepsuje Aktualizator systemu, Telefon lub Play Store?</b></summary>

Nie. `config/debloat.keep` chroni `com.xiaomi.discover`, Telefon, Wiadomości, Galerię, Aparat, Bezpieczeństwo, `com.android.vending` i `com.google.android.gms`. Wszystko można cofnąć przez `--debloat-restore`.
</details>
