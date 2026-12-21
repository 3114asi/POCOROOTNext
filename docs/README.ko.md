<div align="center">

# 🛡️ POCOROOTNext — POCO용 원클릭 클린 Root, Debloat 및 Play Integrity 스위트

**POCO 및 Xiaomi HyperOS 기기를 위한 크로스 플랫폼(Windows · macOS · Linux) 자동 KernelSU-Next + SUSFS 루팅, 광고 제거, 시스템 최적화 및 탐지 우회 도구.**

[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-blue?style=for-the-badge&logo=python)](https://github.com/3114asi/POCOROOTNext)
[![HyperOS](https://img.shields.io/badge/HyperOS-4%20%26%203-orange?style=for-the-badge&logo=xiaomi)](https://github.com/3114asi/POCOROOTNext/releases)
[![Root](https://img.shields.io/badge/KernelSU--Next%20v3.4.2-SUSFS%202.3.0-green?style=for-the-badge&logo=android)](https://github.com/3114asi/POCOROOTNext/releases)
[![Languages](https://img.shields.io/badge/Docs-20%20Languages-purple?style=for-the-badge)](#--20)
[![Donate](https://img.shields.io/badge/Support-Donate-ff69b4?style=for-the-badge)](../DONATE.md)

🌐 **다른 언어로 읽기 (20개 언어):**
[English](../README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Tiếng Việt](README.vi.md) · [ไทย](README.th.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Українська](README.uk.md) · [日本語](README.ja.md) · **한국어** · [فارسی](README.fa.md)

<br/>

<img src="../assets/poster.png" alt="POCOROOTNext — One-Click Clean Root, Debloat & Play Integrity Suite" width="640" />

</div>

---

## ✨ 왜 POCOROOTNext인가요?

새로 플래시한 **POCO / Xiaomi HyperOS** 스마트폰을 수동으로 설정하려면 몇 시간씩 걸립니다: `init_boot.img` 패치, 올바른 A/B 슬롯 플래싱, 시스템 업데이터를 망가뜨리지 않는 블로트웨어 제거, Zygisk + Vector + HMA-OSS + Integrity-Box + SUSFS 설정.

**POCOROOTNext**는 이 모든 과정을 **안전한 단 하나의 자동 명령**으로 끝냅니다:

* 🛡️ **벽돌 방지 보호 (Model Guard):** 플래싱 전에 `device_guard.py`가 `fastboot getvar product`와 `adb getprop ro.product.device` (`HOS4` → `onyx`)를 확인하여 다른 기기 플래싱이 **불가능**합니다.
* 💻 **크로스 플랫폼:** 순수 Python 3 표준 라이브러리(`core/pocoroot.py`)와 `install.bat`(Windows), `install.sh`(Linux / macOS) 제공.
* 🧹 **필수 기본 앱만 유지:** **표준 Xiaomi/Google 앱 100% 보존**(업데이터, 클리너, Xiaomi 전화/메시지, 갤러리, 카메라, Play 스토어) 및 광고, MSA, 분석, 알 수 없는 선탑재 게임(화이트리스트) 제거.
* 🧩 **완전한 모듈 스택:** **KernelSU-Next (uapi 6)**, **SUSFS 2.3.0**, **Hybrid-Mount**, **Zygisk-Next**, **Vector**, **HMA-OSS**, **Integrity-Box**, **Keybox AutoPilot**, **iOS Font**, **POCOCNLauncher** 자동 설치 및 구성.
* 🎨 **모던 CLI + HOSF7 비주얼:** 실시간 진행률 바, **Island 배경화면**, **AOD/잠금화면**(카메라 아이콘 제거), **Blur**, **4×6 홈 화면 & 컴팩트 검색창**, **USB 화면 켜짐 유지**, **고음량 경고 우회**, **전원 버튼 손전등/메뉴**.
* ⚡ **즉시 OTA 자동 패치:** `service.d/zz-ota-autopatch.sh`가 `update_engine_lazy` 완료 후 비활성 슬롯 SHA256 변화를 감지하여 재부팅 전 `ksud boot-patch --ota --flash --allow-shell`을 실행합니다.

---

## 🔥 적용 전 vs. 적용 후

| 기능 | 순정 HyperOS Global / RU | 🛡️ **POCOROOTNext** |
| :--- | :---: | :---: |
| **Root 및 커널 은닉** | ❌ 없음 | ✅ **KernelSU-Next LKM + SUSFS 2.3.0** |
| **Play Integrity 및 탐지기** | ❌ 부트로더 언락 시 실패 | ✅ **Integrity-Box + PIF + TSOSS + HMA-OSS + SUSFS** |
| **시스템 광고 및 블로트웨어** | 📢 MSA, 분석, 게임 | 🧹 **100% 정리 (복구 가능, 기본 앱 보존)** |
| **HyperOS 최적화** | ⚠️ 음량 경고, 잠금 카메라 | ⚙️ **자동 적용 (음량, 컴팩트 검색, USB, 손전등)** |
| **잘못된 기기 플래시 방지** | ❌ 수동 위험 | 🛡️ **Fastboot & ADB에서 엄격한 `codename` 및 OS 검증** |
| **지원 PC OS** | Linux bash 전용 | 💻 **Windows (`install.bat`), macOS & Linux (`install.sh`)** |

---

## 📦 기기 및 OS 프로필 (`profiles/`)

GitHub Release `boots`에서 8 MB 순정 `init_boot.img`를 자동 다운로드하는 범용 프로필:

| 프로필 ID | 기기 | Codename | OS / Android | Root / KMI | 상태 |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **`HOS4`** | **POCO F7** | `onyx` | **HyperOS 4** (`OS4.*` / Android 17) | KSU-Next v3.4.2 uapi 6 + SUSFS 2.3.0 (`android15-6.6`) | ✅ 준비됨 |
| `_template` | *모든 POCO / Xiaomi* | `custom` | HyperOS 3 / 4 | `profiles/_template/` | 🧩 템플릿 |

---

## 📥 빠른 시작 (Windows · macOS · Linux)

### ⚠️ 시작 전 필수 조건
1. **Fastboot로 클린 HyperOS 설치:** 이전 모듈 충돌이 없도록 먼저 공식 HyperOS Fastboot ROM을 클린 플래시하세요.
2. **언락된 Bootloader:** 기기의 부트로더가 잠금 해제되어 있어야 합니다.
3. **Android 부팅 및 ADB(USB 디버깅) 활성화:**
   * 초기 설정을 빠르게 마칩니다(Wi‑Fi 및 계정 건너뛰기 가능).
   * **설정 → 휴대전화 정보**에서 **OS 버전**을 7번 탭합니다.
   * **설정 → 추가 설정 → 개발자 옵션 → USB 디버깅**을 켭니다.
   * USB 케이블로 연결하고 **"이 컴퓨터에서 항상 허용"**을 승인합니다.

### 1. 다운로드 및 압축 해제
[**GitHub Releases**](https://github.com/3114asi/POCOROOTNext/releases)에서 파일(예: `POCOROOTNext-HOS4.zip`)을 내려받거나 저장소를 클론하세요:
```bash
git clone https://github.com/3114asi/POCOROOTNext.git
cd POCOROOTNext
```

### 2. 자동 설치 실행
휴대폰을 **Android 상태(ADB 활성 및 인증됨)**로 유지한 채 실행하세요:

* **Windows:**
  ```bat
  install.bat
  ```
* **Linux / macOS:**
  ```bash
  ./install.sh
  ```

> 💡 스크립트가 `init_boot.img` 다운로드/패치, Fastboot 재부팅 및 플래싱, Android 복귀 후 블로트웨어 제거, 모듈 및 설정 적용, 최종 재부팅까지 자동으로 처리합니다. *(완료될 때까지 USB 케이블을 뽑지 마세요.)*

### 3. 필수 플래그
| 플래그 | 설명 |
| :--- | :--- |
| *(플래그 없음)* / `--auto` | Android (ADB)에서 전체 자동 설치 실행: `init_boot` 패치/플래시, debloat, 모듈, 설정 및 탐지 우회 |
| `--check` | 읽기 전용 확인: 모델, HyperOS, root (`ksud`) 및 SUSFS |
| `--flash` | Fastboot에서 codename 및 언락 확인 후 `init_boot` 플래시 |
| `--debloat` / `--debloat-restore` | 광고/MSA/선탑재 앱 제거 (또는 제거된 시스템 앱 복원) |
| `--settings` | 비주얼, 런처, 잠금화면, 음량 및 전원 버튼 설정 재적용 |
| `--detectors` | Play Integrity (IB/PIF/TSOSS), HMA, KSU 및 SUSFS 규칙 재적용 |
| `--dry-run` | 기기를 변경하지 않고 미리 보기 *(고급 옵션은 `--help` 참고)* |

---

## 🌍 20개 언어

모든 문서는 **20개 언어**로 제공됩니다(기본값 `en`):
`en` · `ru` · `zh-CN` · `zh-TW` · `es` · `pt-BR` · `id` · `tr` · `hi` · `ar` · `vi` · `th` · `de` · `fr` · `it` · `pl` · `uk` · `ja` · `ko` · `fa`

---

## 💖 프로젝트 후원

**POCOROOTNext**는 수십 시간의 커널/LKM 및 Play Integrity 테스트의 결과물입니다 — **100% 무료, 오픈 소스, 광고 없음**.

> 💭 *작은 후원이라도 더 많은 POCO 및 Xiaomi 기기를 지원하는 큰 힘이 됩니다.*

* 💳 **해외 카드 (Mastercard):** `5324 1030 0026 8490`
* 💳 **러시아 카드 (МИР):** `2204 3206 8152 8073`
* 🌐 **후원 페이지:** [3114asi.github.io/POCOROOTNext/donate.html](https://3114asi.github.io/POCOROOTNext/donate.html)
* 📄 **전체 안내:** [DONATE.md](../DONATE.md) ([`donate.json`](../donate.json))

---

## ❓ 자주 묻는 질문

<details>
<summary><b>잘못된 기기 플래시 방지는 어떻게 작동하나요?</b></summary>

플래시 전 `core/device_guard.py`가 Fastboot에서 `product`와 `unlocked`를, ADB에서 `ro.product.device`와 `ro.mi.os.version.incremental`을 검사하여 불일치 시 즉시 중단합니다.
</details>

<details>
<summary><b>Debloat가 시스템 업데이터, 전화, Play 스토어를 망가뜨리나요?</b></summary>

아니요. `config/debloat.keep`이 `com.xiaomi.discover`, 전화, 메시지, 갤러리, 카메라, 보안, `com.android.vending`, `com.google.android.gms`를 보호하며 `--debloat-restore`로 언제든 복원할 수 있습니다.
</details>
