<div align="center">

# 🛡️ POCOROOTNext — Suite Automatique Root, Debloat & Play Integrity pour POCO

**Outil multiplateforme (Windows · macOS · Linux) pour root propre KernelSU-Next + SUSFS, suppression des publicités, réglages système et masquage des détecteurs sur POCO et Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Lire dans une autre langue (20 langues) :**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · **Français** · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Pourquoi POCOROOTNext ?

Configurer manuellement un **POCO / Xiaomi HyperOS** fraîchement flashé prend des heures : patcher `init_boot.img`, flasher le bon slot A/B, nettoyer les bloatwares sans casser le mise à jour système et régler Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** transforme tout en **une seule commande sûre et automatique** :

* 🛡️ **Protection Anti-Brick (Model Guard) :** Avant toute écriture, `device_guard.py` vérifie `fastboot getvar product` et `adb getprop ro.product.device` (`HOS4` → `onyx`). Flasher un mauvais modèle est **impossible**.
* 💻 **Multiplateforme :** Orchestrateur Python 3 pur (`core/pocoroot.py`) avec `install.bat` (Windows) et `install.sh` (Linux / macOS).
* 🧹 **Base Minimale Uniquement :** Conserve **100 % des apps standard** (Mises à jour, Nettoyeur, Téléphone & Messages Xiaomi, Galerie, Appareil photo, Play Store) et supprime pubs, MSA, télémétrie et jeux préinstallés inconnus (liste blanche).
* 🧩 **Stack Complet de Modules :** Installe et configure **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** et **POCOCNLauncher**.
* 🎨 **CLI Moderne + Visuel HOSF7 :** Barres de progression en direct, **fond d'écran Island**, **AOD/Écran de verrouillage** (sans raccourci caméra), **Blur**, **grille 4×6 avec barre de recherche compacte**, **écran actif sur USB**, **sans alerte de volume** et **torche/menu sur bouton Power**.
* ⚡ **Auto-Patch OTA Instantané :** `service.d/zz-ota-autopatch.sh` détecte le changement SHA256 du slot inactif après `update_engine_lazy` et patche via `ksud boot-patch --ota --flash --allow-shell` avant le redémarrage.

---

## 🔥 Avant vs. Après

| Fonctionnalité | HyperOS Stock Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root & Masquage Kernel** | ❌ Aucun | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity & Détecteurs** | ❌ Échoue si déverrouillé | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Pubs & Bloatwares** | 📢 MSA, analytique, jeux | 🧹 **100 % nettoyé (réversible, apps standard intactes)** |
| **Réglages HyperOS** | ⚠️ Alertes volume, caméra verrouillée | ⚙️ **Auto-configuré (volume, recherche compacte, USB, torche)** |
| **Protection de Modèle** | ❌ Risque manuel | 🛡️ **Contrôle strict `codename` & OS en Fastboot & ADB** |
| **OS Supportés** | Scripts bash Linux seuls | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 Profils Appareils & OS (`profiles/`)

Profils universels avec téléchargement automatique d'`init_boot.img` stock (8 Mo) depuis GitHub Release `boots` :

| Profil | Appareil | Codename | OS / Android | Root / KMI | Statut |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Prêt |
| `_template` | *Tout POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Modèle |

---

## 📥 Démarrage Rapide (Windows · macOS · Linux)

### ⚠️ Prérequis Obligatoires
1. **HyperOS propre via Fastboot :** Flashez d'abord une ROM officielle propre HyperOS via Fastboot pour éviter tout conflit avec d'anciens modules.
2. **Bootloader déverrouillé :** Le bootloader doit être déverrouillé.
3. **Démarrer sous Android & activer ADB (Débogage USB) :**
   * Passez rapidement l'assistant initial (Wi‑Fi et comptes facultatifs).
   * Ouvrez **Paramètres → À propos du téléphone** et appuyez 7 fois sur **Version OS**.
   * Ouvrez **Paramètres → Paramètres supplémentaires → Options pour les développeurs → Débogage USB**.
   * Branchez le câble USB et validez **« Toujours autoriser depuis cet ordinateur »**.

### 1. Télécharger & Extraire
Téléchargez l'archive (ex. `POCOROOTNext-HOS4.zip`) depuis [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) ou clonez le dépôt :
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Lancer l'Installation Automatique
Gardez le téléphone sous **Android avec ADB activé et autorisé**, puis lancez :

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 Le script télécharge et patche `init_boot.img`, redémarre en Fastboot pour flasher, revient sous Android, nettoie les bloatwares, installe les modules, applique les réglages et redémarre. *(Ne débranchez pas le câble USB avant la fin.)*

### 3. Options Essentielles
| Option | Action |
| :--- | :--- |
| *(aucune option)* / `--auto` | Installation automatique complète depuis Android (ADB) : patch/flash `init_boot`, debloat, modules, réglages & détecteurs |
| `--check` | Vérification en lecture seule : modèle, HyperOS, root (`ksud`) et SUSFS |
| `--flash` | Vérifier le codename et le déverrouillage en Fastboot puis flasher `init_boot` |
| `--debloat` / `--debloat-restore` | Supprimer pubs/MSA/preload (ou restaurer les apps système) |
| `--settings` | Réappliquer réglages visuels, launcher, verrouillage, volume et bouton Power |
| `--detectors` | Réappliquer Play Integrity (IB/PIF/TSOSS), HMA, KSU et SUSFS |
| `--dry-run` | Prévisualiser sans modifier l'appareil *(voir `--help` pour les options avancées)* |

---

## 🌍 20 Langues

Documentation complète disponible en **20 langues** (`en` par défaut) :
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Soutenir le Projet

**POCOROOTNext** représente des dizaines d'heures de tests kernel/LKM et Play Integrity — **100 % gratuit, open-source et sans publicité**.

> 💭 *Même un petit don nous encourage à supporter davantage d'appareils POCO et Xiaomi.*

* 💳 **Carte Internationale (Mastercard):** `5324 1030 0026 8490`
* 💳 **Carte Russe (МИР):** `2204 3206 8152 8073`
* 🌐 **Page de Soutien:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Détails complets:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ FAQ & Détails Techniques

<details>
<summary><b>Comment fonctionne la protection contre un mauvais flash ?</b></summary>

Avant de flasher en Fastboot, `core/device_guard.py` vérifie `product` et `unlocked` ; en ADB il vérifie `ro.product.device` et `ro.mi.os.version.incremental`. En cas d'écart, il s'arrête immédiatement.
</details>

<details>
<summary><b>Le debloat casse-t-il le mise à jour système, Téléphone ou Play Store ?</b></summary>

Non. `config/debloat.keep` protège `com.xiaomi.discover`, Téléphone, Messages, Galerie, Appareil photo, Sécurité, `com.android.vending` et `com.google.android.gms`. Tout est réversible via `--debloat-restore`.
</details>
