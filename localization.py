"""Decoupled Qt translation discovery, loading, and preset locale resolution.

English (``"en"``) is the built-in default language for both the application and
presets.  Additional UI languages are discovered dynamically from ``i18n/``
(supporting both compiled ``fast_embed_sub_<locale>.qm`` and editable
``fast_embed_sub_<locale>.ts`` files), so translators can add or update a
language by dropping a single file into ``i18n/`` with zero code changes.
"""

from __future__ import annotations

import html
import os
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QLocale, QObject, QTranslator, Signal

DEFAULT_LANGUAGE = "en"
_FILE_PREFIX = "sub_embed_"
_LEGACY_FILE_PREFIX = "fast_embed_sub_"
_SKIP_TRANSLATION_TYPES = {"unfinished", "vanished", "obsolete"}


@dataclass(frozen=True)
class LanguageInfo:
    """Metadata describing an available application language."""

    code: str
    display_name: str
    source_path: Path | None
    format: str  # "builtin" | "qm" | "ts"


def application_dir() -> Path:
    """Return the source or frozen application directory."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def normalize_locale_code(code: str) -> str:
    """Normalize a locale identifier (e.g. ``zh-cn`` -> ``zh_CN``, ``en`` -> ``en``)."""
    cleaned = str(code or "").strip().replace("-", "_")
    if not cleaned:
        return ""
    parts = [p for p in cleaned.split("_") if p]
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0].lower()
    lang = parts[0].lower()
    rest = [parts[1].upper()] if len(parts[1]) == 2 else [parts[1].capitalize()]
    if len(parts) > 2:
        rest.extend(p.upper() if len(p) == 2 else p for p in parts[2:])
    return "_".join([lang, *rest])


class TsTranslator(QTranslator):
    """Lightweight runtime translator loading Qt ``.ts`` XML files directly.

    Allows contributors to drop a single ``.ts`` file into ``i18n/`` and switch
    to it immediately without installing Qt Linguist / ``lrelease``.
    """

    def __init__(self, ts_path: Path, parent: QObject | None = None):
        super().__init__(parent)
        self._messages: dict[tuple[str, str], str] = {}
        self._loaded = False
        self._load_ts(ts_path)

    def _load_ts(self, ts_path: Path) -> None:
        try:
            tree = ET.parse(os.fspath(ts_path))
            root = tree.getroot()
        except (ET.ParseError, OSError):
            return

        messages: dict[tuple[str, str], str] = {}
        for ctx in root.findall("context"):
            name_el = ctx.find("name")
            if name_el is None or not name_el.text:
                continue
            context_name = name_el.text
            for msg in ctx.findall("message"):
                src_el = msg.find("source")
                tr_el = msg.find("translation")
                if src_el is None or tr_el is None:
                    continue
                if tr_el.attrib.get("type") in _SKIP_TRANSLATION_TYPES:
                    continue
                source_text = src_el.text or ""
                translated_text = tr_el.text or ""
                if source_text and translated_text:
                    messages[(context_name, source_text)] = translated_text

        self._messages = messages
        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def isEmpty(self) -> bool:
        return not bool(self._messages)

    def translate(self, context, sourceText, disambiguation=None, n=-1) -> str | None:
        return self._messages.get((context, sourceText), None)


def _extract_locale_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    for prefix in (_FILE_PREFIX, _LEGACY_FILE_PREFIX):
        if stem.startswith(prefix):
            return normalize_locale_code(stem[len(prefix):])
    return ""


def _native_display_name(code: str) -> str:
    locale = QLocale(code)
    native = locale.nativeLanguageName().strip() if locale.language() != QLocale.Language.C else ""
    return native or code


def discover_languages(base_dir: Path | None = None) -> list[LanguageInfo]:
    """Scan ``i18n/`` for available ``.qm`` and ``.ts`` packs plus built-in English.

    Prefers compiled ``.qm`` over ``.ts`` when both exist for the same locale.
    """
    i18n_path = (base_dir or application_dir()) / "i18n"
    found: dict[str, tuple[Path, str]] = {}

    if i18n_path.is_dir():
        # Scan legacy prefix then new prefix, and .ts before .qm so sub_embed_*.qm wins.
        for prefix in (_LEGACY_FILE_PREFIX, _FILE_PREFIX):
            for ext, fmt in ((".ts", "ts"), (".qm", "qm")):
                for file_path in sorted(i18n_path.glob(f"{prefix}*{ext}")):
                    code = _extract_locale_from_filename(file_path.name)
                    if not code or code == DEFAULT_LANGUAGE:
                        continue
                    found[code] = (file_path, fmt)

    raw_items: list[tuple[str, str, Path, str]] = []
    for code in sorted(found.keys()):
        file_path, fmt = found[code]
        raw_items.append((code, _native_display_name(code), file_path, fmt))

    # Disambiguate duplicate native language names (e.g. zh_CN vs zh_TW if identical)
    name_counts: dict[str, int] = {}
    for _, display, _, _ in raw_items:
        name_counts[display] = name_counts.get(display, 0) + 1

    languages = [
        LanguageInfo(code=DEFAULT_LANGUAGE, display_name="English", source_path=None, format="builtin")
    ]
    for code, display, file_path, fmt in raw_items:
        final_display = f"{display} ({code})" if name_counts.get(display, 0) > 1 else display
        languages.append(
            LanguageInfo(code=code, display_name=final_display, source_path=file_path, format=fmt)
        )
    return languages


def resolve_language_code(requested: str | None, available: list[LanguageInfo]) -> str:
    """Resolve a requested locale code against discovered languages (fallback: ``en``)."""
    if not requested:
        return DEFAULT_LANGUAGE
    norm_req = normalize_locale_code(requested)
    if not norm_req:
        return DEFAULT_LANGUAGE

    # 1. Exact case-insensitive normalized match
    lower_map = {lang.code.lower(): lang.code for lang in available}
    if norm_req.lower() in lower_map:
        return lower_map[norm_req.lower()]

    # 2. Base-language match (e.g. "zh" -> "zh_CN", "en_US" -> "en")
    base_req = norm_req.split("_", 1)[0].lower()
    for lang in available:
        if lang.code.split("_", 1)[0].lower() == base_req:
            return lang.code

    return DEFAULT_LANGUAGE


def detect_system_language(available: list[LanguageInfo]) -> str:
    """Detect the best matching available language for the OS locale (fallback: ``en``)."""
    system_locale = QLocale.system().name()
    return resolve_language_code(system_locale, available)


def resolve_preset_locale(metadata: dict | None, locale_code: str) -> dict:
    """Look up preset localization metadata matching ``locale_code``.

    Checks exact normalized code (e.g. ``zh_cn``) first, then base language
    (e.g. ``zh``). Returns ``{}`` when absent so presets written in the default
    language (English) need no ``locales`` block at all.
    """
    if not isinstance(metadata, dict):
        return {}
    locales = metadata.get("locales")
    if not isinstance(locales, dict):
        return {}
    norm_target = normalize_locale_code(locale_code).lower()
    if not norm_target:
        return {}

    norm_map = {
        normalize_locale_code(k).lower(): v
        for k, v in locales.items()
        if isinstance(k, str) and isinstance(v, dict)
    }
    if norm_target in norm_map:
        return norm_map[norm_target]

    base_target = norm_target.split("_", 1)[0]
    if base_target in norm_map:
        return norm_map[base_target]

    return {}


class TranslationManager(QObject):
    """Own the active QTranslator/TsTranslator and discover languages dynamically."""

    language_changed = Signal(str)

    def __init__(self, app, language: str | None = None, base_dir: Path | None = None):
        super().__init__(app)
        self._app = app
        self._base_dir = base_dir
        self._translator: QTranslator | None = None
        self._languages: list[LanguageInfo] = discover_languages(base_dir)
        self._language = ""

        initial = (
            detect_system_language(self._languages)
            if not language
            else resolve_language_code(language, self._languages)
        )
        if not self.set_language(initial):
            self.set_language(DEFAULT_LANGUAGE)

    @property
    def language(self) -> str:
        return self._language

    def i18n_dir(self) -> Path:
        return (self._base_dir or application_dir()) / "i18n"

    def available_languages(self, refresh: bool = False) -> list[LanguageInfo]:
        if refresh:
            self._languages = discover_languages(self._base_dir)
        return list(self._languages)

    def set_language(self, language: str) -> bool:
        self._languages = discover_languages(self._base_dir)
        resolved = resolve_language_code(language, self._languages)
        if resolved == self._language:
            return True

        lang_info = next((item for item in self._languages if item.code == resolved), None)
        translator: QTranslator | None = None

        if resolved != DEFAULT_LANGUAGE:
            if lang_info is None or lang_info.source_path is None:
                return False
            if lang_info.format == "qm":
                candidate = QTranslator(self)
                if not candidate.load(os.fspath(lang_info.source_path)):
                    candidate.deleteLater()
                    return False
                translator = candidate
            elif lang_info.format == "ts":
                candidate_ts = TsTranslator(lang_info.source_path, self)
                if not candidate_ts.is_loaded:
                    candidate_ts.deleteLater()
                    return False
                translator = candidate_ts
            else:
                return False

        self._language = resolved
        old_translator = self._translator
        self._translator = translator
        if old_translator is not None:
            self._app.removeTranslator(old_translator)
            old_translator.deleteLater()
        if translator is not None:
            self._app.installTranslator(translator)

        QLocale.setDefault(QLocale(resolved))
        self.language_changed.emit(resolved)
        return True


def translate_log_event(event, **param_overrides) -> str:
    """Translate a structured engine log event at presentation time."""
    messages = {
        "warn_no_ffmpeg": QCoreApplication.translate(
            "TranscodeLog",
            "<b>[Warning]</b> Runtime components are missing (components/ffmpeg.exe not found). Please complete or restore the Runtime package.",
        ),
        "sys_runtime_ready": QCoreApplication.translate(
            "TranscodeLog",
            "[System] Runtime components verified and ready ({version}).",
        ),
        "sys_vs_registered": QCoreApplication.translate(
            "TranscodeLog",
            "[System] Registered the portable VapourSynth Python runtime mapping.",
        ),
        "queue_task_added": QCoreApplication.translate(
            "TranscodeLog", "<b>[Queue]</b> Task added: {video} ({preset})"
        ),
        "task_start": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Encoding started..."
        ),
        "task_cmd": QCoreApplication.translate("TranscodeLog", "<b>[{video}]</b> Command: {cmd}"),
        "sys_vs_loaded": QCoreApplication.translate(
            "TranscodeLog", "[System] Loaded portable VapourSynth runtime: {dir}"
        ),
        "queue_finished": QCoreApplication.translate(
            "TranscodeLog", "<b>[Queue]</b> All tasks completed"
        ),
        "sys_cleaned_temp": QCoreApplication.translate(
            "TranscodeLog", "[System] Removed temporary Vpy file: {filename}"
        ),
        "queue_cleared": QCoreApplication.translate(
            "TranscodeLog", "<b>[Queue]</b> Task queue cleared"
        ),
        "task_deleted_unfinished": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Removed incomplete file: {filename}"
        ),
        "task_delete_failed": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Failed to remove file: {error}"
        ),
        "task_cancelled": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Task cancelled"
        ),
        "task_success": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Encoding completed"
        ),
        "task_failed": QCoreApplication.translate(
            "TranscodeLog", "<b>[{video}]</b> Encoding failed (exit code: {exit_code})"
        ),
    }

    if not event.translatable:
        return html.escape(event.message_key)

    message = messages.get(event.message_key, event.message_key)
    params = {**event.params, **param_overrides}
    safe_params = {key: html.escape(str(value)) for key, value in params.items()}
    try:
        return message.format(**safe_params)
    except (KeyError, ValueError):
        return message


def translate_engine_error(error) -> str:
    """Translate a structured EngineError without coupling the engine to Qt text."""
    messages = {
        "preset_vpy_syntax_error": QCoreApplication.translate(
            "EngineError",
            "The compiled Vpy script for preset [{preset}] contains a syntax error.\n"
            "Error: {error} (line {line})\n"
            "Code: {code}",
        ),
        "preset_not_found": QCoreApplication.translate("EngineError", "Preset not found: {preset}"),
        "unsupported_placeholder": QCoreApplication.translate(
            "EngineError", "Unsupported placeholder: {placeholder}"
        ),
        "runtime_not_ready": QCoreApplication.translate(
            "EngineError",
            "Runtime components are missing ({missing}). Please download the official Runtime package or place ffmpeg.exe and vapoursynth/vspipe.exe into components/.",
        ),
        "preset_requires_update": QCoreApplication.translate(
            "EngineError",
            "Preset [{preset}] requires a newer version of SubEmbed (schema v{schema_version}, supported v{supported_schema}, min Core {min_core_version}). Please update the application and try again.",
        ),
    }
    message_key = getattr(error, "message_key", None)
    if message_key not in messages:
        return str(error)
    params = getattr(error, "params", {})
    try:
        return messages[message_key].format(**params)
    except (KeyError, ValueError):
        return messages[message_key]
