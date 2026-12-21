<div align="center">

# 🛡️ POCOROOTNext — Suite Automatica Root, Debloat & Play Integrity per POCO

**Strumento multipiattaforma (Windows · macOS · Linux) per root pulito KernelSU-Next + SUSFS, rimozione pubblicità, impostazioni e occultamento ai rilevatori su POCO e Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Leggi in un'altra lingua (20 lingue):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Italiano** · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Perché POCOROOTNext?

Configurare manualmente uno smartphone **POCO / Xiaomi HyperOS** appena flashato richiede ore: patchare `init_boot.img`, flashare lo slot A/B giusto, rimuovere il bloatware senza rompere l'updater di sistema e configurare Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** trasforma tutto in **un unico comando sicuro e automatico**:

* 🛡️ **Protezione Anti-Brick (Model Guard):** Prima di flashare, `device_guard.py` controlla `fastboot getvar product` e `adb getprop ro.product.device` (`HOS4` → `onyx`). Impossibile flashare il modello sbagliato.
* 💻 **Multipiattaforma:** Orchestratore in puro Python 3 (`core/pocoroot.py`) con `install.bat` (Windows) e `install.sh` (Linux / macOS).
* 🧹 **Solo l'Essenziale:** Mantiene il **100% delle app standard** (Updater, Pulizia, Telefono & Messaggi Xiaomi, Galleria, Fotocamera, Play Store) rimuovendo pubblicità, MSA, telemetria e giochi preinstallati sconosciuti (whitelist).
* 🧩 **Stack Completo di Moduli:** Installa e configura **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** e **POCOCNLauncher**.
* 🎨 **CLI Moderna + Look HOSF7:** Barre di avanzamento live, **sfondo Island**, **AOD/Schermata di blocco** (senza scorciatoia fotocamera), **Blur**, **griglia 4×6 con barra di ricerca compatta**, **schermo attivo via USB**, **nessun avviso volume** e **torcia/menu sul tasto Power**.
* ⚡ **Auto-Patch OTA Istantaneo:** `service.d/zz-ota-autopatch.sh` rileva il cambio SHA256 dello slot inattivo quando `update_engine_lazy` termina ed esegue `ksud boot-patch --ota --flash --allow-shell` prima del riavvio.

---

## 🔥 Prima vs. Dopo

| Funzione | Stock HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Occultamento Kernel** | ❌ Nessuno | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Rilevatori** | ❌ Fallisce con bootloader sbloccato | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Pubblicità & Bloatware** | 📢 MSA, telemetria, giochi | 🧹 **100% pulito (reversibile, app standard intatte)** |
| **Ottimizzazioni HyperOS** | ⚠️ Avvisi volume, fotocamera su blocco | ⚙️ **Auto-configurato (volume, ricerca compatta, USB, torcia)** |
| **Protezione Modello** | ❌ Rischio manuale | 🛡️ **Controllo rigoroso `codename` & OS in Fastboot & ADB** |
| **Sistemi Supportati** | Solo bash su Linux | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Profili Dispositivo & OS (`profiles/`)

Profili universali con download automatico di `init_boot.img` stock (8 MB) da GitHub Release `boots`:

| Profilo | Dispositivo | Codename | OS / Android | Root / KMI | Stato |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Pronto |
| `_template` | *Qualsiasi POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Modello |

---

## 📥 Avvio Rapido (Windows · macOS · Linux)

### ⚠️ Requisiti Obbligatori
1. **HyperOS pulito via Fastboot:** Flasha prima una ROM ufficiale pulita HyperOS via Fastboot per evitare conflitti con vecchi moduli.
2. **Bootloader sbloccato:** Il bootloader deve essere sbloccato.
3. **Avvia Android e attiva ADB (Debug USB):**
   * Completa velocemente la configurazione iniziale (puoi saltare Wi‑Fi e account).
   * Vai in **Impostazioni → Info sistema** e tocca 7 volte **Versione OS**.
   * Vai in **Impostazioni → Impostazioni aggiuntive → Opzioni sviluppatore → Debug USB**.
   * Collega via USB al PC e conferma **«Consenti sempre da questo computer»**.

### 1. Scarica ed Estrai
Scarica l'archivio (es. `POCOROOTNext-HOS4.zip`) da [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) o clona il repository:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Avvia l'Installazione Automatica
Tieni il telefono in **Android con ADB attivo e autorizzato**, quindi esegui:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Lo script scarica e patcha `init_boot.img`, riavvia in Fastboot per il flash, torna su Android, rimuove il bloatware, installa i moduli, applica le impostazioni e riavvia. *(Non scollegare il cavo USB fino al termine.)*

### 3. Flag Essenziali
| Flag | Cosa fa |
| :--- | :--- |
| *(nessun flag)* / `--auto` | Installazione automatica completa da Android (ADB): patch/flash `init_boot`, debloat, moduli, impostazioni e rilevatori |
| `--check` | Controllo in sola lettura: modello, HyperOS, root (`ksud`) e SUSFS |
| `--flash` | Verifica codename e sblocco in Fastboot e flasha `init_boot` |
| `--debloat` / `--debloat-restore` | Rimuove pubblicità/MSA/preload (o ripristina le app di sistema) |
| `--settings` | Riapplica impostazioni visive, launcher, blocco schermo, volume e tasto Power |
| `--detectors` | Riapplica Play Integrity (IB/PIF/TSOSS), HMA, KSU e SUSFS |
| `--dry-run` | Anteprima senza modificare il dispositivo *(vedi `--help` per flag avanzati)* |

---

## 🌍 20 Lingue

Documentazione disponibile in **20 lingue** (`en` predefinito):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Supporta il Progetto

Dietro **POCOROOTNext** ci sono decine di ore di test kernel/LKM e Play Integrity — **100% gratuito, open-source e senza pubblicità**.

> 💭 *Anche un piccolo contributo ci aiuta a supportare più dispositivi POCO e Xiaomi.*

* 💳 **Carta Internazionale (Mastercard):** `5324 1030 0026 8490`
* 💳 **Carta Russa (МИР):** `2204 3206 8152 8073`
* 🌐 **Pagina di Supporto:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Dettagli completi:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ FAQ & Dettagli Tecnici

<details>
<summary><b>Come funziona la protezione contro il flash errato?</b></summary>

Prima di flashare in Fastboot, `core/device_guard.py` controlla `product` e `unlocked`; in ADB controlla `ro.product.device` e `ro.mi.os.version.incremental`. In caso di mancata corrispondenza si ferma subito.
</details>

<details>
<summary><b>Il debloat danneggia Updater, Telefono o Play Store?</b></summary>

No. `config/debloat.keep` protegge `com.xiaomi.discover`, Telefono, Messaggi, Galleria, Fotocamera, Sicurezza, `com.android.vending` e `com.google.android.gms`. Tutto è reversibile con `--debloat-restore`.
</details>
