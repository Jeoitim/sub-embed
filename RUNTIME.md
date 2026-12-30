# Runtime & Built-in Presets Downloads / 运行底座与配套预设下载目录

**SubEmbed** follows the **BYOR (Bring Your Own Runtime)** principle: the Core zip (`SubEmbed_v1.1.1_Portable-Core.zip`) is a pure GUI shell (`SubEmbed.exe`, `assets/`, `i18n/`), while the Runtime bundle pairs **`components/`** with matching **`presets/builtin/`** so built-in presets always stay 100% compatible with the shipped plugins.

- **Regular users**: Download the recommended **Official Runtime Bundle** below (via the app's one-click button or manually here) and extract it into your `SubEmbed/` root directory. It never overwrites `SubEmbed.exe`, `assets/`, `i18n/`, or `presets/user/`.
- **Power users**: Place your own `ffmpeg.exe` and `vapoursynth/` (both R7x and R80+ `Lib/site-packages/vapoursynth/vspipe.exe` layouts are supported) into `components/` — no `runtime.json` required.

---

## Latest Recommended Bundle / 最新官方推荐底座

| Bundle Version | Hosted Release | Download | Size | SHA256 |
| --- | --- | --- | --- | --- |
| **2026.12.31** | [`v1.1.1`](https://github.com/Jeoitim/sub-embed/releases/tag/v1.1.1) | [SubEmbed_Runtime_2026.12.31.zip](https://github.com/Jeoitim/sub-embed/releases/download/v1.1.1/SubEmbed_Runtime_2026.12.31.zip) | 169.99 MB | `078AABA76FCAFC9C2ABB617B228BB9656DFDC5698189562308068FD52906AEF9` |

> **Breaking Change / 重要变更**: Starting with **`2026.12.31` (VapourSynth Core R83)**, **`assrender` integration has been removed** (R83 dropped API 3 and upstream `AmusementClub/assrender` has no API 4 plans; official `Subtext 7.0` natively renders `libass` subtitles on API 4 and `VSFilterMod` stays supported via `avscompat`). **If you require `assrender`, download the previous bundle `2026.12.30` (VapourSynth Core R79) below.**

### Verified Component Versions (`2026.12.31`)

| Component | Version | Notes |
| --- | --- | --- |
| **FFmpeg** | `9.1 full_build` (gyan.dev) | Upgraded audio/video encoder & muxer |
| **VapourSynth** | `Core R83` (API R4.3) | Modern API 4-only runtime (`vspipe.exe` in `Lib/site-packages/vapoursynth/`) |
| **Embedded Python** | `Python 3.12.10` | Portable embeddable build (`mvsfunc`, `vsutil` included) |
| **Built-in Presets** | 7 official presets | Bundled under `presets/builtin/` (English default + `zh`, `Subtext` + `VSFilterMod`) |
| **Native API 4 Plugins** | Auto-loaded (`Lib/site-packages/vapoursynth/plugins/`) | `vapoursynth-ffms2 5.4.0`, `vapoursynth-subtext 7.0`, `vapoursynth-fmtconv 31`, `vapoursynth-cas 3.0`, `vapoursynth-mvtools 29`, `vapoursynth-bm3d 12.0`, `vapoursynth-znedi3 3.3` (+ `nnedi3_weights.bin`), `L-SMASH-Works r1310.0.0.0`, `avscompat.dll` |
| **AviSynth+ Plugins** | `plugins/avs/` (via `avscompat`) | `neo_f3kdb r11`, `Asd-g/VSFilterMod 2.5.8.94` |
| **Removed** | `assrender` | Dropped in `2026.12.31`; use `2026.12.30` if needed |

All 5 real end-to-end encode checks (`Subtext`, `VSFilterMod` via `avscompat`, `deband` + `CAS` + `MVTools` + `ZNEDI3` + flip, `BM3D`, and `L-SMASH-Works`) passed directly against the extracted `SubEmbed_Runtime_2026.12.31.zip`.

---

## Previous / Legacy Bundle / 历史版本底座（保留 `assrender`）

Use this bundle **only if you specifically require `assrender`**.

| Bundle Version | Hosted Release | Download | Size | SHA256 | Notes |
| --- | --- | --- | --- | --- | --- |
| `2026.12.30` | [`v1.1.0`](https://github.com/Jeoitim/sub-embed/releases/tag/v1.1.0) | [SubEmbed_Runtime_2026.12.30.zip](https://github.com/Jeoitim/sub-embed/releases/download/v1.1.0/SubEmbed_Runtime_2026.12.30.zip) | 215.06 MB | `903BD118CE400EEBBCEF0AF7D2F2CBF0D9BED692A841935B691200A71F27534E` | VapourSynth Core R79 (API 4 / API 3); last bundle including `assrender` |

---

## Manual Deployment / 手动部署说明

1. Download `SubEmbed_Runtime_2026.12.31.zip` from the table above (standard `.zip`).
2. Extract its contents directly into your `SubEmbed/` root directory (contains `components/` and `presets/builtin/`; never touches `presets/user/`):

```text
SubEmbed/
├── components/
│   ├── runtime.json          # {"runtime_version":"2026.12.31"}
│   ├── ffmpeg.exe
│   └── vapoursynth/
│       ├── vspipe.bat
│       ├── python.exe
│       ├── plugins/
│       │   └── avs/          # neo-f3kdb.dll, VSFilterMod.dll
│       └── Lib/site-packages/vapoursynth/
│           ├── vspipe.exe
│           └── plugins/      # 8 native API 4 plugins + avscompat.dll
└── presets/
    └── builtin/              # 7 matching official presets
```

3. Return to SubEmbed and click **Refresh Detection**.

---

## Maintainer Packaging / 维护者打包说明

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -BuildRuntime -RuntimeVersion 2026.12.31
```

Upload `outputs/SubEmbed_Runtime_<RuntimeVersion>.zip` to the corresponding Core release, update the table above, and sync `RECOMMENDED_RUNTIME_VERSION` / `RUNTIME_DOWNLOAD_URL` in [runtime_manager.py](runtime_manager.py).
