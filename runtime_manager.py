"""Runtime version contract, self-check, one-click deployment, and Core update checking.

All network and archive operations rely exclusively on Python's standard library
(``urllib.request``, ``json``, ``zipfile``) so PySide6.QtNetwork remains excluded
from Nuitka builds and no external 7z binary is required.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QCoreApplication, QThread, Signal

# ---------------------------------------------------------------------------
# Version & Distribution Contract Constants
# ---------------------------------------------------------------------------
APP_VERSION = "1.1.1"
RECOMMENDED_RUNTIME_VERSION = "2026.12.31"
# Backwards-compatibility alias
REQUIRED_RUNTIME_VERSION = RECOMMENDED_RUNTIME_VERSION
GITHUB_REPO = "Jeoitim/sub-embed"

RUNTIME_DOWNLOAD_URL = (
    f"https://github.com/{GITHUB_REPO}/releases/download/"
    f"v{APP_VERSION}/SubEmbed_Runtime_{RECOMMENDED_RUNTIME_VERSION}.zip"
)
RUNTIME_GUIDE_URL = f"https://github.com/{GITHUB_REPO}/blob/master/RUNTIME.md"
RELEASES_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases?per_page=20"
RELEASES_PAGE_URL = f"https://github.com/{GITHUB_REPO}/releases"

RUNTIME_MANIFEST_NAME = "runtime.json"
REQUIRED_RUNTIME_FILES = (
    "ffmpeg.exe",
)
VSPIPE_CANDIDATES = (
    os.path.join("vapoursynth", "vspipe.exe"),
    os.path.join("vapoursynth", "Lib", "site-packages", "vapoursynth", "vspipe.exe"),
)


def find_vspipe_path(bundle_dir: str | os.PathLike) -> str | None:
    """Locate portable ``vspipe.exe`` inside ``components/vapoursynth/`` (supports R7x & R80+ layouts)."""
    components_dir = os.path.abspath(os.path.join(os.fspath(bundle_dir), "components"))
    for rel_path in VSPIPE_CANDIDATES:
        candidate = os.path.join(components_dir, rel_path)
        if os.path.isfile(candidate):
            return os.path.abspath(candidate)
    return None

_REQUEST_TIMEOUT_SEC = 20
_DOWNLOAD_CHUNK_SIZE = 256 * 1024
_USER_AGENT = f"SubEmbed/{APP_VERSION}"


# ---------------------------------------------------------------------------
# Version Parsing & Comparison (CalVer, SemVer, legacy int)
# ---------------------------------------------------------------------------
def parse_version(value) -> tuple[int, ...]:
    """Parse a version string or integer into a comparable tuple of ints.

    Supports SemVer (``"1.0.1"``, ``"v1.2.0"``), CalVer (``"2026.12.30"``),
    and legacy integer values (``1``).
    """
    if isinstance(value, bool) or value is None:
        return ()
    if isinstance(value, int):
        return (value,) if value >= 0 else ()
    text = str(value).strip()
    if not text:
        return ()
    if text[0] in ("v", "V"):
        text = text[1:].strip()
    # Strip pre-release / build metadata for core numeric comparison
    text = re.split(r"[-+]", text, maxsplit=1)[0]
    parts = text.split(".")
    nums: list[int] = []
    for part in parts:
        part = part.strip()
        if not part.isdigit():
            return ()
        nums.append(int(part))
    return tuple(nums)


def is_version_at_least(current, required) -> bool:
    """Return True if ``current`` >= ``required`` using numeric tuple comparison."""
    cur_t = parse_version(current)
    req_t = parse_version(required)
    if not cur_t:
        return False
    if not req_t:
        return True
    max_len = max(len(cur_t), len(req_t))
    cur_padded = cur_t + (0,) * (max_len - len(cur_t))
    req_padded = req_t + (0,) * (max_len - len(req_t))
    return cur_padded >= req_padded


def is_version_newer(candidate, current) -> bool:
    """Return True if ``candidate`` is strictly newer than ``current``."""
    cand_t = parse_version(candidate)
    cur_t = parse_version(current)
    if not cand_t:
        return False
    if not cur_t:
        return True
    max_len = max(len(cand_t), len(cur_t))
    cand_padded = cand_t + (0,) * (max_len - len(cand_t))
    cur_padded = cur_t + (0,) * (max_len - len(cur_t))
    return cand_padded > cur_padded


# ---------------------------------------------------------------------------
# Runtime Self-Check
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class RuntimeStatus:
    """Result of validating the local ``components/`` Runtime directory (BYOR model).

    Any environment containing ``ffmpeg.exe`` and ``vapoursynth/vspipe.exe`` passes
    validation (``ok=True``). ``runtime.json`` is purely informational and identifies
    official recommended bundles.
    """

    ok: bool
    reason: str  # "ok" | "ok_custom" | "ok_outdated_bundle" | "missing_files"
    installed_version: str | None = None
    recommended_version: str = RECOMMENDED_RUNTIME_VERSION
    is_official_bundle: bool = False
    update_recommended: bool = False
    missing_files: list[str] = field(default_factory=list)
    components_dir: str = ""

    @property
    def required_version(self) -> str:
        return self.recommended_version


def check_runtime(bundle_dir: str | os.PathLike) -> RuntimeStatus:
    """Check whether required Runtime binaries exist under ``components/``.

    Follows BYOR (Bring Your Own Runtime): ``runtime.json`` is optional and never
    blocks custom user-maintained environments. Supports both VapourSynth R7x
    (``vapoursynth/vspipe.exe``) and R80+ (``vapoursynth/Lib/site-packages/vapoursynth/vspipe.exe``).
    """
    components_dir = os.path.abspath(os.path.join(os.fspath(bundle_dir), "components"))
    missing: list[str] = []
    for rel_path in REQUIRED_RUNTIME_FILES:
        abs_path = os.path.join(components_dir, rel_path)
        if not os.path.isfile(abs_path):
            missing.append(rel_path.replace("\\", "/"))
    if find_vspipe_path(bundle_dir) is None:
        missing.append("vapoursynth/vspipe.exe")

    if missing:
        return RuntimeStatus(
            ok=False,
            reason="missing_files",
            installed_version=None,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=False,
            update_recommended=False,
            missing_files=missing,
            components_dir=components_dir,
        )

    manifest_path = os.path.join(components_dir, RUNTIME_MANIFEST_NAME)
    if not os.path.isfile(manifest_path):
        return RuntimeStatus(
            ok=True,
            reason="ok_custom",
            installed_version=None,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=False,
            update_recommended=False,
            missing_files=[],
            components_dir=components_dir,
        )

    try:
        with open(manifest_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError, TypeError):
        return RuntimeStatus(
            ok=True,
            reason="ok_custom",
            installed_version=None,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=False,
            update_recommended=False,
            missing_files=[],
            components_dir=components_dir,
        )

    if not isinstance(data, dict) or "runtime_version" not in data:
        return RuntimeStatus(
            ok=True,
            reason="ok_custom",
            installed_version=None,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=False,
            update_recommended=False,
            missing_files=[],
            components_dir=components_dir,
        )

    installed_raw = data.get("runtime_version")
    installed_str = str(installed_raw).strip() if installed_raw is not None else ""
    if not parse_version(installed_str):
        return RuntimeStatus(
            ok=True,
            reason="ok_custom",
            installed_version=None,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=False,
            update_recommended=False,
            missing_files=[],
            components_dir=components_dir,
        )

    if not is_version_at_least(installed_str, RECOMMENDED_RUNTIME_VERSION):
        return RuntimeStatus(
            ok=True,
            reason="ok_outdated_bundle",
            installed_version=installed_str,
            recommended_version=RECOMMENDED_RUNTIME_VERSION,
            is_official_bundle=True,
            update_recommended=True,
            missing_files=[],
            components_dir=components_dir,
        )

    return RuntimeStatus(
        ok=True,
        reason="ok",
        installed_version=installed_str,
        recommended_version=RECOMMENDED_RUNTIME_VERSION,
        is_official_bundle=True,
        update_recommended=False,
        missing_files=[],
        components_dir=components_dir,
    )


# ---------------------------------------------------------------------------
# Safe Runtime Archive Extraction (Zip Slip protection + prefix stripping)
# ---------------------------------------------------------------------------
def _normalize_zip_member_name(name: str) -> str:
    return name.replace("\\", "/").lstrip("/")


_ALLOWED_COMBINED_ROOTS = ("components/", "presets/builtin/")


def safe_extract_runtime_zip(
    zip_path: str | os.PathLike,
    target_dir: str | os.PathLike,
    cancel_check: Callable[[], bool] | None = None,
    progress_callback: Callable[[int, int], None] | None = None,
) -> None:
    """Validate and safely extract a Runtime ``.zip`` archive.

    Supports two archive layouts:
    - **Combined layout** (``components/...`` and/or ``presets/builtin/...``):
      extracted into ``target_dir`` (the application root). Strictly rejects any
      entry outside ``components/`` or ``presets/builtin/`` so Runtime updates
      can never overwrite ``SubEmbed.exe``, ``assets/``, ``i18n/``, or ``presets/user/``.
    - **Legacy flat layout** (``ffmpeg.exe``, ``vapoursynth/...``, ``runtime.json``):
      extracted into ``target_dir / "components"``.

    Enforces Zip Slip path containment and ``testzip()`` integrity verification.
    """
    target_root = Path(target_dir).resolve()
    target_root.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad_file = zf.testzip()
        if bad_file is not None:
            raise ValueError(f"Archive integrity check failed for entry: {bad_file}")

        infos = zf.infolist()
        file_infos = [info for info in infos if not info.is_dir()]
        if not file_infos:
            raise ValueError("Runtime archive is empty.")

        normalized_names = [_normalize_zip_member_name(info.filename) for info in file_infos]
        is_combined_layout = any(
            name.lower().startswith(_ALLOWED_COMBINED_ROOTS) for name in normalized_names
        )

        # Legacy flat archives extract under target_root / "components" (unless caller already passed components/)
        if is_combined_layout:
            extract_root = target_root
        elif target_root.name.lower() == "components":
            extract_root = target_root
        else:
            extract_root = (target_root / "components").resolve()
        extract_root.mkdir(parents=True, exist_ok=True)

        # Pre-validate every destination path to prevent partial writes on unsafe archives.
        extraction_plan: list[tuple[zipfile.ZipInfo, Path]] = []
        for info in infos:
            norm_name = _normalize_zip_member_name(info.filename)
            if not norm_name:
                continue

            parts = Path(norm_name).parts
            if any(part == ".." for part in parts):
                raise ValueError(f"Unsafe path in archive: {info.filename}")

            rel_posix = "/".join(parts).lower()
            if is_combined_layout:
                if info.is_dir():
                    if rel_posix in ("components", "presets", "presets/builtin"):
                        continue
                if not (
                    rel_posix.startswith("components/")
                    or rel_posix.startswith("presets/builtin/")
                    or rel_posix in ("components", "presets/builtin")
                ):
                    raise ValueError(
                        f"Disallowed entry in combined Runtime archive: {info.filename}"
                    )

            dest_path = (extract_root / Path(*parts)).resolve()
            if not dest_path.is_relative_to(extract_root):
                raise ValueError(f"Archive entry escapes target directory: {info.filename}")

            extraction_plan.append((info, dest_path))

        total_bytes = sum(info.file_size for info, _ in extraction_plan if not info.is_dir())
        extracted_bytes = 0

        for info, dest_path in extraction_plan:
            if cancel_check and cancel_check():
                raise InterruptedError("Cancelled")

            if info.is_dir():
                dest_path.mkdir(parents=True, exist_ok=True)
                continue

            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, open(dest_path, "wb") as dst:
                while True:
                    if cancel_check and cancel_check():
                        raise InterruptedError("Cancelled")
                    chunk = src.read(_DOWNLOAD_CHUNK_SIZE)
                    if not chunk:
                        break
                    dst.write(chunk)
                    extracted_bytes += len(chunk)
                    if progress_callback:
                        progress_callback(extracted_bytes, total_bytes)


# ---------------------------------------------------------------------------
# Background Runtime Download & Deployment Worker
# ---------------------------------------------------------------------------
class RuntimeDownloadWorker(QThread):
    """Download, verify, extract, and validate the Runtime zip package off the UI thread."""

    stage_changed = Signal(str)
    progress_changed = Signal(int, int, int)  # percent (0-100), done_bytes, total_bytes
    finished_ok = Signal()
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, bundle_dir: str, download_url: str = RUNTIME_DOWNLOAD_URL, parent=None):
        super().__init__(parent)
        self.bundle_dir = os.path.abspath(bundle_dir)
        self.components_dir = os.path.join(self.bundle_dir, "components")
        self.download_url = download_url
        self._cancel_requested = False

    def cancel(self):
        self._cancel_requested = True

    def _is_cancelled(self) -> bool:
        return self._cancel_requested

    def run(self):
        temp_fd, temp_zip_path = tempfile.mkstemp(prefix="fes_runtime_", suffix=".zip.part")
        os.close(temp_fd)
        try:
            self.stage_changed.emit(
                QCoreApplication.translate("RuntimeManager", "Downloading runtime package...")
            )
            request = urllib.request.Request(
                self.download_url,
                headers={"User-Agent": _USER_AGENT},
            )
            with urllib.request.urlopen(request, timeout=_REQUEST_TIMEOUT_SEC) as response:
                total_header = response.headers.get("Content-Length")
                total_bytes = int(total_header) if total_header and total_header.isdigit() else 0
                downloaded = 0
                with open(temp_zip_path, "wb") as out_file:
                    while True:
                        if self._cancel_requested:
                            raise InterruptedError("Cancelled")
                        chunk = response.read(_DOWNLOAD_CHUNK_SIZE)
                        if not chunk:
                            break
                        out_file.write(chunk)
                        downloaded += len(chunk)
                        percent = int(downloaded * 100 / total_bytes) if total_bytes > 0 else 0
                        self.progress_changed.emit(min(percent, 100), downloaded, total_bytes)

            if self._cancel_requested:
                raise InterruptedError("Cancelled")

            self.stage_changed.emit(
                QCoreApplication.translate(
                    "RuntimeManager", "Verifying and extracting runtime package..."
                )
            )
            self.progress_changed.emit(0, 0, 0)

            def on_extract_progress(done: int, total: int):
                percent = int(done * 100 / total) if total > 0 else 0
                self.progress_changed.emit(min(percent, 100), done, total)

            safe_extract_runtime_zip(
                temp_zip_path,
                self.bundle_dir,
                cancel_check=self._is_cancelled,
                progress_callback=on_extract_progress,
            )

            self.stage_changed.emit(
                QCoreApplication.translate("RuntimeManager", "Validating runtime environment...")
            )
            status = check_runtime(self.bundle_dir)
            if not status.ok:
                detail = ", ".join(status.missing_files) if status.missing_files else status.reason
                raise RuntimeError(
                    QCoreApplication.translate(
                        "RuntimeManager",
                        "Runtime validation failed after extraction: {detail}",
                    ).format(detail=detail)
                )

            self.finished_ok.emit()
        except InterruptedError:
            self.cancelled.emit()
        except urllib.error.HTTPError as e:
            self.failed.emit(
                QCoreApplication.translate(
                    "RuntimeManager",
                    "Download failed (HTTP {code}): {reason}\nURL: {url}",
                ).format(code=e.code, reason=e.reason, url=self.download_url)
            )
        except Exception as e:
            self.failed.emit(str(e))
        finally:
            try:
                if os.path.exists(temp_zip_path):
                    os.remove(temp_zip_path)
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Core Update Check (filters out runtime-* tags, drafts, and prereleases)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class CoreUpdateInfo:
    """Information about a newer Core release."""

    tag_name: str
    version: str
    title: str
    body: str
    release_url: str
    download_url: str


def select_latest_core_release(releases: list[dict]) -> CoreUpdateInfo | None:
    """Select the highest-version stable Core release, ignoring ``runtime-*`` tags."""
    candidates: list[tuple[tuple[int, ...], CoreUpdateInfo]] = []
    for release in releases:
        if not isinstance(release, dict):
            continue
        if release.get("draft") or release.get("prerelease"):
            continue
        tag = str(release.get("tag_name") or "").strip()
        if not tag or tag.lower().startswith("runtime-"):
            continue
        version_tuple = parse_version(tag)
        if not version_tuple:
            continue

        clean_version = tag[1:] if tag[0] in ("v", "V") else tag
        release_url = str(release.get("html_url") or RELEASES_PAGE_URL)
        download_url = release_url

        assets = release.get("assets") or []
        if isinstance(assets, list):
            for asset in assets:
                if not isinstance(asset, dict):
                    continue
                name = str(asset.get("name") or "").lower()
                browser_url = asset.get("browser_download_url")
                if browser_url and "portable-core" in name and name.endswith(".zip"):
                    download_url = str(browser_url)
                    break

        info = CoreUpdateInfo(
            tag_name=tag,
            version=clean_version,
            title=str(release.get("name") or tag),
            body=str(release.get("body") or "").strip(),
            release_url=release_url,
            download_url=download_url,
        )
        candidates.append((version_tuple, info))

    if not candidates:
        return None

    # Compare using zero-padded numeric tuples
    def _sort_key(item: tuple[tuple[int, ...], CoreUpdateInfo]):
        t = item[0]
        return t + (0,) * max(0, 4 - len(t))

    candidates.sort(key=_sort_key, reverse=True)
    return candidates[0][1]


class CoreUpdateChecker(QThread):
    """Query GitHub Releases API for newer Core versions (manual trigger)."""

    update_found = Signal(object)  # CoreUpdateInfo
    up_to_date = Signal(str)       # current APP_VERSION
    failed = Signal(str)

    def __init__(self, current_version: str = APP_VERSION, api_url: str = RELEASES_API_URL, parent=None):
        super().__init__(parent)
        self.current_version = current_version
        self.api_url = api_url

    def run(self):
        try:
            request = urllib.request.Request(
                self.api_url,
                headers={
                    "Accept": "application/vnd.github+json",
                    "User-Agent": _USER_AGENT,
                },
            )
            with urllib.request.urlopen(request, timeout=_REQUEST_TIMEOUT_SEC) as response:
                payload = json.loads(response.read().decode("utf-8", errors="replace"))

            if not isinstance(payload, list):
                raise ValueError("Unexpected response format from GitHub Releases API.")

            latest = select_latest_core_release(payload)
            if latest and is_version_newer(latest.version, self.current_version):
                self.update_found.emit(latest)
            else:
                self.up_to_date.emit(self.current_version)
        except urllib.error.HTTPError as e:
            self.failed.emit(
                QCoreApplication.translate(
                    "RuntimeManager", "Failed to check for updates (HTTP {code})."
                ).format(code=e.code)
            )
        except Exception as e:
            self.failed.emit(
                QCoreApplication.translate(
                    "RuntimeManager", "Failed to check for updates: {error}"
                ).format(error=e)
            )


def ensure_directory(path: str | os.PathLike) -> str:
    """Create directory if missing and return its absolute path."""
    abs_path = os.path.abspath(os.fspath(path))
    os.makedirs(abs_path, exist_ok=True)
    return abs_path


def cleanup_empty_dir(path: str | os.PathLike) -> None:
    """Helper used safely when replacing temp directories."""
    try:
        shutil.rmtree(path, ignore_errors=True)
    except OSError:
        pass
