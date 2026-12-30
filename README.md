<div align="center">
  <img src="assets/icon.png" alt="SubEmbed app icon" width="96">
  <h1 align="center">SubEmbed</h1>
  <p><strong>Lightweight, fast, and pure portable subtitle embedding tool for Windows</strong></p>
  <p>English | <a href="README_ZH.md">简体中文</a></p>
</div>

**SubEmbed** is a **pure portable** video subtitle embedding and transcoding tool built on **PySide6** and **FFmpeg** with a Fluent-style interface. Drag in a video, pick subtitles and a preset, and encode with zero installer or registry footprint.

**Currently supports 64-bit Windows only.**

**[Download latest release (v1.1.1)](https://github.com/Jeoitim/sub-embed/releases/latest)** · **[Runtime & Presets Downloads (RUNTIME.md)](RUNTIME.md)** · [All releases](https://github.com/Jeoitim/sub-embed/releases)

## Screenshots

| Home | Preset Parameters |
| :---: | :---: |
| ![SubEmbed Home: video and subtitle inputs, output folder, container format, and encoding preset](assets/screenshots/home.png) | ![SubEmbed Preset Parameters: subtitle renderer, geometry, resize, and enhancement controls](assets/screenshots/preset-settings.png) |

## Directory Layout (3-Layer Decoupled Architecture)

SubEmbed cleanly separates the GUI shell, the Runtime + matching built-in presets, and your personal presets:

```text
SubEmbed/
├── SubEmbed.exe             # [Core] Pure GUI shell (updated frequently)
├── assets/                  # [Core] Icons and static assets
├── i18n/                    # [Core/Community] Decoupled language packs (.ts / .qm)
├── presets/
│   ├── builtin/             # [Runtime] Official presets shipped with Runtime (matched to plugins)
│   ├── user/                # [Presets] User/community presets (never overwritten)
│   └── components/          # [Presets] Per-preset isolated filter directory
└── components/              # [Runtime] BYOR runtime (official bundle or self-maintained)
    ├── runtime.json         # Optional manifest identifying official bundle version
    ├── ffmpeg.exe           # FFmpeg binary
    └── vapoursynth/
        ├── vspipe.bat
        ├── plugins/
        └── Lib/site-packages/vapoursynth/vspipe.exe
```

## Download, First-Time Setup, and Upgrading

### First-Time Use

1. Download the lightweight `SubEmbed_v1.1.1_Portable-Core.zip` from [GitHub Releases](https://github.com/Jeoitim/sub-embed/releases/latest) and extract the `SubEmbed/` folder.
2. Launch `SubEmbed.exe`. If `components/ffmpeg.exe` or `vspipe.exe` is missing, you have two choices:
   - **One-Click Official Bundle Download**: Downloads the recommended `.zip` bundle (`components/` + matching `presets/builtin/`), verifies integrity, and deploys it using Python's built-in `zipfile` (no `7z.exe` needed).
   - **Manual Download or Bring Your Own Runtime (BYOR)**: Download the official bundle from [RUNTIME.md](RUNTIME.md) and extract it into `SubEmbed/`, or **drop your own `ffmpeg.exe` and `vapoursynth/` folder into `components/`** — no `runtime.json` required.

> **Note (`2026.12.31` / VapourSynth R83)**: The latest official runtime runs on **VapourSynth Core R83 (API 4)** and drops `assrender` integration (`Subtext` is the default native `libass` renderer; `VSFilterMod` stays supported via `avscompat`). If you specifically need `assrender`, download the previous Runtime **`2026.12.30` (VapourSynth Core R79)** listed in [RUNTIME.md](RUNTIME.md).

### Upgrading Core

- Open **Settings → Runtime and Updates** and click **Check for Updates** (manual check, no intrusive startup popups).
- Download the new `Portable-Core.zip` and overwrite the files inside your existing `SubEmbed/` root directory.
- Your **`components/` runtime**, **`presets/builtin/`**, and **`presets/user/` personal presets** are completely preserved.

---

## 🌐 Decoupled Languages (`i18n/`)

- **English (`en`) is the default language** for both SubEmbed and its official presets.
- On first launch, SubEmbed auto-detects your OS locale and matches available packs in `i18n/` (falling back to English). Manual choices made in **Settings → Appearance and Language** are remembered.
- Contributors can add or update any language by dropping a single `sub_embed_<locale>.ts` (loaded directly) or compiled `.qm` file into `i18n/` — zero code changes required. See [i18n/README.md](i18n/README.md).

---

## 📖 Quick Start

1. Extract `Portable-Core.zip`, launch `SubEmbed.exe`, and deploy/provide the Runtime bundle.
2. Drag in a video file — matching `.srt` / `.ass` / `.ssa` subtitles in the same folder are detected automatically.
3. Choose an official preset (`presets/builtin/`) or drop community `.txt` presets into `presets/user/` (same-name `user/` presets override `builtin/`).
4. Click **Add to Task Queue** and monitor progress or cancel tasks in **Task Queue**.

---

## 🛠️ Preset Writing Guide

Preset authors are encouraged to write presets in **English by default** (no `locales` block needed for English) and add `locales:` entries (e.g. `zh`, `ja_JP`) only for additional languages:

👉 **[Preset Writing Guide (English)](presets/document_en.md)**  
👉 **[预设文件编写指南 (简体中文)](presets/document.md)**

---

## 💻 For Developers

### Key Modules
* **[runtime_manager.py](runtime_manager.py)**: BYOR runtime validation (`runtime.json` informational only), dual R7x/R80+ `vspipe.exe` detection, safe combined `.zip` extraction (`components/` + `presets/builtin/` only), and manual Core update checker (ignores `runtime-*` tags).
* **[localization.py](localization.py)**: Dynamic `i18n/` discovery (`.qm` + direct `.ts` via `TsTranslator`), OS locale detection, and `resolve_preset_locale`.
* **[preset_parser.py](preset_parser.py)**: YAML metadata parsing with `schema_version` / `min_core_version` checks.
* **[engine.py](engine.py)**: Task queue and transcode engine; strictly resolves `ffmpeg.exe` and `vspipe.exe` from `components/`, scans `presets/builtin/` and `presets/user/`.
* **[gui.py](gui.py)**: Main window, unified **Settings** page (Theme, Language, Runtime, Updates, About, Dependencies), Runtime setup dialog, and live UI retranslation.

### Packaging (`build.ps1` & GitHub Actions)
NSIS installer logic has been removed completely:
* **Core build (default)**: `pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Version 1.1.1`
  Produces `outputs/SubEmbed_v1.1.1_Portable-Core.zip` containing only `SubEmbed/SubEmbed.exe`, `SubEmbed/assets/`, and `SubEmbed/i18n/` (compiles all `i18n/sub_embed_*.ts`; excludes `components/` and `presets/`).
* **Runtime + Built-in Presets bundle (optional)**: `pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -BuildRuntime -RuntimeVersion 2026.12.31`
  Packages local `components/` + matching `presets/builtin/` with `runtime.json` into `outputs/SubEmbed_Runtime_2026.12.31.zip`. Upload to the matching release and update [RUNTIME.md](RUNTIME.md).
* **CI/CD**: Pushing a `v*` tag automatically builds, verifies, and publishes `Portable-Core.zip` to GitHub Releases.
