# Language Packs / 多语言包目录 (`i18n/`)

**English (`en`)** is the built-in default language for both **SubEmbed** and its official presets. On first launch, the application automatically detects your OS locale and selects the best matching language pack (falling back to English if none matches). Once you choose a language in **Settings → Appearance & Language**, your preference is remembered.

## Adding or Updating a Language (Zero Code Changes)

SubEmbed dynamically scans this directory for `sub_embed_<locale>.qm` and `sub_embed_<locale>.ts` files (compiled `.qm` takes precedence when both exist for the same locale; legacy `fast_embed_sub_<locale>.*` names are also detected as a fallback):

1. Copy `sub_embed_zh_CN.ts` (or generate a fresh template with `pyside6-lupdate`) and rename it to match your locale code, for example:
   - `sub_embed_ja_JP.ts` (日本語)
   - `sub_embed_zh_TW.ts` (繁體中文)
   - `sub_embed_fr_FR.ts` (Français)
2. Translate the `<translation>` entries (remove `type="unfinished"` once completed).
3. Drop the `.ts` file directly into `i18n/` (or compile it to `.qm` via `pyside6-lrelease`).
4. Click the refresh button beside the **Language** dropdown in **Settings** — the new language appears immediately with no code edits or rebuild required.

### Matching Preset Translations

Presets should be written in **English** by default (no `locales` block needed for English). To localize a preset for another language, add a matching key under `locales:` using either the full locale code (e.g. `zh_CN`, `ja_JP`) or its base language code (e.g. `zh`, `ja`).

---

## 简体中文说明

**英语（`en`）** 是 **SubEmbed** 主程序与官方内置预设的默认语言。首次启动时程序会自动检测系统语言并匹配 `i18n/` 中已有的语言包（未匹配时回退至英语）；在 **设置 → 外观与语言** 中手动切换后会记住你的选择。

- **新增或更新语言无需修改任何代码**：只需将 `sub_embed_<locale>.ts`（可直接编辑加载）或编译后的 `.qm` 文件放入 `i18n/` 目录，在设置页点击刷新图标即可发现并切换。
- **同语言同时存在 `.ts` 和 `.qm` 时**：优先加载编译后的 `.qm`；同时兼容旧前缀 `fast_embed_sub_<locale>.*`。
- **与预设翻译对应**：建议预设默认使用英文编写（无需 `locales.en`），如需提供中文/其他语言界面，在 YAML 的 `locales:` 下填入对应的 `<locale>`（如 `zh_CN`）或基础语言码（如 `zh`）即可自动匹配。
