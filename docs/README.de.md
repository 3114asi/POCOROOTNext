<div align="center">

# 🛡️ POCOROOTNext — Ein-Klick Root, Debloat & Play Integrity Suite

**Plattformübergreifendes Tool (Windows · macOS · Linux) für sauberen Root mit KernelSU-Next + SUSFS, Werbe-Entfernung, System-Tweaks und Detektor-Schutz für POCO & Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **In anderer Sprache lesen (20 Sprachen):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · **Deutsch** · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Warum POCOROOTNext?

Ein frisch geflashtes **POCO / Xiaomi HyperOS** manuell einzurichten dauert Stunden und ist fehleranfällig: `init_boot.img` patchen, richtigen A/B-Slot flashen, Bloatware entfernen ohne den System-Updater zu beschädigen und Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS abstimmen.

**POCOROOTNext** erledigt alles mit **einem sicheren automatischen Befehl**:

* 🛡️ **Anti-Brick-Schutz (Model Guard):** Vor jedem Flash prüft `device_guard.py` `fastboot getvar product` und `adb getprop ro.product.device` (`HOS4` → `onyx`). Das Flashen eines falschen Geräts ist **unmöglich**.
* 💻 **Echt plattformübergreifend:** Reines Python 3 (`core/pocoroot.py`) mit `install.bat` (Windows) und `install.sh` (Linux / macOS).
* 🧹 **Nur das Nötigste:** Behält **100 % der Standard-Apps** (Updater, Cleaner, Xiaomi-Telefon & -Nachrichten, Galerie, Kamera, Play Store) und entfernt Werbung, MSA, Telemetrie sowie unbekannte vorinstallierte Spiele (Whitelist-Filter).
* 🧩 **Kompletter Modul-Stack:** Installiert und konfiguriert **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** und **POCOCNLauncher**.
* 🎨 **Moderne CLI + HOSF7-Optik:** Farbige Fortschrittsbalken, **Island-Wallpaper**, **AOD/Sperrbildschirm** (ohne Kamera-Icon), **Blur**, **4×6-Launcher mit kompakter Suchleiste**, **USB-Wachbleiben**, **ohne Lautstärke-Warnung** und **Power-Button-Menü & Taschenlampe**.
* ⚡ **Sofortiger OTA-Auto-Patcher:** `service.d/zz-ota-autopatch.sh` erkennt SHA256-Änderungen am inaktiven Slot nach Abschluss von `update_engine_lazy` und patcht vor dem Neustart automatisch per `ksud boot-patch --ota --flash --allow-shell`.

---

## 🔥 Vorher vs. Nachher

| Funktion | Stock HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Kernel-Versteck** | ❌ Keines | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Detektoren** | ❌ Schlägt bei offenem Bootloader fehl | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Systemwerbung & Bloatware** | 📢 MSA, Analyse, Spiele | 🧹 **100 % bereinigt (umkehrbar, Standard-Apps bleiben)** |
| **HyperOS-Anpassungen** | ⚠️ Lautstärke-Warnung, Sperr-Kamera | ⚙️ **Automatisch optimiert (Lautstärke, Suche, USB, Taschenlampe)** |
| **Falsch-Flash-Schutz** | ❌ Manuelles Risiko | 🛡️ **Strenge `codename`- & OS-Prüfung in Fastboot & ADB** |
| **Desktop-Unterstützung** | Nur Linux-Bash | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Geräte- & OS-Profile (`profiles/`)

Universelle Profile mit automatischem Download des 8-MB-Stock-`init_boot.img` aus GitHub Release `boots`:

| Profil-ID | Gerät | Codename | OS / Android | Root / KMI | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Bereit |
| `_template` | *Beliebiges POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Vorlage |

---

## 📥 Schnellstart (Windows · macOS · Linux)

### ⚠️ Voraussetzungen (Erforderlich)
1. **Sauberes HyperOS per Fastboot:** Flashe zuerst eine saubere offizielle HyperOS-Fastboot-ROM, damit keine alten Root-Module stören.
2. **Entsperrter Bootloader:** Der Bootloader muss entsperrt sein.
3. **In Android starten & ADB (USB-Debugging) aktivieren:**
   * Ersteinrichtung kurz abschließen (WLAN & Konten können übersprungen werden).
   * **Einstellungen → Über das Telefon** öffnen und 7× auf **OS-Version** tippen.
   * **Einstellungen → Weitere Einstellungen → Entwickleroptionen → USB-Debugging** aktivieren.
   * Per USB verbinden und **„Von diesem Computer immer zulassen“** bestätigen.

### 1. Herunterladen & Entpacken
Lade das Archiv (z. B. `POCOROOTNext-HOS4.zip`) aus den [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) herunter oder klone das Repository:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Automatische Einrichtung starten
Lass das Smartphone im normalen **Android-Modus mit aktivem ADB** verbunden und starte:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Das Skript lädt und patcht `init_boot.img`, startet zum Flashen in Fastboot neu, kehrt zu Android zurück, entfernt Bloatware, installiert Module, setzt alle Einstellungen und startet abschließend neu. *(USB-Kabel bis zum Ende nicht trennen.)*

### 3. Wichtige Flags
| Flag | Funktion |
| :--- | :--- |
| *(ohne Flags)* / `--auto` | Komplette automatische Einrichtung ab Android (ADB): `init_boot` patchen/flashen, Debloat, Module, Einstellungen & Detektoren |
| `--check` | Nur-Lese-Prüfung: Modell, HyperOS, Root (`ksud`) & SUSFS |
| `--flash` | Codename & Entsperrung in Fastboot prüfen und `init_boot` flashen |
| `--debloat` / `--debloat-restore` | Werbung/MSA/Preload entfernen (oder System-Apps wiederherstellen) |
| `--settings` | Optik, Launcher, Sperrbildschirm, Lautstärke & Power-Button erneut anwenden |
| `--detectors` | Play Integrity (IB/PIF/TSOSS), HMA, KSU-Features & SUSFS erneut anwenden |
| `--dry-run` | Vorschau ohne Änderungen am Gerät *(weitere Optionen unter `--help`)* |

---

## 🌍 20 Sprachen

Die Dokumentation ist in **20 Sprachen** verfügbar (`en` als Fallback):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Projekt unterstützen

Hinter **POCOROOTNext** stecken dutzende Stunden Kernel-/LKM-Tests, Play-Integrity-Debugging und plattformübergreifende Entwicklung — **100 % kostenlos, Open Source & werbefrei**.

> 💭 *Jede kleine Unterstützung motiviert uns, noch mehr POCO- und Xiaomi-Geräte zu pflegen.*

* 💳 **Internationale Karte (Mastercard):** `5324 1030 0026 8490`
* 💳 **Russische Karte (МИР):** `2204 3206 8152 8073`
* 🌐 **Unterstützungsseite:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Alle Details:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ FAQ & Technik

<details>
<summary><b>Wie funktioniert der Schutz vor falschem Flashen?</b></summary>

Vor dem Flashen prüft `core/device_guard.py` in Fastboot `product` und `unlocked`, in ADB `ro.product.device` und `ro.mi.os.version.incremental`. Bei Abweichung bricht das Skript sofort ab.
</details>

<details>
<summary><b>Zerstört Debloat den System-Updater, Telefon oder Play Store?</b></summary>

Nein. `config/debloat.keep` schützt `com.xiaomi.discover`, Telefon, Nachrichten, Galerie, Kamera, Sicherheit, `com.android.vending` und `com.google.android.gms`. Alles ist mit `--debloat-restore` umkehrbar.
</details>
