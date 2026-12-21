<div align="center">

# 🛡️ POCOROOTNext — Suíte Automática de Root, Debloat e Play Integrity para POCO

**Ferramenta multiplataforma (Windows · macOS · Linux) para root limpo com KernelSU-Next + SUSFS, remoção de anúncios, ajustes e ocultação de detectores em POCO e Xiaomi HyperOS.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **Ler em outro idioma (20 idiomas):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · **Português** · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ Por que usar o POCOROOTNext?

Configurar manualmente um **POCO / Xiaomi HyperOS** recém-instalado leva horas e gera erros: corrigir `init_boot.img`, gravar no slot A/B certo, remover bloatware sem quebrar o atualizador do sistema e configurar Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS.

O **POCOROOTNext** transforma tudo em **um único comando seguro e automático**:

* 🛡️ **Proteção Anti-Brick (Model Guard):** Antes de gravar qualquer coisa, `device_guard.py` valida `fastboot getvar product` e `adb getprop ro.product.device` (`HOS4` → `onyx`). É **impossível** gravar a imagem de outro aparelho.
* 💻 **Multiplataforma Real:** Orquestrador em Python 3 puro (`core/pocoroot.py`) com `install.bat` (Windows) e `install.sh` (Linux / macOS).
* 🧹 **Apenas o Essencial:** Mantém **100% dos apps padrão** (Atualizador, Limpeza, Telefone e Mensagens Xiaomi, Galeria, Câmera, Play Store), removendo anúncios, MSA, telemetria e jogos pré-instalados desconhecidos (lista branca).
* 🧩 **Stack Completo de Módulos:** Instala e configura **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font** e **POCOCNLauncher**.
* 🎨 **CLI Moderna + Visual HOSF7:** Barra de progresso ao vivo, **papel de parede Island**, **AOD/Tela de bloqueio** (sem atalho da câmera), **Blur**, **layout 4×6 com barra de busca compacta**, **tela ativa no USB**, **sem avisos de volume** e **lanterna/menu no botão liga/desliga**.
* ⚡ **Auto-Patch OTA Instantâneo:** `service.d/zz-ota-autopatch.sh` detecta alteração de SHA256 no slot inativo quando `update_engine_lazy` finaliza e aplica `ksud boot-patch --ota --flash --allow-shell` antes da reinicialização.

---

## 🔥 Antes vs. Depois

| Recurso | HyperOS Stock Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root e Ocultação no Kernel** | ❌ Nenhum | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity e Detectores** | ❌ Falha com bootloader aberto | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **Anúncios e Bloatware** | 📢 MSA, telemetria, jogos | 🧹 **100% Limpo (Reversível, apps padrão preservados)** |
| **Ajustes do HyperOS** | ⚠️ Avisos de volume, câmera na trava | ⚙️ **Autoajustado (volume, busca compacta, USB, lanterna)** |
| **Proteção de Modelo** | ❌ Risco manual | 🛡️ **Validação estrita de `codename` e OS em Fastboot e ADB** |
| **Sistemas Suportados** | Apenas bash no Linux | 💻 **Windows (`install.bat`), macOS e Linux (`install.sh`)** |

---

## 📦 Perfis de Dispositivo e OS (`profiles/`)

Perfis universais com download automático de `init_boot.img` stock de 8 MB via GitHub Release `boots`:

| Perfil | Dispositivo | Codename | OS / Android | Root / KMI | Status |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ Pronto |
| `_template` | *Qualquer POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 Modelo |

---

## 📥 Início Rápido (Windows · macOS · Linux)

### ⚠️ Antes de Começar (Obrigatório)
1. **Instalação limpa do HyperOS via Fastboot:** Instale primeiro uma ROM oficial limpa do HyperOS via Fastboot para evitar conflitos com módulos antigos.
2. **Bootloader desbloqueado:** O bootloader do aparelho deve estar desbloqueado.
3. **Iniciar no Android e ativar ADB (Depuração USB):**
   * Conclua rapidamente a configuração inicial (pode pular Wi‑Fi e contas).
   * Vá em **Configurações → Sobre o telefone** e toque 7 vezes em **Versão do SO** para ativar as Opções do desenvolvedor.
   * Vá em **Configurações → Configurações adicionais → Opções do desenvolvedor** e ative a **Depuração USB**.
   * Conecte o cabo USB ao PC e toque em **"Sempre permitir a partir deste computador"**.

### 1. Baixar e Extrair
Baixe o arquivo do seu aparelho (ex.: `POCOROOTNext-HOS4.zip`) em [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) ou clone o repositório:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. Executar Instalação Automática
Mantenha o telefone ligado no **Android com ADB ativo e autorizado**, e execute:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 O script baixará e fará o patch do `init_boot.img`, reiniciará em Fastboot para gravar, voltará ao Android, removerá bloatware, instalará módulos, aplicará os ajustes e reiniciará no final. *(Não desconecte o cabo USB até concluir.)*

### 3. Flags Essenciais
| Flag | O que faz |
| :--- | :--- |
| *(sem flags)* / `--auto` | Instalação automática completa a partir do Android (ADB): patch/flash de `init_boot`, debloat, módulos, ajustes e detectores |
| `--check` | Verificação somente leitura: modelo, HyperOS, root (`ksud`) e SUSFS |
| `--flash` | Verificar codename e desbloqueio no Fastboot e gravar `init_boot` |
| `--debloat` / `--debloat-restore` | Remover anúncios/MSA/preload (ou restaurar apps do sistema removidos) |
| `--settings` | Reaplicar ajustes visuais, launcher, tela de bloqueio, volume e botão liga/desliga |
| `--detectors` | Reaplicar Play Integrity (IB/PIF/TSOSS), HMA, recursos KSU e regras SUSFS |
| `--dry-run` | Visualizar ações sem alterar o aparelho *(veja `--help` para flags avançadas)* |

---

## 🌍 20 Idiomas

Toda a documentação está disponível em **20 idiomas** (`en` como padrão):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 Apoiar o Projeto

Por trás do **POCOROOTNext** há dezenas de horas de testes de kernel/LKM, depuração de Play Integrity e automação multiplataforma — **100% gratuito, código aberto e sem anúncios**.

> 💭 *Qualquer contribuição é o maior incentivo para adicionarmos suporte a mais aparelhos POCO e Xiaomi.*

* 💳 **Cartão Internacional (Mastercard):** `5324 1030 0026 8490`
* 💳 **Cartão Russo (МИР):** `2204 3206 8152 8073`
* 🌐 **Página de Apoio:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **Detalhes completos:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ Perguntas Frequentes

<details>
<summary><b>Como funciona a proteção contra gravação no modelo errado?</b></summary>

Antes de gravar no Fastboot, `core/device_guard.py` verifica `fastboot getvar product` e `fastboot getvar unlocked`. No ADB verifica `ro.product.device` e `ro.mi.os.version.incremental`. Se não corresponder, aborta imediatamente.
</details>

<details>
<summary><b>O debloat quebra o Atualizador do Sistema, Telefone ou Play Store?</b></summary>

Não. `config/debloat.keep` protege `com.xiaomi.discover`, Telefone, Mensagens, Galeria, Câmera, Segurança, `com.android.vending` e `com.google.android.gms`. Tudo é reversível com `--debloat-restore`.
</details>
