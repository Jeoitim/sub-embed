<div align="center">
  <img src="assets/icon.png" alt="SubEmbed 应用图标" width="96">
  <h1 align="center">SubEmbed</h1>
  <p><strong>轻量、高效、纯绿色便携的 Windows 视频字幕压制工具</strong></p>
  <p><a href="README.md">English</a> | 简体中文</p>
</div>

**SubEmbed** 是一款**纯绿色便携**的视频字幕压制工具，基于 **PySide6** 和 **FFmpeg** 构建，采用 Fluent 风格界面。通过拖拽视频、选择字幕和压制预设，即可完成硬字幕嵌入与视频转码。

**目前仅支持 64 位 Windows。** 无需安装向导、不写注册表卸载项、不污染系统环境。

**[下载最新版本 (v1.1.1)](https://github.com/Jeoitim/sub-embed/releases/latest)** · **[运行底座与预设下载目录 (RUNTIME.md)](RUNTIME.md)** · [查看所有发布](https://github.com/Jeoitim/sub-embed/releases)

## 界面预览

| 主页 | 参数调节页 |
| :---: | :---: |
| ![SubEmbed 主页：视频与字幕源、输出目录、封装格式与压制预设](assets/screenshots/home-zh.png) | ![SubEmbed 参数调节页：字幕渲染引擎、几何变换、缩放与画质优化](assets/screenshots/preset-settings-zh.png) |

## 目录结构（三层解耦架构）

SubEmbed 将 **主程序壳**、**运行底座 + 配套内置预设** 与 **个人预设生态** 彻底解耦：

```text
SubEmbed/
├── SubEmbed.exe             # [Core] 纯 GUI 主程序（高频更新）
├── assets/                  # [Core] 图标与静态资源
├── i18n/                    # [Core/Community] 解耦语言包目录（放 .ts / .qm 即刻生效）
├── presets/
│   ├── builtin/             # [Runtime] 随运行底座配套发布的官方预设（确保与插件兼容）
│   ├── user/                # [Presets] 用户自建/导入预设（覆盖升级绝不覆盖）
│   └── components/          # [Presets] 预设专属隔离滤镜目录（按预设名隔离）
└── components/              # [Runtime] 运行底座（BYOR：可用官方懒人包，也可完全自维护）
    ├── runtime.json         # 可选：标识官方整合包版本（如 {"runtime_version":"2026.12.31"}）
    ├── ffmpeg.exe           # FFmpeg 可执行文件
    └── vapoursynth/
        ├── vspipe.bat
        ├── plugins/
        └── Lib/site-packages/vapoursynth/vspipe.exe
```

## 下载、首次部署与覆盖升级

### 首次使用

1. 前往 [GitHub Releases](https://github.com/Jeoitim/sub-embed/releases/latest) 下载轻量的 `SubEmbed_v1.1.1_Portable-Core.zip` 并解压，得到 `SubEmbed/` 文件夹。
2. 双击运行 `SubEmbed.exe`。如果 `components/` 中缺少 `ffmpeg.exe` 或 `vspipe.exe`，软件会弹出引导并提供两种方式：
   - **一键下载官方懒人底座**：后台自动下载推荐的 `.zip` 底座包（含 `components/` 与配套 `presets/builtin/`），校验完整性并自动部署（零外部依赖，无需 `7z.exe`）。
   - **手动下载或自备运行底座（BYOR）**：前往 [RUNTIME.md](RUNTIME.md) 下载官方底座包并解压到 `SubEmbed/` 根目录，或者**直接把你自己维护的 `ffmpeg.exe` 和 `vapoursynth/` 放进 `components/`**（无需 `runtime.json`），软件同样直接放行。

> **说明（`2026.12.31` / VapourSynth R83）**：最新官方底座基于 **VapourSynth Core R83（API 4）**，已放弃 `assrender` 集成（默认使用原生 `libass` 引擎 `Subtext`，并通过 `avscompat` 保留 `VSFilterMod`）。如需继续使用 `assrender`，请前往 [RUNTIME.md](RUNTIME.md) 下载上一版底座 **`2026.12.30`（VapourSynth Core R79）**。

### 后续升级 Core 主程序

- 打开 **设置 → 运行底座与更新**，点击 **“检查更新”**（手动触发，不弹窗打扰）。
- 发现新版后，下载新版 `Portable-Core.zip`，将包内 `SubEmbed/` 里的文件**覆盖**到现有根目录即可。
- 您的 **`components/` 运行底座**、**`presets/builtin/`** 与 **`presets/user/` 个人预设** 均会被完整保留。

---

## 🌐 多语言与解耦语言包

- **默认语言为英语（`en`）**：首次启动时自动检测操作系统语言并匹配 `i18n/` 中的语言包（未匹配时回退至英语）；在 **设置 → 外观与语言** 切换后自动记住选择。
- **零代码贡献翻译**：只需把 `sub_embed_<locale>.ts`（可直接加载）或编译后的 `.qm` 文件放入 `i18n/`，在设置页点击刷新图标即可发现并切换，详见 [i18n/README.md](i18n/README.md)。

---

## 📖 快速开始

1. 解压 `Portable-Core.zip`，启动 `SubEmbed.exe`，按提示完成一次性 Runtime 部署。
2. 将视频拖入软件，自动识别同目录同名 `.srt` / `.ass` / `.ssa` 字幕。
3. 选择官方预设（`presets/builtin/`），或点击主页“打开用户预设目录”向 `presets/user/` 拖入社区预设（同名时 `user/` 优先于 `builtin/`）。
4. 点击“加入任务队列”，在“任务队列”页查看进度或取消任务。

---

## 🛠️ 预设编写指南

鼓励预设作者**默认使用英文编写预设**（默认语言无需写 `locales` 区块），如需提供中文或其他语言翻译，在 YAML 的 `locales:` 中按语言码（如 `zh`、`ja_JP`）补充即可：

👉 **[预设文件编写指南 (简体中文)](presets/document.md)**  
👉 **[Preset Writing Guide (English)](presets/document_en.md)**

---

## 💻 开发者与打包说明

### 核心模块
* **[runtime_manager.py](runtime_manager.py)**：BYOR 运行底座检测（存在即放行，`runtime.json` 仅标识官方整合包）、R7x/R80+ 双路径 `vspipe.exe` 探测、安全的复合 `.zip` 解压（仅允许写入 `components/` 与 `presets/builtin/`）与手动更新检查（过滤 `runtime-*` tag）。
* **[localization.py](localization.py)**：动态扫描 `i18n/`（支持 `.qm` 与直接加载 `.ts` 的 `TsTranslator`）、系统语言探测与 `resolve_preset_locale`。
* **[preset_parser.py](preset_parser.py)**：解析 YAML 参数、`schema_version` 与 `min_core_version` 契约。
* **[engine.py](engine.py)**：队列调度与压制引擎，严格从 `components/` 读取 `ffmpeg.exe` 与 `vspipe.exe`，双轨扫描 `presets/builtin/` 与 `presets/user/`。
* **[gui.py](gui.py)**：主窗口、统一 **设置** 页（外观主题、语言、运行底座、检查更新、关于与依赖）、Runtime 弹窗与多语言实时切换。

### 构建与发布 (`build.ps1`)
已完全移除 NSIS 安装包体系：
* **Core 纯壳包（默认）**：`pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Version 1.1.1`
  输出 `outputs/SubEmbed_v1.1.1_Portable-Core.zip`（仅含 `SubEmbed/SubEmbed.exe`、`assets/`、`i18n/`，自动编译 `i18n/sub_embed_*.ts`，**不含** `components/` 与 `presets/`）。
* **Runtime + 配套内置预设包（可选）**：`pwsh -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -BuildRuntime -RuntimeVersion 2026.12.31`
  将本地 `components/` 与配套 `presets/builtin/` 一同打包为 `outputs/SubEmbed_Runtime_2026.12.31.zip` 并更新 `components/runtime.json`。上传至对应 Release 后更新 [RUNTIME.md](RUNTIME.md) 索引即可。
* **CI/CD**：推送 `v*` tag 后，GitHub Actions 自动构建、校验并发布 `Portable-Core.zip` 至 GitHub Releases。
