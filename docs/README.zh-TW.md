<div align="center">

# 🛡️ POCOROOTNext — 一鍵純淨 Root、精簡與 Play Integrity 套件

**跨平台 (Windows · macOS · Linux) POCO / Xiaomi HyperOS 自動 Root、去廣告精簡、模組堆疊與偵測隱藏工具 — 內建嚴格機型校驗。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **其他語言 (20 種語言):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ 為什麼選擇 POCOROOTNext？

手動設定剛線刷好的 **POCO / Xiaomi HyperOS** 手機既耗時又容易出錯：需要修補 `init_boot.img`、刷入正確的 A/B 槽位、在不破壞系統組件更新器的前提下移除廣告與預裝垃圾，並配置 Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS。

**POCOROOTNext** 將整個純淨安裝流程濃縮為**一條安全自動指令**：

* 🛡️ **防變磚機型保護 (Model Guard):** 刷入或修改前，`device_guard.py` 會核對 `fastboot getvar product` 與 `adb getprop ro.product.device`（如 `HOS4` → `onyx`），**杜絕刷錯機型**。
* 💻 **真正跨平台:** 純 Python 3 標準庫核心（`core/pocoroot.py`），附帶 `install.bat` (Windows) 與 `install.sh` (Linux / macOS)。
* 🧹 **僅保留基礎必需:** **100% 保留官方系統應用**（系統應用更新器、垃圾清理、小米電話與簡訊、相簿、相機、Play 商店），自動清除廣告、MSA、分析組件及未知預裝遊戲（白名單過濾）。
* 🧩 **完整模組與隱藏方案:** 自動安裝並配置 **KernelSU-Next (uapi 6)**、**SUSFS 2.3.0**、**Hybrid-Mount**、**Zygisk-Next**、**Vector**、**HMA-OSS**、**Integrity-Box**、**Keybox AutoPilot**、**iOS Font** 與 **POCOCNLauncher**。
* 🎨 **現代終端介面 + HOSF7 視覺方案:** 彩色 Unicode 終端進度條（速度與剩餘時間），自動套用 **Island 桌布**、**息屏/鎖屏**（移除右下角相機捷徑）、**液態玻璃模糊**、**4×6 桌面與底部緊湊搜尋欄**、**USB 亮屏**、**高音量警告繞過**及**電源鍵手電筒/關機選單**。
* ⚡ **零停頓 OTA 自動修補:** 系統背景（`service.d/zz-ota-autopatch.sh`）透過非活動槽位 SHA256 變化與 `update_engine_lazy` 偵測 OTA 完成，**在重啟前**自動執行 `ksud boot-patch --ota --flash --allow-shell`，重啟後由 `zz-pocoroot-ota-heal.sh` 自動修復快取與設定。

---

## 🔥 功能對比

| 功能 | 官方 HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root 與核心隱藏** | ❌ 無 | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity 與偵測** | ❌ 解鎖後失敗 | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **系統廣告與預裝垃圾** | 📢 MSA、分析服務、預裝遊戲 | 🧹 **徹底清理（可還原，保留系統核心應用）** |
| **HyperOS 實用最佳化** | ⚠️ 音量彈窗、鎖屏相機、背景提醒 | ⚙️ **全自動調校（音量、緊湊搜尋、USB亮屏、手電筒）** |
| **防刷錯機型保護** | ❌ 人工風險 | 🛡️ **Fastboot 與 ADB 嚴格校驗 `codename` 與系統版本** |
| **電腦系統支援** | 僅 Linux Bash | 💻 **Windows (`install.bat`)、macOS 與 Linux (`install.sh`)** |

---

## 📦 機型與系統配置 (`profiles/`)

通用設定檔支援同代 HyperOS 機型（透過 GitHub Release `boots` 自動同步 8 MB 原廠 `init_boot.img`）：

| 設定 ID | 機型 | 代號 | 系統 / Android | Root / KMI | 狀態 |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ 就緒 |
| `_template` | *任意 POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 範本 |

---

## 📥 快速開始 (Windows · macOS · Linux)

### ⚠️ 開始前必讀（必要條件）
1. **透過 Fastboot 線刷純淨 HyperOS：** 請先線刷乾淨的官方 HyperOS Fastboot 韌體，避免舊 Root 模組或殘留設定衝突。
2. **已解鎖 Bootloader：** 裝置必須已完成 Bootloader 解鎖。
3. **進入 Android 並開啟 ADB（USB 偵錯）：**
   * 快速略過開機設定（可略過 Wi-Fi 與帳號登入）。
   * 開啟 **設定 → 關於手機**，連點 **OS 版本** 7 次開啟開發人員選項。
   * 開啟 **設定 → 更多設定 → 開發人員選項**，開啟 **USB 偵錯**。
   * 用 USB 線連接電腦，並在手機上確認 **「一律允許透過這台電腦進行偵錯」**。

### 1. 下載與解壓
從 [**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) 下載對應壓縮檔（如 `POCOROOTNext-HOS4.zip`）並解壓，或複製儲存庫：
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. 執行自動安裝
保持手機處於 **Android 桌面（已開啟並授權 ADB）** 狀態，然後執行：

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 腳本會自動下載並修補 `init_boot.img`、重啟進入 Fastboot 刷入、返回 Android 後自動精簡廣告/預裝、安裝全部模組、套用視覺與系統設定並重啟生效。*（完成前請勿拔掉 USB 線。）*

### 3. 核心參數說明
| 參數 | 功能說明 |
| :--- | :--- |
| *(無參數)* / `--auto` | 從 Android (ADB) 啟動完整自動設定：修補並刷入 `init_boot`、精簡、安裝模組、設定與偵測隱藏 |
| `--check` | 唯讀檢查：裝置代號、HyperOS 版本、Root (`ksud`) 與 SUSFS 狀態 |
| `--flash` | 在 Fastboot 模式下校驗代號與解鎖狀態並刷入 `init_boot` |
| `--debloat` / `--debloat-restore` | 移除廣告/MSA/未知預裝應用（或還原已移除的系統應用） |
| `--settings` | 重新套用桌面、鎖屏、緊湊搜尋欄、音量、USB亮屏與電源鍵設定 |
| `--detectors` | 重新套用 Play Integrity (IB/PIF/TSOSS)、HMA、KSU 特性與 SUSFS 規則 |
| `--dry-run` | 預覽所有操作而不修改裝置 *（更多進階參數請查看 `--help`）* |

---

## 🌍 20 種語言

完整文件已翻譯為 **20 種語言**（預設回退 `en`）：
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 支持專案

**POCOROOTNext** 凝聚了數十小時的核心/LKM 測試、Play Integrity 除錯、跨平台腳本開發與 20 語言文件維護 — **100% 免費開源、無任何廣告**。

> 💭 *哪怕是一點心意，也是對我們持續適配更多 POCO / Xiaomi 機型的最大鼓勵。*

* 💳 **國際信用卡 (Mastercard):** `5324 1030 0026 8490`
* 💳 **俄羅斯卡 (МИР):** `2204 3206 8152 8073`
* 🌐 **支持頁面:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **完整說明:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ 常見問題與技術細節

<details>
<summary><b>防刷錯機型保護是如何運作的？</b></summary>

在 Fastboot 刷入前，`core/device_guard.py` 會檢查 `fastboot getvar product` 與 `fastboot getvar unlocked`；在 ADB 模式下會核對 `ro.product.device` 與 `ro.mi.os.version.incremental`。若機型不符，腳本會立即中止。
</details>

<details>
<summary><b>精簡會破壞小米組件更新器、電話或 Play 商店嗎？</b></summary>

不會。`config/debloat.keep` 與白名單明確保護 `com.xiaomi.discover`、電話、簡訊、相簿、相機、安全中心、`com.android.vending` 與 `com.google.android.gms`，且隨時可透過 `--debloat-restore` 還原。
</details>
