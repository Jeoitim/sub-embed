# Runtime & Built-in Presets Downloads / 运行底座与配套预设下载目录

**SubEmbed** follows the **BYOR (Bring Your Own Runtime)** principle: the Core zip (`SubEmbed_v1.1.0_Portable-Core.zip`) is a pure GUI shell (`SubEmbed.exe`, `assets/`, `i18n/`), while the Runtime bundle pairs **`components/`** with matching **`presets/builtin/`** so built-in presets always stay 100% compatible with the shipped plugins.

- **Regular users**: Download the recommended **Official Runtime Bundle** below (via the app's one-click button or manually here) and extract it into your `SubEmbed/` root directory. It never overwrites `SubEmbed.exe`, `assets/`, `i18n/`, or `presets/user/`.
- **Power users**: Place your own `ffmpeg.exe` and `vapoursynth/` (both R7x and R80+ `Lib/site-packages/vapoursynth/vspipe.exe` layouts are supported) into `components/` — no `runtime.json` required.

---

## Latest Recommended Bundle / 最新官方推荐底座

| Bundle Version | Hosted Release | Download | Size | SHA256 |
| --- | --- | --- | --- | --- |
| **2026.12.30** | [`v1.1.0`](https://github.com/Jeoitim/sub-embed/releases/tag/v1.1.0) | [SubEmbed_Runtime_2026.12.30.zip](https://github.com/Jeoitim/sub-embed/releases/download/v1.1.0/SubEmbed_Runtime_2026.12.30.zip) | 215.06 MB | `903BD118CE400EEBBCEF0AF7D2F2CBF0D9BED692A841935B691200A71F27534E` |

### Verified Component Versions (`2026.12.30`)

| Component | Version | Notes |
| --- | --- | --- |
| **FFmpeg** | `9.1 full_build` (gyan.dev) | Upgraded from `7.1.1` |
| **VapourSynth** | `Core R79` (API R4.2 / R3.6) | Upgraded from `R77`; last official release retaining API 3 compatibility |
| **Embedded Python** | `Python 3.12.10` | Portable embeddable build (`mvsfunc`, `vsutil` included) |
| **Built-in Presets** | 7 official presets | Bundled under `presets/builtin/` (English default + `zh` locale) |
| **Filter Plugins** | 18 DLLs + `nnedi3_weights.bin` | `ffms2`, `vslsmashsource`, `subtext`, `assrender`, `VSFilterMod`, `BM3D`, `CAS`, `libmvtools`, `neo-f3kdb`, `vsznedi3`, `fmtconv`, `avscompat`, `fftw3*` |

---

## VapourSynth R83 Compatibility Evaluation (2026-12-30)

We tested **VapourSynth Core R83** (`API R4.3`) with the latest 2026 plugin builds before choosing `Core R79`:

| Plugin | Latest R83 Option | Status on R83 | Notes |
| --- | --- | --- | --- |
| `ffms2` | `vapoursynth-ffms2 5.4.0` (PyPI API 4) | Pass | Auto-loaded |
| `subtext` | `vapoursynth-subtext 7.0` (PyPI API 4) | Pass | Auto-loaded |
| `fmtconv` | `vapoursynth-fmtconv 31` (PyPI API 4) | Pass | Auto-loaded |
| `cas` | `vapoursynth-cas 3.0` (PyPI API 4) | Pass | Auto-loaded |
| `mvtools` | `vapoursynth-mvtools 29` (PyPI API 4) | Pass | Auto-loaded |
| `bm3d` | `vapoursynth-bm3d 12.0` (PyPI API 4) | Pass | Auto-loaded |
| `znedi3` | `vapoursynth-znedi3 3.3` (PyPI API 4) | Pass | Auto-loaded |
| `lsmas` | `L-SMASH-Works r1310.0.0.0` (native API 4) | Pass | Auto-loaded |
| `neo_f3kdb` | `neo_f3kdb r11` (AviSynth+ via `avscompat`) | Pass | Requires `core.avs.neo_f3kdb` fallback |
| `VSFilterMod` | `Asd-g/VSFilterMod 2.5.8.94` (AviSynth+ via `avscompat`) | Pass | Requires `core.avs.TextSubMod` fallback |
| **`assrender`** | `AmusementClub 0.38.4` (API 3) / `pinterf 0.37` (links `AviSynth.dll`) | **Fail** | Neither loads under R83 (`avscompat` error 126 for `pinterf`) |

Because **10/11** plugins work on R83 and **only `assrender`** lacks an R83-compatible build, the official `2026.12.30` bundle stays on **VapourSynth Core R79** (where all **11/11** plugins pass real encode tests), while templates already include `core.assrender.TextSub` and AviSynth+ fallback logic ready for a future R83 migration once `assrender` ships an API 4 build.

---

## Manual Deployment / 手动部署说明

1. Download `SubEmbed_Runtime_2026.12.30.zip` from the table above (standard `.zip`).
2. Extract its contents directly into your `SubEmbed/` root directory (contains `components/` and `presets/builtin/`; never touches `presets/user/`):

```text
SubEmbed/
├── components/
│   ├── runtime.json          # {"runtime_version":"2026.12.30"}
│   ├── ffmpeg.exe
│   └── vapoursynth/
│       ├── vspipe.bat
│       ├── python.exe
│       ├── plugins/
│       └── Lib/site-packages/vapoursynth/
│           ├── vspipe.exe
│           └── plugins/
└── presets/
    └── builtin/              # 7 matching official presets
```

3. Return to SubEmbed and click **Refresh Detection**.

---

## Maintainer Packaging / 维护者打包说明

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -BuildRuntime -RuntimeVersion 2026.12.30
```

Upload `outputs/SubEmbed_Runtime_<RuntimeVersion>.zip` to the corresponding Core release, update the table above, and sync `RECOMMENDED_RUNTIME_VERSION` / `RUNTIME_DOWNLOAD_URL` in [runtime_manager.py](runtime_manager.py).
