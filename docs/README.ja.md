<div align="center">

# 🛡️ POCOROOTNext — POCO 向けワンクリック Root・Debloat・Play Integrity スイート

**POCO / Xiaomi HyperOS 向けのクロスプラットフォーム (Windows · macOS · Linux) 自動 KernelSU-Next + SUSFS ルート、広告削除、設定最適化および検出回避ツール。**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **他の言語で読む (20 言語):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · **日本語** · [한국어](README.ko.md) · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ POCOROOTNext を選ぶ理由

クリーンフラッシュ直後の **POCO / Xiaomi HyperOS** を手動で整えるには何時間もかかります：`init_boot.img` のパッチ、正しい A/B スロットへのフラッシュ、システムアップデータを壊さない不要アプリ削除、Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS の調整が必要です。

**POCOROOTNext** はこれらを **安全な1つの自動コマンド** に統合します：

* 🛡️ **誤フラッシュ防止 (Model Guard):** 書き込み前に `device_guard.py` が `fastboot getvar product` と `adb getprop ro.product.device`（`HOS4` → `onyx`）を検証し、別機種のフラッシュを**不可能**にします。
* 💻 **完全クロスプラットフォーム:** 純粋な Python 3 標準ライブラリ構成（`core/pocoroot.py`）に `install.bat` (Windows) と `install.sh` (Linux / macOS) を同梱。
* 🧹 **必要最小限のみ残す:** **標準 Xiaomi / Google アプリを 100% 維持**（システムアップデータ、クリーナー、Xiaomi 電話/SMS、ギャラリー、カメラ、Play ストア）し、広告・MSA・解析・未知のプリインストールゲームをホワイトリストで削除します。
* 🧩 **完全モジュール構成:** **KernelSU-Next (uapi 6)**、**SUSFS 2.3.0**、**Hybrid-Mount**、**Zygisk-Next**、**Vector**、**HMA-OSS**、**Integrity-Box**、**Keybox AutoPilot**、**iOS Font**、**POCOCNLauncher** を自動導入。
* 🎨 **最新 CLI + HOSF7 ビジュアル:** リアルタイム進捗バー、**Island 壁紙**、**AOD/ロック画面**（カメラアイコン非表示）、**Blur**、**4×6 デスクトップ＆コンパクト検索バー**、**USB 接続時画面常時点灯**、**高音量警告バイパス**、**電源ボタンライト/メニュー**。
* ⚡ **ゼロ待機 OTA 自動パッチ:** `service.d/zz-ota-autopatch.sh` が `update_engine_lazy` 完了後の非アクティブスロット SHA256 変化を検知し、再起動前に `ksud boot-patch --ota --flash --allow-shell` を自動実行します。

---

## 🔥 導入前 vs. 導入後

| 機能 | 純正 HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root とカーネル隠蔽** | ❌ なし | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity と検出対策** | ❌ アンロックで失敗 | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **システム広告・不要アプリ** | 📢 MSA・解析・ゲーム | 🧹 **100% クリーン（復元可能・標準アプリ保持）** |
| **HyperOS 実用調整** | ⚠️ 音量警告・ロックカメラ | ⚙️ **自動最適化（音量・検索バー・USB・ライト）** |
| **誤機種フラッシュ保護** | ❌ 手動リスク | 🛡️ **Fastboot & ADB での厳格な `codename`・OS 検証** |
| **PC OS 対応** | Linux bash のみ | 💻 **Windows (`install.bat`)・macOS・Linux (`install.sh`)** |

---

## 📦 デバイス＆OS プロファイル (`profiles/`)

GitHub Release `boots` から 8 MB 純正 `init_boot.img` を自動取得する汎用プロファイル：

| プロファイル | デバイス | Codename | OS / Android | Root / KMI | 状態 |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ 対応済み |
| `_template` | *任意の POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 テンプレート |

---

## 📥 クイックスタート (Windows · macOS · Linux)

### ⚠️ 開始前の必須条件
1. **Fastboot でのクリーンな HyperOS 導入:** 古いモジュールとの競合を防ぐため、まず公式 HyperOS Fastboot ROM をクリーンフラッシュしてください。
2. **Bootloader アンロック済み:** 端末の Bootloader がアンロックされている必要があります。
3. **Android を起動して ADB (USB デバッグ) を有効化:**
   * 初期設定を素早く完了します（Wi‑Fi やアカウントはスキップ可）。
   * **設定 → デバイス情報** で **OS バージョン** を7回タップします。
   * **設定 → 追加設定 → 開発者向けオプション → USB デバッグ** をオンにします。
   * USB ケーブルで PC と接続し、**「このパソコンからの USB デバッグを常に許可する」** を許可します。

### 1. ダウンロードと展開
[**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases) からアーカイブ（例：`POCOROOTNext-HOS4.zip`）をダウンロードして展開するか、リポジトリをクローンします：
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. 自動セットアップを実行
端末を **Android 画面（ADB 有効・認証済み）** にした状態で実行してください：

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 スクリプトが `init_boot.img` の取得・パッチ、Fastboot でのフラッシュ、Android 復帰後の不要アプリ削除、モジュール導入、各種設定、最終再起動まで自動で行います。*（完了まで USB ケーブルを抜かないでください。）*

### 3. 主なフラグ
| フラグ | 説明 |
| :--- | :--- |
| *(フラグなし)* / `--auto` | Android (ADB) から完全自動セットアップを実行（`init_boot`、debloat、モジュール、設定、検出対策） |
| `--check` | 読み取り専用チェック：機種、HyperOS、root (`ksud`)、SUSFS |
| `--flash` | Fastboot で codename とアンロック状態を確認し `init_boot` をフラッシュ |
| `--debloat` / `--debloat-restore` | 広告/MSA/プリロード削除（または削除済みシステムアプリの復元） |
| `--settings` | 外観・ランチャー・ロック画面・音量・電源ボタン設定を再適用 |
| `--detectors` | Play Integrity (IB/PIF/TSOSS)・HMA・KSU・SUSFS ルールを再適用 |
| `--dry-run` | 端末を変更せずにプレビュー *（詳細フラグは `--help` を参照）* |

---

## 🌍 20 言語

全ドキュメントは **20 言語** に対応しています（フォールバックは `en`）：
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 プロジェクトを支援

**POCOROOTNext** は数十時間に及ぶカーネル/LKM と Play Integrity の検証の成果です — **完全無料・オープンソース・広告なし**。

> 💭 *少しのご支援でも、より多くの POCO / Xiaomi 機種に対応する大きな励みになります。*

* 💳 **国際カード (Mastercard):** `5324 1030 0026 8490`
* 💳 **ロシアカード (МИР):** `2204 3206 8152 8073`
* 🌐 **支援ページ:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **詳細情報:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ よくある質問

<details>
<summary><b>誤機種フラッシュ保護はどのように機能しますか？</b></summary>

フラッシュ前に `core/device_guard.py` が Fastboot では `product` と `unlocked`、ADB では `ro.product.device` と `ro.mi.os.version.incremental` を確認し、不一致なら即座に停止します。
</details>

<details>
<summary><b>Debloat でシステムアップデータ、電話、Play ストアが壊れませんか？</b></summary>

壊れません。`config/debloat.keep` が `com.xiaomi.discover`、電話、SMS、ギャラリー、カメラ、セキュリティ、`com.android.vending`、`com.google.android.gms` を保護し、`--debloat-restore` でいつでも復元できます。
</details>
