<div align="center">

# 🛡️ POCOROOTNext — 一键纯净 Root、精简与 Play Integrity 套件

**跨平台 (Windows · macOS · Linux) POCO / Xiaomi HyperOS 自动 Root、去广告精简、模块栈与检测隐藏工具 — 内置严格机型校验。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **其他语言 (20 种语言):**
[English](../README.md) · [Русский](README.ru.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ 为什么选择 POCOROOTNext？

手动配置刚线刷好的 **POCO / Xiaomi HyperOS** 手机既耗时又容易出错：需要修补 `init_boot.img`、刷入正确的 A/B 槽位、在不破坏系统组件更新器的前提下移除广告与预装垃圾，并配置 Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS。

**POCOROOTNext** 将整个纯净安装流程浓缩为**一条安全自动命令**：

* 🛡️ **防变砖机型保护 (Model Guard):** 在刷入或修改任何内容前，`device_guard.py` 会核对 `fastboot getvar product` 和 `adb getprop ro.product.device` 是否匹配所选配置（如 `HOS4` → `onyx`），**杜绝刷错机型**。
* 💻 **真正跨平台:** 纯 Python 3 标准库核心（`core/pocoroot.py`），附带 `install.bat` (Windows) 与 `install.sh` (Linux / macOS)。
* 🧹 **仅保留基础必需:** **100% 保留官方系统应用**（系统应用更新器、垃圾清理、小米电话与短信、相册、相机、Play 商店），自动清除广告、MSA、分析组件及未知预装游戏（白名单过滤）。
* 🧩 **完整模块与隐藏方案:** 自动安装并配置 **KernelSU-Next (uapi 6)**、**SUSFS 2.3.0**、**Hybrid-Mount**、**Zygisk-Next**、**Vector**、**HMA-OSS**、**Integrity-Box**、**Keybox AutoPilot**、**iOS Font** 和 **POCOCNLauncher**。
* 🎨 **现代终端界面 + HOSF7 视觉方案:** 彩色 Unicode 终端进度条（速度与剩余时间），自动应用 **Island 壁纸**、**息屏/锁屏**（移除右下角相机快捷方式）、**液态玻璃模糊**、**4×6 桌面与底部紧凑搜索栏**、**USB 亮屏**、**高音量警告绕过**及**电源键手电筒/关机菜单**。
* ⚡ **零停顿 OTA 自动修补:** 系统后台（`service.d/zz-ota-autopatch.sh`）通过非活动槽位 SHA256 变化与 `update_engine_lazy` 检测 OTA 完成，**在重启前**自动执行 `ksud boot-patch --ota --flash --allow-shell`，重启后由 `zz-pocoroot-ota-heal.sh` 自动修复缓存与设置。

---

## 🔥 对比一览

| 功能 | 官方 HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root 与内核隐藏** | ❌ 无 | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity 与检测** | ❌ 解锁后失败 | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **系统广告与预装垃圾** | 📢 MSA、分析服务、预装游戏 | 🧹 **彻底清理（可还原，保留系统核心应用）** |
| **HyperOS 实用优化** | ⚠️ 音量弹窗、锁屏相机、后台提醒 | ⚙️ **全自动调优（音量、紧凑搜索、USB亮屏、手电筒）** |
| **防刷错机型保护** | ❌ 人工风险 | 🛡️ **Fastboot 与 ADB 严格校验 `codename` 与系统版本** |
| **电脑系统支持** | 仅 Linux Bash | 💻 **Windows (`install.bat`)、macOS 与 Linux (`install.sh`)** |

---

## 📦 机型与系统配置 (`profiles/`)

通用配置文件支持同代 HyperOS 机型（通过 GitHub Release `boots` 自动同步 8 MB 原厂 `init_boot.img`）：

| 配置 ID | 机型 | 代号 | 系统 / Android | Root / KMI | 状态 |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ 就绪 |
| `_template` | *任意 POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 模板 |

---

## 📥 快速开始 (Windows · macOS · Linux)

### ⚠️ 开始前必读（必需条件）
1. **通过 Fastboot 线刷纯净 HyperOS：** 请先线刷干净的官方 HyperOS Fastboot 固件，避免旧 Root 模块或残留配置冲突。
2. **已解锁 Bootloader：** 设备必须已完成 Bootloader 解锁。
3. **进入 Android 并开启 ADB（USB 调试）：**
   * 快速完成开机向导（可跳过 Wi-Fi 和账号登录）。
   * 打开 **设置 → 关于手机**，连续点击 **OS 版本** 7 次开启开发者选项。
   * 打开 **设置 → 更多设置 → 开发者选项**，开启 **USB 调试**。
   * 用 USB 线连接电脑，并在手机弹窗上确认 **「一律允许使用这台计算机进行调试」**。

### 1. 下载与解压
从 [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) 下载对应压缩包（如 `POCOROOTNext-HOS4.zip`）并解压，或克隆仓库：
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. 运行自动安装
保持手机处于 **Android 桌面（已开启并授权 ADB）** 状态，然后运行：

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 脚本会自动下载并修补 `init_boot.img`、重启进入 Fastboot 刷入、返回 Android 后自动精简广告/预装、安装全部模块、应用视觉与系统设置并重启生效。*（完成前请勿拔掉 USB 线。）*

### 3. 核心参数说明
| 参数 | 功能说明 |
| :--- | :--- |
| *(无参数)* / `--auto` | 从 Android (ADB) 启动完整自动配置：修补并刷入 `init_boot`、精简、安装模块、设置与检测隐藏 |
| `--check` | 只读检查：设备代号、HyperOS 版本、Root (`ksud`) 与 SUSFS 状态 |
| `--flash` | 在 Fastboot 模式下校验代号与解锁状态并刷入 `init_boot` |
| `--debloat` / `--debloat-restore` | 移除广告/MSA/未知预装应用（或还原已移除的系统应用） |
| `--settings` | 重新应用桌面、锁屏、紧凑搜索栏、音量、USB亮屏与电源键设置 |
| `--detectors` | 重新应用 Play Integrity (IB/PIF/TSOSS)、HMA、KSU 特性与 SUSFS 规则 |
| `--dry-run` | 预览所有操作而不修改设备 *（更多高级参数请查看 `--help`）* |

---

## 🌍 20 种语言

完整文档已翻译为 **20 种语言**（默认回退 `en`）：
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 支持项目

**POCOROOTNext** 凝聚了数十小时的内核/LKM 测试、Play Integrity 调试、跨平台脚本开发与 20 语言文档维护 — **100% 免费开源、无任何广告**。

> 💭 *哪怕是一点心意，也是对我们持续适配更多 POCO / Xiaomi 机型的最大鼓励。*

* 💳 **国际银行卡 (Mastercard):** `5324 1030 0026 8490`
* 💳 **俄罗斯卡 (МИР):** `2204 3206 8152 8073`
* 🌐 **支持页面:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **完整说明:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ 常见问题与技术细节

<details>
<summary><b>防刷错机型保护是如何工作的？</b></summary>

在 Fastboot 刷入前，`core/device_guard.py` 会检查 `fastboot getvar product` 和 `fastboot getvar unlocked`；在 ADB 模式下会核对 `ro.product.device` 与 `ro.mi.os.version.incremental`。若机型不匹配，脚本会立即中止。
</details>

<details>
<summary><b>精简会破坏小米组件更新器、电话或 Play 商店吗？</b></summary>

不会。`config/debloat.keep` 与白名单明确保护 `com.xiaomi.discover`、电话、短信、相册、相机、安全中心、`com.android.vending` 和 `com.google.android.gms`，且随时可通过 `--debloat-restore` 还原。
</details>
