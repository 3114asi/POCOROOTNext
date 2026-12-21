<div align="center">

# 🛡️ POCOROOTNext — Suite Automática de Root, Debloat y Play Integrity para POCO

**Herramienta multiplataforma (Windows · macOS · Linux) para root limpio con KernelSU-Next + SUSFS, eliminación de anuncios, ajustes y ocultación ante detectores en POCO y Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Leer en otro idioma (20 idiomas):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **Español** · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ ¿Por qué POCOROOTNext?

Configurar manualmente un **POCO / Xiaomi HyperOS** recién flasheado lleva horas y es propenso a errores: parchear `init_boot.img`, flashear la ranura A/B correcta, eliminar bloatware sin romper el actualizador de sistema y ajustar Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

**POCOROOTNext** convierte toda la instalación limpia en **un solo comando seguro y automático**:

* 🛡️ **Protección Anti-Brick (Model Guard):** Antes de flashear o modificar nada, `device_guard.py` verifica `fastboot getvar product` y `adb getprop ro.product.device` contra el perfil (`HOS4` → `onyx`). Es **imposible** flashear la imagen de otro teléfono.
* 💻 **Multiplataforma Real:** Orquestador en Python 3 puro (`core/pocoroot.py`) con `install.bat` (Windows) e `install.sh` (Linux / macOS).
* 🧹 **Solo lo Esencial:** Mantiene el **100% de las apps estándar** (Actualizador, Limpiador, Teléfono y Mensajes Xiaomi, Galería, Cámara, Play Store) mientras elimina anuncios, MSA, analítica y juegos preinstalados desconocidos (filtro por lista blanca).
* 🧩 **Stack Completo de Módulos:** Instala y configura **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** y **POCOCNLauncher**.
* 🎨 **CLI Moderna + Estética HOSF7:** Interfaz Unicode a color con barra de progreso en vivo, **fondo Island**, **AOD/Pantalla de bloqueo** (sin icono de cámara), **Blur**, **diseño 4×6 con barra de búsqueda compacta**, **pantalla activa por USB**, **sin avisos de volumen** y **linterna/menú en botón de encendido**.
* ⚡ **Auto-Parcheo OTA Instantáneo:** `service.d/zz-ota-autopatch.sh` detecta cambios SHA256 en la ranura inactiva cuando `update_engine_lazy` termina y parchea con `ksud boot-patch --ota --flash --allow-shell` antes de reiniciar.

---

## 🔥 Antes vs. Después

| Característica | HyperOS Stock Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root y Ocultación en Kernel** | ❌ Ninguno | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity y Detectores** | ❌ Falla con bootloader abierto | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Anuncios y Bloatware** | 📢 MSA, analítica, juegos | 🧹 **100% Limpio (Reversible, apps estándar intactas)** |
| **Ajustes de HyperOS** | ⚠️ Avisos de volumen, cámara en bloqueo | ⚙️ **Autoajustado (volumen, búsqueda compacta, USB, linterna)** |
| **Protección de Modelo** | ❌ Riesgo manual | 🛡️ **Control estricto de `codename` y OS en Fastboot y ADB** |
| **Sistemas Soportados** | Solo bash en Linux | 💻 **Windows (`install.bat`), macOS y Linux (`install.sh`)** |

---

## 📦 Perfiles de Dispositivo y OS (`profiles/`)

Perfiles universales con descarga automática de `init_boot.img` stock de 8 MB desde GitHub Release `boots`:

| Perfil | Dispositivo | Codename | OS / Android | Root / KMI | Estado |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Listo |
| `_template` | *Cualquier POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Plantilla |

---

## 📥 Inicio Rápido (Windows · macOS · Linux)

### ⚠️ Requisitos Previos (Obligatorio)
1. **Instalación limpia de HyperOS vía Fastboot:** Flashea primero una ROM oficial limpia de HyperOS por Fastboot (para evitar restos de módulos antiguos).
2. **Bootloader desbloqueado:** El gestor de arranque debe estar desbloqueado.
3. **Iniciar en Android y activar ADB (Depuración USB):**
   * Completa rápidamente el asistente inicial (puedes omitir Wi‑Fi y cuentas).
   * Ve a **Ajustes → Sobre el teléfono** y toca 7 veces en **Versión del SO** para activar las opciones de desarrollador.
   * Ve a **Ajustes → Ajustes adicionales → Opciones de desarrollador** y activa **Depuración USB**.
   * Conecta el cable USB al PC y pulsa **«Permitir siempre desde esta computadora»**.

### 1. Descargar y Extraer
Descarga el archivo para tu dispositivo (p. ej. `POCOROOTNext-HOS4.zip`) desde [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) o clona el repositorio:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Ejecutar Instalación Automática
Mantén el teléfono en **Android con ADB activo y autorizado**, y ejecuta:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 El script descargará y parcheará `init_boot.img`, reiniciará en Fastboot para flashearlo, volverá a Android, limpiará bloatware, instalará módulos, aplicará ajustes y reiniciará al finalizar. *(No desconectes el cable USB hasta que termine.)*

### 3. Comandos Esenciales
| Flag | Qué hace |
| :--- | :--- |
| *(sin flags)* / `--auto` | Instalación automática completa desde Android (ADB): parcheo/flasheo `init_boot`, debloat, módulos, ajustes y detectores |
| `--check` | Comprobación de solo lectura: modelo, HyperOS, root (`ksud`) y SUSFS |
| `--flash` | Verificar codename y desbloqueo en Fastboot y flashear `init_boot` |
| `--debloat` / `--debloat-restore` | Eliminar anuncios/MSA/preload (o restaurar apps de sistema eliminadas) |
| `--settings` | Reaplicar ajustes visuales, lanzador, pantalla de bloqueo, volumen y botón de encendido |
| `--detectors` | Reaplicar reglas de Play Integrity (IB/PIF/TSOSS), HMA, KSU y SUSFS |
| `--dry-run` | Vista previa sin modificar el teléfono *(ver `--help` para flags avanzados)* |

---

## 🌍 20 Idiomas

Documentación disponible en **20 idiomas** (`en` por defecto):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Apoyar el Proyecto

**POCOROOTNext** es fruto de decenas de horas de pruebas de kernel/LKM, Play Integrity y scripts multiplataforma — **100% gratuito, código abierto y sin anuncios**.

> 💭 *Incluso una pequeña contribución nos motiva a seguir dando soporte a más dispositivos POCO y Xiaomi.*

* 💳 **Tarjeta Internacional (Mastercard):** `5324 1030 0026 8490`
* 💳 **Tarjeta Rusa (МИР):** `2204 3206 8152 8073`
* 🌐 **Página de Apoyo:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Detalles completos:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ Preguntas Frecuentes

<details>
<summary><b>¿Cómo funciona la protección contra flasheo erróneo?</b></summary>

Antes de flashear en Fastboot, `core/device_guard.py` consulta `fastboot getvar product` y `fastboot getvar unlocked`. En ADB verifica `ro.product.device` y `ro.mi.os.version.incremental`. Si no coincide, aborta de inmediato.
</details>

<details>
<summary><b>¿El debloat rompe el actualizador de sistema, Teléfono o Play Store?</b></summary>

No. `config/debloat.keep` protege `com.xiaomi.discover`, Teléfono, Mensajes, Galería, Cámara, Seguridad, `com.android.vending` y `com.google.android.gms`. Todo es reversible con `--debloat-restore`.
</details>
