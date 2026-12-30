# gui.py
# We avoid importing any QWidget-derived class at the module level so that
# the library can be safely imported before a QApplication exists.



from PySide6.QtWidgets import (QVBoxLayout, QHBoxLayout, QGridLayout,
                               QFileDialog, QSizePolicy, QMainWindow,
                               QWidget, QFrame)
from PySide6.QtGui import QColor, QIcon, QDragEnterEvent, QDropEvent, QDesktopServices
from PySide6.QtCore import QEvent, QPoint, Qt, QTimer, QSettings, QUrl
from collections import deque
import os
import re
import ctypes

from qfluentwidgets import (
    Action,
    CheckableMenu,
    FluentIcon,
    InfoBar,
    InfoBarPosition,
    LineEdit as FluentLineEdit,
    MenuIndicatorType,
    MessageBoxBase,
)
from engine import TaskStatus
from localization import (
    application_dir,
    resolve_preset_locale,
    translate_engine_error,
    translate_log_event,
)
from runtime_manager import (
    APP_VERSION,
    RECOMMENDED_RUNTIME_VERSION,
    RUNTIME_DOWNLOAD_URL,
    RUNTIME_GUIDE_URL,
    CoreUpdateChecker,
    RuntimeDownloadWorker,
    check_runtime,
)
from vpy_param_widget import VpyPresetParamWidget


class RuntimeSetupDialog(MessageBoxBase):
    """Fluent dialog for missing/outdated Runtime: one-click deploy or manual guide."""

    def __init__(self, bundle_dir: str, status, parent=None):
        super().__init__(parent)
        self.bundle_dir = bundle_dir
        self.status = status
        self.deployed = False
        self._worker: RuntimeDownloadWorker | None = None

        from qfluentwidgets import (
            SubtitleLabel, BodyLabel, CaptionLabel, PrimaryPushButton,
            PushButton, ProgressBar, CardWidget
        )

        dialog_title = (
            self.tr("Manage Runtime Components")
            if status.ok
            else self.tr("Runtime Components Setup")
        )
        self.titleLabel = SubtitleLabel(dialog_title, self)
        self.viewLayout.addWidget(self.titleLabel)

        self.descLabel = BodyLabel(self._format_status_message(status), self)
        self.descLabel.setWordWrap(True)
        self.viewLayout.addWidget(self.descLabel)

        # Option 1: One-click download & deploy
        auto_card = CardWidget(self)
        auto_layout = QVBoxLayout(auto_card)
        auto_layout.setContentsMargins(16, 14, 16, 14)
        auto_layout.setSpacing(10)

        auto_title = BodyLabel(self.tr("Option 1: One-Click Official Bundle Download"), auto_card)
        auto_title.setStyleSheet("font-weight: 600;")
        auto_layout.addWidget(auto_title)

        auto_hint = CaptionLabel(
            self.tr("Downloads the recommended official Runtime bundle ({version}, .zip), verifies it, and deploys components/ and matching presets/builtin/ into the app directory.").format(
                version=RECOMMENDED_RUNTIME_VERSION
            ),
            auto_card,
        )
        auto_hint.setWordWrap(True)
        auto_layout.addWidget(auto_hint)

        self.progress_bar = ProgressBar(auto_card)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        auto_layout.addWidget(self.progress_bar)

        self.progress_label = CaptionLabel("", auto_card)
        self.progress_label.setWordWrap(True)
        self.progress_label.setVisible(False)
        auto_layout.addWidget(self.progress_label)

        self.btn_auto_download = PrimaryPushButton(
            FluentIcon.DOWNLOAD, self.tr("Download & Deploy Runtime"), auto_card
        )
        self.btn_auto_download.clicked.connect(self._on_auto_download_clicked)
        auto_layout.addWidget(self.btn_auto_download)
        self.viewLayout.addWidget(auto_card)

        # Option 2: Manual download guide
        manual_card = CardWidget(self)
        manual_layout = QVBoxLayout(manual_card)
        manual_layout.setContentsMargins(16, 14, 16, 14)
        manual_layout.setSpacing(10)

        manual_title = BodyLabel(self.tr("Option 2: Manual Download or Custom Runtime (BYOR)"), manual_card)
        manual_title.setStyleSheet("font-weight: 600;")
        manual_layout.addWidget(manual_title)

        manual_hint = CaptionLabel(
            self.tr(
                "Download the official Runtime .zip from RUNTIME.md and extract it into your SubEmbed/ root folder (deploys components/ and presets/builtin/), or place your own ffmpeg.exe and vapoursynth/ into the folder below, then click Refresh Detection:\n{path}"
            ).format(path=status.components_dir),
            manual_card,
        )
        manual_hint.setWordWrap(True)
        manual_layout.addWidget(manual_hint)

        manual_btns = QHBoxLayout()
        manual_btns.setSpacing(8)
        self.btn_open_guide = PushButton(
            FluentIcon.LINK, self.tr("Open Download Guide"), manual_card
        )
        self.btn_open_guide.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(RUNTIME_GUIDE_URL))
        )
        self.btn_open_dir = PushButton(
            FluentIcon.FOLDER, self.tr("Open components Folder"), manual_card
        )
        self.btn_open_dir.clicked.connect(self._open_components_dir)
        self.btn_refresh = PushButton(
            FluentIcon.SYNC, self.tr("Refresh Detection"), manual_card
        )
        self.btn_refresh.clicked.connect(self._on_refresh_clicked)

        manual_btns.addWidget(self.btn_open_guide)
        manual_btns.addWidget(self.btn_open_dir)
        manual_btns.addWidget(self.btn_refresh)
        manual_layout.addLayout(manual_btns)
        self.viewLayout.addWidget(manual_card)

        self.yesButton.hide()
        self.cancelButton.setText(self.tr("Later"))
        self.cancelButton.clicked.connect(self._on_cancel_clicked)
        self.widget.setMinimumWidth(520)

    def _format_status_message(self, status) -> str:
        if status.reason == "missing_files":
            return self.tr(
                "Missing required binaries ({files}). Download the official Runtime bundle ({recommended}) or place your own binaries into components/."
            ).format(files=", ".join(status.missing_files), recommended=status.recommended_version)
        if status.reason == "ok_custom":
            return self.tr(
                "Custom runtime detected and ready. You may keep using it, or optionally replace it with the official recommended bundle ({recommended})."
            ).format(recommended=status.recommended_version)
        if status.reason == "ok_outdated_bundle":
            return self.tr(
                "Official bundle ({installed}) is ready. A newer recommended bundle ({recommended}) is available if you wish to upgrade."
            ).format(installed=status.installed_version or "-", recommended=status.recommended_version)
        return self.tr("Official Runtime bundle ({version}) is ready.").format(
            version=status.installed_version or status.recommended_version
        )

    def _open_components_dir(self):
        os.makedirs(self.status.components_dir, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.status.components_dir))

    def _on_refresh_clicked(self):
        status = check_runtime(self.bundle_dir)
        self.status = status
        if status.ok:
            self.deployed = True
            self.accept()
        else:
            self.descLabel.setText(self._format_status_message(status))

    def _on_auto_download_clicked(self):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self.btn_auto_download.setEnabled(False)
            self.progress_label.setText(self.tr("Cancelling..."))
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setVisible(True)
        self.progress_label.setText(self.tr("Connecting to GitHub..."))
        self.btn_auto_download.setText(self.tr("Cancel Download"))
        self.btn_auto_download.setIcon(FluentIcon.CLOSE)
        self.btn_refresh.setEnabled(False)

        self._worker = RuntimeDownloadWorker(self.bundle_dir, RUNTIME_DOWNLOAD_URL, self)
        self._worker.stage_changed.connect(self.progress_label.setText)
        self._worker.progress_changed.connect(self._on_progress_changed)
        self._worker.finished_ok.connect(self._on_download_finished)
        self._worker.failed.connect(self._on_download_failed)
        self._worker.cancelled.connect(self._on_download_cancelled)
        self._worker.start()

    def _on_progress_changed(self, percent: int, done_bytes: int, total_bytes: int):
        if total_bytes > 0:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(percent)
            done_mb = done_bytes / (1024 * 1024)
            total_mb = total_bytes / (1024 * 1024)
            self.progress_label.setText(
                f"{percent}%  ({done_mb:.1f} MB / {total_mb:.1f} MB)"
            )
        elif done_bytes > 0:
            self.progress_bar.setRange(0, 0)
            done_mb = done_bytes / (1024 * 1024)
            self.progress_label.setText(f"{done_mb:.1f} MB")

    def _restore_download_button(self):
        self.btn_auto_download.setEnabled(True)
        self.btn_auto_download.setText(self.tr("Download & Deploy Runtime"))
        self.btn_auto_download.setIcon(FluentIcon.DOWNLOAD)
        self.btn_refresh.setEnabled(True)
        self.progress_bar.setRange(0, 100)

    def _on_download_finished(self):
        self.status = check_runtime(self.bundle_dir)
        self.deployed = True
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.progress_label.setText(self.tr("Runtime deployed successfully!"))
        self.accept()

    def _on_download_failed(self, error_msg: str):
        self._restore_download_button()
        self.progress_label.setText(self.tr("Deployment failed: {error}").format(error=error_msg))

    def _on_download_cancelled(self):
        self._restore_download_button()
        self.progress_label.setText(self.tr("Download cancelled."))

    def _on_cancel_clicked(self):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait(3000)


class CoreUpdateDialog(MessageBoxBase):
    """Fluent dialog showing available Core release notes and portable overwrite guidance."""

    def __init__(self, update_info, parent=None):
        super().__init__(parent)
        self.update_info = update_info

        from qfluentwidgets import SubtitleLabel, BodyLabel, CaptionLabel, TextEdit

        self.titleLabel = SubtitleLabel(
            self.tr("New Version Available: v{version}").format(version=update_info.version), self
        )
        self.viewLayout.addWidget(self.titleLabel)

        current_lbl = CaptionLabel(
            self.tr("Current version: v{current}  →  Latest version: v{latest}").format(
                current=APP_VERSION, latest=update_info.version
            ),
            self,
        )
        self.viewLayout.addWidget(current_lbl)

        notice_lbl = BodyLabel(
            self.tr(
                "Portable update: simply download the new Core zip and overwrite the files in the root folder. Your components/ runtime and presets/user/ personal presets will be completely preserved."
            ),
            self,
        )
        notice_lbl.setWordWrap(True)
        notice_lbl.setStyleSheet("color: #0078D4;")
        self.viewLayout.addWidget(notice_lbl)

        notes_edit = TextEdit(self)
        notes_edit.setReadOnly(True)
        notes_edit.setFixedHeight(220)
        notes_edit.setPlainText(
            update_info.body or self.tr("No release notes provided.")
        )
        self.viewLayout.addWidget(notes_edit)

        self.yesButton.setText(self.tr("Open Download Link"))
        self.cancelButton.setText(self.tr("Close"))
        self.yesButton.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(self.update_info.download_url))
        )
        self.widget.setMinimumWidth(520)

class DragDropLineEdit(FluentLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            url = event.mimeData().urls()[0]
            if url.isLocalFile():
                self.setText(url.toLocalFile())
                event.acceptProposedAction()
            else:
                super().dropEvent(event)
        else:
            super().dropEvent(event)


class MainUI(QMainWindow):
    def __init__(self, translation_manager):
        super().__init__()
        self.i18n = translation_manager

        from qfluentwidgets import (
            ComboBox, PushButton, PrimaryPushButton, ToolButton, HyperlinkButton, TextEdit, ProgressBar,
            LineEdit, BodyLabel, StrongBodyLabel, CaptionLabel, TitleLabel, SubtitleLabel,
            MessageBox, SimpleCardWidget, CardWidget, NavigationInterface,
            NavigationItemPosition, ScrollArea, IconWidget
        )
        # 保存组件引用
        self._ComboBox = ComboBox
        self._PushButton = PushButton
        self._PrimaryPushButton = PrimaryPushButton
        self._ToolButton = ToolButton
        self._HyperlinkButton = HyperlinkButton
        self._TextEdit = TextEdit
        self._ProgressBar = ProgressBar
        self._LineEdit = LineEdit
        self._Label = BodyLabel
        self._StrongBodyLabel = StrongBodyLabel
        self._CaptionLabel = CaptionLabel
        self._TitleLabel = TitleLabel
        self._SubtitleLabel = SubtitleLabel
        self._MessageBox = MessageBox
        self._SimpleCardWidget = SimpleCardWidget
        self._CardWidget = CardWidget
        self._ScrollArea = ScrollArea
        self._IconWidget = IconWidget

        # Initialize translation settings
        self.settings = QSettings("Jeoitim", "SubEmbed")
        self.lang = self.i18n.language
        self.i18n.language_changed.connect(self._on_language_changed)

        self.setWindowTitle("SubEmbed")
        self.setMinimumSize(860, 640)
        self._apply_default_window_size()
        
        icon_path = os.fspath(application_dir() / "assets" / "icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # ====== 核心初始化：引擎与信号 ======
        from engine import TranscodeEngine
        self.engine = TranscodeEngine()
        self.engine.task_status_changed.connect(self.update_task_ui)
        self.engine.log_message.connect(self._on_log_message)
        self.task_widgets = {} # 存储队列UI卡片的字典
        self.log_history = deque(maxlen=2000)  # 与日志文档最大块数保持一致
        self.log_buffer = []  # 日志缓冲区
        self._presets = {}
        self._runtime_status = self.engine.get_runtime_status()
        self._update_checker = None
        self._runtime_prompt_shown = False
        
        # 预设参数面板组件初始化
        self.vpy_param_widget = VpyPresetParamWidget(self)
        self._loaded_param_preset = None
        
        # 定时刷新日志，降低 GUI 重绘频率，防止高频日志导致卡死
        self.log_timer = QTimer(self)
        self.log_timer.timeout.connect(self.flush_log_buffer)
        self.log_timer.start(150)  # 150ms 刷新间隔


        # ====== 导航与页面架构 ======
        self.navigation_interface = NavigationInterface(self, showMenuButton=True)
        from PySide6.QtWidgets import QStackedWidget
        self.stacked_widget = QStackedWidget()
        
        self.pages = {
            'home': None,
            'preset_param': None,
            'log': None,
            'queue': None,
            'settings': None,
        }

        self.navigation_interface.addItem(
            routeKey='home', icon=FluentIcon.HOME, text=self.tr('Home'),
            onClick=lambda: self.switch_to_page('home'), position=NavigationItemPosition.TOP
        )
        self.navigation_interface.addItem(
            routeKey='preset_param', icon=FluentIcon.EDIT, text=self.tr('Preset Parameters'),
            onClick=lambda: self.switch_to_page('preset_param'), position=NavigationItemPosition.TOP
        )
        self.navigation_interface.addItem(
            routeKey='queue', icon=FluentIcon.HISTORY, text=self.tr('Task Queue'),
            onClick=lambda: self.switch_to_page('queue'), position=NavigationItemPosition.TOP
        )
        self.navigation_interface.addItem(
            routeKey='log', icon=FluentIcon.PRINT, text=self.tr('Log'),
            onClick=lambda: self.switch_to_page('log'), position=NavigationItemPosition.TOP
        )
        self.navigation_interface.addItem(
            routeKey='settings', icon=FluentIcon.SETTING, text=self.tr('Settings'),
            onClick=lambda: self.switch_to_page('settings'), position=NavigationItemPosition.BOTTOM
        )
        
        # 确保参数调整侧边栏常驻
        nav_item = self.navigation_interface.panel.items.get('preset_param')
        if nav_item:
            nav_item.widget.show()
            
        # 预先创建参数调整页面以防止组件浮动位置泄漏 bug
        self.create_preset_param_page()
        
        # 构建右侧内容区（StackedWidget + 全局进度条）
        self.right_widget = QWidget()
        self.right_layout = QVBoxLayout(self.right_widget)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)
        
        self.right_layout.addWidget(self.stacked_widget)
        
        # ===== 全局共享进度条 =====
        self.global_progress = self._ProgressBar()
        self.global_progress.setRange(0, 100)
        self.global_progress.setValue(0)
        self.global_progress.setVisible(False)
        self.global_progress.setFixedHeight(4) # 设为细长条更美观
        self.right_layout.addWidget(self.global_progress)

        # 整体布局
        central_widget = self._SimpleCardWidget()
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.navigation_interface)
        layout.addWidget(self.right_widget)
        self.setCentralWidget(central_widget)
        
        self._apply_current_theme()
        self.switch_to_page('home')
        
        # 延迟 100ms 加载预设，提高首屏渲染响应度；250ms 后非阻塞检测运行底座
        QTimer.singleShot(100, self.load_presets)
        QTimer.singleShot(250, lambda: self._refresh_runtime_status(prompt_if_missing=True))

    def _apply_default_window_size(self):
        target_w, target_h = 980, 740
        screen = self.screen()
        if screen is not None:
            avail = screen.availableGeometry()
            target_w = min(target_w, max(860, avail.width() - 60))
            target_h = min(target_h, max(640, avail.height() - 60))
        self.resize(target_w, target_h)

    def showEvent(self, event):
        super().showEvent(event)

    def closeEvent(self, event):
        # 退出前确保杀死所有正在运行的转码进程，防止 ffmpeg 变成后台僵尸进程
        if self.engine and self.engine.current_task:
            reply = self._MessageBox(
                self.tr("Information"),
                self.tr("A task is currently encoding. Exit and cancel it?"),
                self,
            )
            if reply.exec():
                self.log_timer.stop()
                self.engine.cancel_task(self.engine.current_task.task_id)
                # 等待一会儿让进程完全退出 and 删除未完成文件
                self.engine.process.waitForFinished(1000)
                event.accept()
            else:
                event.ignore()
        else:
            self.log_timer.stop()
            event.accept()
    def toggle_theme(self):
        from qfluentwidgets import toggleTheme, isDarkTheme
        toggleTheme()
        dark = isDarkTheme()
        self.settings.setValue("theme", "dark" if dark else "light")
        if dark:
            self.set_dark_mode_style()
        else:
            self.set_light_mode_style()
        self._sync_theme_combo()

    def on_theme_combo_changed(self, _index=None):
        if not hasattr(self, "theme_combo"):
            return
        from qfluentwidgets import setTheme, Theme
        selected = self.theme_combo.currentData()
        if selected not in ("dark", "light"):
            return
        setTheme(Theme.LIGHT if selected == "light" else Theme.DARK)
        self.settings.setValue("theme", selected)
        if selected == "dark":
            self.set_dark_mode_style()
        else:
            self.set_light_mode_style()

    def _sync_theme_combo(self):
        if not hasattr(self, "theme_combo"):
            return
        from qfluentwidgets import isDarkTheme
        target = "dark" if isDarkTheme() else "light"
        self.theme_combo.blockSignals(True)
        idx = self.theme_combo.findData(target)
        if idx != -1:
            self.theme_combo.setCurrentIndex(idx)
        self.theme_combo.blockSignals(False)

    def _populate_language_combo(self, refresh: bool = True):
        if not hasattr(self, "language_combo"):
            return
        languages = self.i18n.available_languages(refresh=refresh)
        self.language_combo.blockSignals(True)
        self.language_combo.clear()
        for lang in languages:
            self.language_combo.addItem(lang.display_name, userData=lang.code)
        idx = self.language_combo.findData(self.lang)
        if idx != -1:
            self.language_combo.setCurrentIndex(idx)
        self.language_combo.blockSignals(False)

    def on_language_combo_changed(self, _index=None):
        if not hasattr(self, "language_combo"):
            return
        code = self.language_combo.currentData()
        if code:
            self.select_language(code)

    def refresh_languages_action(self):
        self._populate_language_combo(refresh=True)
        InfoBar.success(
            title=self.tr("Information"),
            content=self.tr("Language packs refreshed ({count} found).").format(
                count=self.language_combo.count()
            ),
            parent=self,
            position=InfoBarPosition.TOP_RIGHT,
            duration=2000,
        )

    def _apply_current_theme(self):
        from qfluentwidgets import isDarkTheme
        if isDarkTheme():
            self.set_dark_mode_style()
        else:
            self.set_light_mode_style()

    def open_languages_dir(self):
        i18n_dir = self.i18n.i18n_dir()
        os.makedirs(i18n_dir, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(os.fspath(i18n_dir)))

    def select_language(self, language_code: str):
        if self.i18n.set_language(language_code):
            self.settings.setValue("language", self.i18n.language)
        else:
            self.show_critical(self.tr("Error"), self.tr("Could not load translation resources."))

    def _on_language_changed(self, language):
        if language == self.lang:
            return
        self.lang = language
        self.retranslate_ui()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.LanguageChange and hasattr(self, "navigation_interface"):
            self._on_language_changed(self.i18n.language)

    def retranslate_ui(self):
        self.setWindowTitle("SubEmbed")
        self.navigation_interface.widget('home').setText(self.tr('Home'))
        self.navigation_interface.widget('queue').setText(self.tr('Task Queue'))
        self.navigation_interface.widget('log').setText(self.tr('Log'))
        self.navigation_interface.widget('settings').setText(self.tr('Settings'))

        if self.pages.get('home') is not None:
            self.lbl_subtitle.setText(self.tr('Lightweight and fast subtitle embedding tool'))
            self.lbl_input_title.setText(self.tr('Media and Subtitle Sources'))
            self.lbl_video_label.setText(self.tr('Source Video File'))
            self.video_input.setPlaceholderText(self.tr('Select or drag a video file here...'))
            self.lbl_sub_label.setText(self.tr('Source Subtitle File'))
            self.sub_input.setPlaceholderText(
                self.tr('Select a subtitle file (supports same-name SRT, ASS, or SSA detection)...')
            )
            self.lbl_output_title.setText(self.tr('Output and Encoding Settings'))
            self.lbl_output_dir_label.setText(self.tr('Output Directory'))
            self.output_input.setPlaceholderText(self.tr('Defaults to the source video directory...'))
            self.lbl_filename_label.setText(self.tr('Output Filename'))
            self.filename_input.setPlaceholderText(self.tr('Defaults to the input filename...'))
            self.lbl_format_label.setText(self.tr('Container Format'))
            self.lbl_preset_label.setText(self.tr('Encoding Preset'))
            self.btn_open_user_presets.setText(self.tr('Open User Presets'))
            self.btn_refresh_presets.setToolTip(self.tr('Refresh presets'))
            self.btn_setup_runtime.setText(self.tr('Setup / Upgrade Runtime'))
            self.btn_refresh_runtime.setToolTip(self.tr('Refresh runtime status'))
            self.btn_home_preset_params.setText(self.tr('Preset Parameters'))
            self._update_runtime_banner()
            self.btn_start.setText(self.tr('Add to Task Queue'))
            self.load_presets()

        if self.pages.get('log') is not None:
            self.lbl_log_title.setText(self.tr('Log Output'))
            self.btn_export_log.setText(self.tr('Export Log'))
            self.log_buffer.clear()
            self.log_output.clear()
            for event in self.log_history:
                self.log_output.append(self._render_log_event(event))

        if self.pages.get('queue') is not None:
            self.lbl_queue_title.setText(self.tr('Task Queue'))
            self.btn_clear_queue.setText(self.tr('Clear Queue'))
            for task_id in list(self.task_widgets.keys()):
                self.update_task_ui(task_id)

        if 'preset_param' in self.pages:
            self.navigation_interface.widget('preset_param').setText(self.tr('Preset Parameters'))
            self.preset_param_title_label.setText(self.tr('Preset Parameters'))
            self.preset_param_subtitle_label.setText(
                self.tr('Fine-tune the selected preset (keep the defaults if you are unsure)')
            )
            self.btn_reset_params.setText(self.tr('Restore Defaults'))
            self.update_preset_desc()

        if self.pages.get('settings') is not None:
            self.lbl_settings_title.setText(self.tr('Settings'))
            self.lbl_appearance_title.setText(self.tr('Appearance and Language'))
            self.lbl_theme_row_title.setText(self.tr('Theme'))
            self.lbl_theme_row_desc.setText(self.tr('Choose between dark and light interface styles'))
            self.theme_combo.blockSignals(True)
            cur_theme = self.theme_combo.currentData()
            self.theme_combo.setItemText(0, self.tr('Dark'))
            self.theme_combo.setItemText(1, self.tr('Light'))
            if cur_theme:
                idx = self.theme_combo.findData(cur_theme)
                if idx != -1:
                    self.theme_combo.setCurrentIndex(idx)
            self.theme_combo.blockSignals(False)

            self.lbl_lang_row_title.setText(self.tr('Language'))
            self.lbl_lang_row_desc.setText(self.tr('Switch UI and preset display language (drop .ts/.qm into i18n/)'))
            self._populate_language_combo(refresh=False)
            self.btn_open_i18n_dir.setToolTip(self.tr('Open Languages Folder'))
            self.btn_refresh_langs.setToolTip(self.tr('Refresh languages'))

            self.lbl_runtime_card_title.setText(self.tr('Runtime and Updates'))
            self.lbl_runtime_row_title.setText(self.tr('Runtime Components'))
            self.btn_manage_runtime.setText(self.tr('Manage Runtime'))
            self._update_about_runtime_status()
            self.lbl_update_row_title.setText(self.tr('Application Updates'))
            self.lbl_update_row_desc.setText(
                self.tr('Current version: v{version}').format(version=APP_VERSION)
            )
            self.btn_check_update.setText(self.tr('Check for Updates'))

            self.lbl_info_title.setText(self.tr('About SubEmbed'))
            self.lbl_about_subtitle.setText(
                self.tr('Lightweight portable subtitle embedding tool')
            )
            self.lbl_author_label.setText(self.tr('Author:'))
            self.lbl_github_label.setText(self.tr('GitHub:'))
            self.lbl_license_label.setText(self.tr('License:'))

            self.lbl_deps_title.setText(self.tr('Dependencies and Acknowledgements'))
            self.lbl_pyside_desc.setText(self.tr('• <b>PySide6</b>: Official Python bindings for Qt 6'))
            self.lbl_pysf_desc.setText(
                self.tr('• <b>PySide6-Fluent-Widgets</b>: Fluent Design widgets for PySide6')
            )
            self.lbl_ffmpeg_desc.setText(self.tr('• <b>FFmpeg</b>: Fast and powerful audio/video codecs'))
            self.lbl_vs_desc.setText(
                self.tr('• <b>VapourSynth</b>: Modern open-source video processing framework')
            )
            self.btn_pyside_link.setText(self.tr('Official Link'))
            self.btn_pysf_link.setText(self.tr('Official Link'))
            self.btn_ffmpeg_link.setText(self.tr('Official Link'))
            self.btn_vs_link.setText(self.tr('Official Link'))
            self.lbl_special_thanks.setText(
                self.tr('Special thanks to all open-source contributors supporting this project and its dependencies.')
            )

    def set_dark_mode_style(self):
        self.setStyleSheet('''
            QMainWindow { background-color: #202020; }
            QScrollArea { background: transparent; border: none; }
            QWidget#homeWidget { background: transparent; }
            
            /* CardWidget Style */
            CardWidget {
                background-color: rgba(30, 30, 30, 0.7);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }
            
            /* Title Labels */
            TitleLabel#appTitle {
                color: #ffffff;
                font-weight: 600;
            }
            
            /* Preset Desc Card */
            QFrame#presetDescCard {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
            }
            
            /* Task Card Styling */
            QFrame#taskCard {
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 0.08);
            }
            QFrame#taskCard:hover {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.12);
            }
            QFrame#runtimeBanner {
                background-color: rgba(255, 165, 0, 0.12);
                border: 1px solid rgba(255, 165, 0, 0.35);
                border-radius: 8px;
            }
            QFrame#appLogoBadge {
                background-color: rgba(255, 255, 255, 0.92);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 10px;
            }
            QLabel#versionBadge {
                background-color: rgba(0, 120, 212, 0.18);
                color: #60cdff;
                border: 1px solid rgba(96, 205, 255, 0.28);
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: 600;
            }
        ''')
        self._apply_log_theme(dark=True)
        self._set_windows_title_bar_theme(dark=True)

    def set_light_mode_style(self):
        self.setStyleSheet('''
            QMainWindow { background-color: #f3f3f3; }
            QScrollArea { background: transparent; border: none; }
            QWidget#homeWidget { background: transparent; }
            
            /* CardWidget Style */
            CardWidget {
                background-color: rgba(255, 255, 255, 0.7);
                border: 1px solid rgba(0, 0, 0, 0.06);
                border-radius: 8px;
            }
            
            /* Title Labels */
            TitleLabel#appTitle {
                color: #000000;
                font-weight: 600;
            }
            
            /* Preset Desc Card */
            QFrame#presetDescCard {
                background-color: rgba(0, 0, 0, 0.02);
                border: 1px solid rgba(0, 0, 0, 0.05);
                border-radius: 6px;
            }
            
            /* Task Card Styling */
            QFrame#taskCard {
                background-color: rgba(0, 0, 0, 0.02);
                border-radius: 8px;
                border: 1px solid rgba(0, 0, 0, 0.05);
            }
            QFrame#taskCard:hover {
                background-color: rgba(0, 0, 0, 0.04);
                border: 1px solid rgba(0, 0, 0, 0.08);
            }
            QFrame#runtimeBanner {
                background-color: rgba(255, 165, 0, 0.10);
                border: 1px solid rgba(200, 120, 0, 0.35);
                border-radius: 8px;
            }
            QFrame#appLogoBadge {
                background-color: #ffffff;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 10px;
            }
            QLabel#versionBadge {
                background-color: rgba(0, 120, 212, 0.10);
                color: #005fb8;
                border: 1px solid rgba(0, 120, 212, 0.22);
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: 600;
            }
        ''')
        self._apply_log_theme(dark=False)
        self._set_windows_title_bar_theme(dark=False)

    def _apply_log_theme(self, dark):
        if not hasattr(self, "log_output"):
            return
        if dark:
            colors = "background-color: #1e1e1e; color: #d4d4d4; border: 1px solid #333333;"
        else:
            colors = "background-color: #ffffff; color: #202020; border: 1px solid #d6d6d6;"
        self.log_output.setStyleSheet(f"{colors} font-family: Consolas;")

    def _set_windows_title_bar_theme(self, dark):
        if os.name != "nt":
            return
        try:
            enabled = ctypes.c_int(1 if dark else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                int(self.winId()), 20, ctypes.byref(enabled), ctypes.sizeof(enabled)
            )
        except (AttributeError, OSError, ValueError):
            pass

    # ================= UI 页面创建 =================

    def _create_app_logo_badge(self, box_size=44, icon_size=30):
        icon_path = os.fspath(application_dir() / "assets" / "icon.png")
        if not os.path.exists(icon_path):
            return None
        badge = QFrame()
        badge.setObjectName("appLogoBadge")
        badge.setFixedSize(box_size, box_size)
        badge.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        badge_layout = QHBoxLayout(badge)
        badge_layout.setContentsMargins(0, 0, 0, 0)
        badge_layout.setAlignment(Qt.AlignCenter)
        logo = self._Label()
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("background: transparent; border: none;")
        logo.setPixmap(QIcon(icon_path).pixmap(icon_size, icon_size))
        badge_layout.addWidget(logo)
        return badge

    def create_home_page(self):
        # Create ScrollArea to contain the home interface, ensuring no overflow on smaller windows
        self.home_scroll = self._ScrollArea()
        self.home_scroll.setObjectName("homeScroll")
        self.home_scroll.setWidgetResizable(True)
        self.home_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.home_scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        self.home_widget = QWidget()
        self.home_widget.setObjectName("homeWidget")
        self.home_widget.setStyleSheet("QWidget#homeWidget { background: transparent; }")
        self.home_scroll.setWidget(self.home_widget)

        self.main_layout = QVBoxLayout(self.home_widget)
        self.main_layout.setContentsMargins(28, 16, 28, 20)
        self.main_layout.setSpacing(14)

        # Title section
        self.home_header_widget = QWidget()
        self.home_header_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        header = QHBoxLayout(self.home_header_widget)
        header.setContentsMargins(0, 2, 0, 2)
        header.setSpacing(14)

        logo_badge = self._create_app_logo_badge(box_size=44, icon_size=30)
        if logo_badge is not None:
            header.addWidget(logo_badge, 0, Qt.AlignVCenter)

        title_container = QVBoxLayout()
        title_container.setContentsMargins(0, 0, 0, 0)
        title_container.setSpacing(2)
        title_container.setAlignment(Qt.AlignVCenter)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(8)

        title_label = self._TitleLabel("SubEmbed")
        title_label.setObjectName('appTitle')
        title_label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        version_badge = self._CaptionLabel(f"v{APP_VERSION}")
        version_badge.setObjectName('versionBadge')
        version_badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

        title_row.addWidget(title_label, 0, Qt.AlignVCenter)
        title_row.addWidget(version_badge, 0, Qt.AlignVCenter)
        title_row.addStretch()

        self.lbl_subtitle = self._CaptionLabel(self.tr("Lightweight and fast subtitle embedding tool"))
        self.lbl_subtitle.setStyleSheet("color: #a0a0a0;")
        self.lbl_subtitle.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        title_container.addLayout(title_row)
        title_container.addWidget(self.lbl_subtitle)

        header.addLayout(title_container, 1)

        self.btn_home_preset_params = self._PushButton(
            FluentIcon.EDIT, self.tr("Preset Parameters"), self
        )
        self.btn_home_preset_params.clicked.connect(lambda: self.switch_to_page('preset_param'))
        header.addWidget(self.btn_home_preset_params, 0, Qt.AlignVCenter)

        self.main_layout.addWidget(self.home_header_widget)

        # Runtime warning banner (visible only when Runtime is missing or outdated)
        self.runtime_banner = QFrame()
        self.runtime_banner.setObjectName("runtimeBanner")
        self.runtime_banner.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        banner_layout = QHBoxLayout(self.runtime_banner)
        banner_layout.setContentsMargins(16, 12, 16, 12)
        banner_layout.setSpacing(10)

        banner_icon = self._IconWidget(FluentIcon.INFO, self.runtime_banner)
        banner_icon.setFixedSize(18, 18)
        self.lbl_runtime_banner = self._Label("")
        self.lbl_runtime_banner.setWordWrap(True)
        self.btn_setup_runtime = self._PrimaryPushButton(
            self.tr("Setup / Upgrade Runtime"), self.runtime_banner
        )
        self.btn_setup_runtime.clicked.connect(self.open_runtime_dialog)
        self.btn_refresh_runtime = self._ToolButton(self.runtime_banner)
        self.btn_refresh_runtime.setIcon(FluentIcon.SYNC)
        self.btn_refresh_runtime.setToolTip(self.tr("Refresh runtime status"))
        self.btn_refresh_runtime.clicked.connect(
            lambda: self._refresh_runtime_status(prompt_if_missing=False)
        )

        banner_layout.addWidget(banner_icon)
        banner_layout.addWidget(self.lbl_runtime_banner, 1)
        banner_layout.addWidget(self.btn_setup_runtime)
        banner_layout.addWidget(self.btn_refresh_runtime)
        self.runtime_banner.setVisible(False)
        self.main_layout.addWidget(self.runtime_banner)

        # Media sources Card
        input_card = self._CardWidget()
        input_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        input_layout = QVBoxLayout(input_card)
        input_layout.setContentsMargins(18, 14, 18, 14)
        input_layout.setSpacing(10)
        
        self.lbl_input_title = self._SubtitleLabel(self.tr("Media and Subtitle Sources"))
        input_layout.addWidget(self.lbl_input_title)
        
        # Video Input Row
        video_block = QVBoxLayout()
        video_block.setSpacing(6)
        self.lbl_video_label = self._StrongBodyLabel(self.tr("Source Video File"))
        video_sub = QHBoxLayout()
        self.video_input = DragDropLineEdit()
        self.video_input.setPlaceholderText(self.tr("Select or drag a video file here..."))
        self.btn_browse_video = self._ToolButton(self)
        self.btn_browse_video.setIcon(FluentIcon.VIDEO)
        video_sub.addWidget(self.video_input)
        video_sub.addWidget(self.btn_browse_video)
        video_block.addWidget(self.lbl_video_label)
        video_block.addLayout(video_sub)
        input_layout.addLayout(video_block)
        
        # Subtitle Input Row
        sub_block = QVBoxLayout()
        sub_block.setSpacing(6)
        self.lbl_sub_label = self._StrongBodyLabel(self.tr("Source Subtitle File"))
        sub_sub = QHBoxLayout()
        self.sub_input = DragDropLineEdit()
        self.sub_input.setPlaceholderText(
            self.tr("Select a subtitle file (supports same-name SRT, ASS, or SSA detection)...")
        )
        self.btn_browse_sub = self._ToolButton(self)
        self.btn_browse_sub.setIcon(FluentIcon.DOCUMENT)
        sub_sub.addWidget(self.sub_input)
        sub_sub.addWidget(self.btn_browse_sub)
        sub_block.addWidget(self.lbl_sub_label)
        sub_block.addLayout(sub_sub)
        input_layout.addLayout(sub_block)
        
        self.main_layout.addWidget(input_card)

        # Output and Encoding Settings Card
        output_card = self._CardWidget()
        output_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        output_layout = QVBoxLayout(output_card)
        output_layout.setContentsMargins(18, 14, 18, 14)
        output_layout.setSpacing(10)
        
        self.lbl_output_title = self._SubtitleLabel(self.tr("Output and Encoding Settings"))
        output_layout.addWidget(self.lbl_output_title)
        
        # Output Directory Row
        output_dir_block = QVBoxLayout()
        output_dir_block.setSpacing(6)
        self.lbl_output_dir_label = self._StrongBodyLabel(self.tr("Output Directory"))
        output_dir_sub = QHBoxLayout()
        self.output_input = DragDropLineEdit()
        self.output_input.setPlaceholderText(self.tr("Defaults to the source video directory..."))
        self.btn_browse_output = self._ToolButton(self)
        self.btn_browse_output.setIcon(FluentIcon.FOLDER)
        output_dir_sub.addWidget(self.output_input)
        output_dir_sub.addWidget(self.btn_browse_output)
        output_dir_block.addWidget(self.lbl_output_dir_label)
        output_dir_block.addLayout(output_dir_sub)
        output_layout.addLayout(output_dir_block)
        
        # Filename & Format Row
        name_format_row = QHBoxLayout()
        name_format_row.setSpacing(16)
        
        filename_block = QVBoxLayout()
        filename_block.setSpacing(6)
        self.lbl_filename_label = self._StrongBodyLabel(self.tr("Output Filename"))
        self.filename_input = self._LineEdit()
        self.filename_input.setPlaceholderText(self.tr("Defaults to the input filename..."))
        filename_block.addWidget(self.lbl_filename_label)
        filename_block.addWidget(self.filename_input)
        name_format_row.addLayout(filename_block, 3)
        
        format_block = QVBoxLayout()
        format_block.setSpacing(6)
        self.lbl_format_label = self._StrongBodyLabel(self.tr("Container Format"))
        self.format_combo = self._ComboBox()
        self.format_combo.addItems(['mp4', 'mkv', 'mov'])
        self.format_combo.setMinimumWidth(120)
        format_block.addWidget(self.lbl_format_label)
        format_block.addWidget(self.format_combo)
        name_format_row.addLayout(format_block, 1)
        
        output_layout.addLayout(name_format_row)
        
        # Preset Row
        preset_block = QVBoxLayout()
        preset_block.setSpacing(6)
        self.lbl_preset_label = self._StrongBodyLabel(self.tr("Encoding Preset"))
        
        preset_combo_layout = QHBoxLayout()
        preset_combo_layout.setSpacing(8)
        self.preset_combo = self._ComboBox()
        self.preset_combo.setMinimumWidth(220)
        preset_combo_layout.addWidget(self.preset_combo)

        self.btn_open_user_presets = self._PushButton(
            FluentIcon.FOLDER, self.tr("Open User Presets"), self
        )
        self.btn_open_user_presets.clicked.connect(self.open_user_presets_dir)
        preset_combo_layout.addWidget(self.btn_open_user_presets)

        self.btn_refresh_presets = self._ToolButton(self)
        self.btn_refresh_presets.setIcon(FluentIcon.SYNC)
        self.btn_refresh_presets.setToolTip(self.tr("Refresh presets"))
        self.btn_refresh_presets.clicked.connect(self.refresh_presets_action)
        preset_combo_layout.addWidget(self.btn_refresh_presets)

        preset_combo_layout.addStretch()
        preset_block.addWidget(self.lbl_preset_label)
        preset_block.addLayout(preset_combo_layout)
        
        # Preset description card
        self.preset_desc_card = QFrame()
        self.preset_desc_card.setObjectName("presetDescCard")
        desc_card_layout = QHBoxLayout(self.preset_desc_card)
        desc_card_layout.setContentsMargins(12, 10, 12, 10)
        desc_card_layout.setSpacing(8)
        
        info_icon = self._IconWidget(FluentIcon.INFO, self.preset_desc_card)
        info_icon.setFixedSize(16, 16)
        
        self.preset_desc = self._CaptionLabel(self.tr("Preset description: select a preset"))
        self.preset_desc.setWordWrap(True)
        
        desc_card_layout.addWidget(info_icon)
        desc_card_layout.addWidget(self.preset_desc, 1)
        preset_block.addWidget(self.preset_desc_card)
        
        output_layout.addLayout(preset_block)
        
        self.main_layout.addWidget(output_card)
 
        # Add to Queue Button
        self.btn_start = self._PrimaryPushButton(self.tr("Add to Task Queue"), self)
        self.btn_start.setMinimumHeight(44)
        self.btn_start.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.btn_start.setIcon(FluentIcon.ADD)
        self.main_layout.addWidget(self.btn_start)
        self.main_layout.addStretch(1)
 
        self.btn_browse_video.clicked.connect(self.browse_video)
        self.btn_browse_sub.clicked.connect(self.browse_subtitle)
        self.btn_browse_output.clicked.connect(self.browse_output)
        self.btn_start.clicked.connect(self.add_to_queue_action)
        self.preset_combo.currentIndexChanged.connect(self.update_preset_desc)
        self.video_input.textChanged.connect(self.on_video_changed)
 
        self.stacked_widget.addWidget(self.home_scroll)
        self.pages['home'] = self.home_scroll
 
    def create_preset_param_page(self):
        self.preset_param_scroll = self._ScrollArea()
        self.preset_param_scroll.setObjectName("presetParamScroll")
        self.preset_param_scroll.setWidgetResizable(True)
        self.preset_param_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.preset_param_scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        self.preset_param_widget_container = QWidget()
        self.preset_param_widget_container.setObjectName("presetParamWidgetContainer")
        self.preset_param_widget_container.setStyleSheet("QWidget#presetParamWidgetContainer { background: transparent; }")
        self.preset_param_scroll.setWidget(self.preset_param_widget_container)

        layout = QVBoxLayout(self.preset_param_widget_container)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(24)

        # Header Title and Subtitle (Generic custom parameters description)
        title_layout = QHBoxLayout()
        
        title_container = QVBoxLayout()
        title_container.setSpacing(4)
        
        self.preset_param_title_label = self._TitleLabel(self.tr("Preset Parameters"))
        self.preset_param_title_label.setObjectName('appTitle')
        
        self.preset_param_subtitle_label = self._CaptionLabel(
            self.tr("Fine-tune the selected preset (keep the defaults if you are unsure)")
        )
        self.preset_param_subtitle_label.setStyleSheet("color: #a0a0a0; font-size: 13px;")
        
        title_container.addWidget(self.preset_param_title_label)
        title_container.addWidget(self.preset_param_subtitle_label)
        title_layout.addLayout(title_container)
        title_layout.addStretch()
        
        # 恢复默认按钮
        self.btn_reset_params = self._PushButton(self.tr("Restore Defaults"), self)
        self.btn_reset_params.setIcon(FluentIcon.HISTORY)
        self.btn_reset_params.clicked.connect(self.reset_params_action)
        title_layout.addWidget(self.btn_reset_params)
        
        layout.addLayout(title_layout)

        # Add vpy_param_widget directly to the page's layout
        layout.addWidget(self.vpy_param_widget)
        
        layout.addStretch()

        self.stacked_widget.addWidget(self.preset_param_scroll)
        self.pages['preset_param'] = self.preset_param_scroll

    def reset_params_action(self):
        self.vpy_param_widget.reset_defaults()
 
    def create_log_page(self):
        self.log_widget = self._SimpleCardWidget()
        layout = QVBoxLayout(self.log_widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        self.lbl_log_title = self._Label(self.tr("Log Output"))
        self.lbl_log_title.setObjectName('appTitle')
        layout.addWidget(self.lbl_log_title)
        
        self.log_output = self._TextEdit()
        self.log_output.setReadOnly(True)
        # 限制日志框最大行数，防止长时间运行内存占用过多及界面卡死
        self.log_output.document().setMaximumBlockCount(2000)
        # 保持终端控制台风格，并跟随当前主题。
        from qfluentwidgets import isDarkTheme
        self._apply_log_theme(dark=isDarkTheme())
        layout.addWidget(self.log_output)
        
        # 填充历史日志
        for event in self.log_history:
            self.log_output.append(self._render_log_event(event))
        
        self.btn_export_log = self._PushButton(self.tr("Export Log"))
        self.btn_export_log.clicked.connect(self.export_log)
        layout.addWidget(self.btn_export_log, alignment=Qt.AlignLeft)
        
        self.stacked_widget.addWidget(self.log_widget)
        self.pages['log'] = self.log_widget
 
    def create_queue_page(self):
        self.queue_widget = self._SimpleCardWidget()
        layout = QVBoxLayout(self.queue_widget)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Title bar with Clear Button
        title_layout = QHBoxLayout()
        self.lbl_queue_title = self._TitleLabel(self.tr("Task Queue"))
        self.lbl_queue_title.setObjectName('appTitle')
        title_layout.addWidget(self.lbl_queue_title)
        
        title_layout.addStretch()
        
        self.btn_clear_queue = self._PushButton(self.tr("Clear Queue"), self)
        self.btn_clear_queue.setIcon(FluentIcon.DELETE)
        self.btn_clear_queue.clicked.connect(self.clear_queue_action)
        title_layout.addWidget(self.btn_clear_queue)
        
        layout.addLayout(title_layout)
 
        self.queue_scroll = self._ScrollArea()
        self.queue_scroll.setWidgetResizable(True)
        self.queue_scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")
        
        self.queue_scroll_content = QWidget()
        self.queue_scroll_content.setStyleSheet("background: transparent;")
        self.queue_layout = QVBoxLayout(self.queue_scroll_content)
        self.queue_layout.setAlignment(Qt.AlignTop)
        self.queue_layout.setSpacing(8)
        
        self.queue_scroll.setWidget(self.queue_scroll_content)
        layout.addWidget(self.queue_scroll)
        
        self.stacked_widget.addWidget(self.queue_widget)
        self.pages['queue'] = self.queue_widget
 
    def create_settings_page(self):
        self.settings_scroll = self._ScrollArea()
        self.settings_scroll.setObjectName("settingsScroll")
        self.settings_scroll.setWidgetResizable(True)
        self.settings_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.settings_scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        self.settings_widget = QWidget()
        self.settings_widget.setObjectName("settingsWidget")
        self.settings_widget.setStyleSheet("QWidget#settingsWidget { background: transparent; }")
        self.settings_scroll.setWidget(self.settings_widget)

        layout = QVBoxLayout(self.settings_widget)
        layout.setContentsMargins(28, 20, 28, 20)
        layout.setSpacing(16)

        self.lbl_settings_title = self._TitleLabel(self.tr("Settings"))
        self.lbl_settings_title.setObjectName("appTitle")
        layout.addWidget(self.lbl_settings_title)

        # 1. Appearance & Language Card
        appearance_card = self._CardWidget()
        appearance_layout = QVBoxLayout(appearance_card)
        appearance_layout.setContentsMargins(20, 18, 20, 18)
        appearance_layout.setSpacing(14)

        self.lbl_appearance_title = self._SubtitleLabel(self.tr("Appearance and Language"))
        appearance_layout.addWidget(self.lbl_appearance_title)

        # Theme row
        theme_row = QHBoxLayout()
        theme_row.setSpacing(12)
        theme_text_col = QVBoxLayout()
        theme_text_col.setSpacing(2)
        self.lbl_theme_row_title = self._StrongBodyLabel(self.tr("Theme"))
        self.lbl_theme_row_desc = self._CaptionLabel(
            self.tr("Choose between dark and light interface styles")
        )
        self.lbl_theme_row_desc.setStyleSheet("color: #909090;")
        theme_text_col.addWidget(self.lbl_theme_row_title)
        theme_text_col.addWidget(self.lbl_theme_row_desc)
        theme_row.addLayout(theme_text_col, 1)

        self.theme_combo = self._ComboBox()
        self.theme_combo.setMinimumWidth(140)
        self.theme_combo.addItem(self.tr("Dark"), userData="dark")
        self.theme_combo.addItem(self.tr("Light"), userData="light")
        self._sync_theme_combo()
        self.theme_combo.currentIndexChanged.connect(self.on_theme_combo_changed)
        theme_row.addWidget(self.theme_combo)
        appearance_layout.addLayout(theme_row)

        # Language row
        lang_row = QHBoxLayout()
        lang_row.setSpacing(8)
        lang_text_col = QVBoxLayout()
        lang_text_col.setSpacing(2)
        self.lbl_lang_row_title = self._StrongBodyLabel(self.tr("Language"))
        self.lbl_lang_row_desc = self._CaptionLabel(
            self.tr("Switch UI and preset display language (drop .ts/.qm into i18n/)")
        )
        self.lbl_lang_row_desc.setStyleSheet("color: #909090;")
        lang_text_col.addWidget(self.lbl_lang_row_title)
        lang_text_col.addWidget(self.lbl_lang_row_desc)
        lang_row.addLayout(lang_text_col, 1)

        self.language_combo = self._ComboBox()
        self.language_combo.setMinimumWidth(160)
        self._populate_language_combo(refresh=True)
        self.language_combo.currentIndexChanged.connect(self.on_language_combo_changed)
        lang_row.addWidget(self.language_combo)

        self.btn_open_i18n_dir = self._ToolButton(self)
        self.btn_open_i18n_dir.setIcon(FluentIcon.FOLDER)
        self.btn_open_i18n_dir.setToolTip(self.tr("Open Languages Folder"))
        self.btn_open_i18n_dir.clicked.connect(self.open_languages_dir)
        lang_row.addWidget(self.btn_open_i18n_dir)

        self.btn_refresh_langs = self._ToolButton(self)
        self.btn_refresh_langs.setIcon(FluentIcon.SYNC)
        self.btn_refresh_langs.setToolTip(self.tr("Refresh languages"))
        self.btn_refresh_langs.clicked.connect(self.refresh_languages_action)
        lang_row.addWidget(self.btn_refresh_langs)
        appearance_layout.addLayout(lang_row)

        layout.addWidget(appearance_card)

        # 2. Runtime & Updates Card
        runtime_card = self._CardWidget()
        runtime_card_layout = QVBoxLayout(runtime_card)
        runtime_card_layout.setContentsMargins(20, 18, 20, 18)
        runtime_card_layout.setSpacing(14)

        self.lbl_runtime_card_title = self._SubtitleLabel(self.tr("Runtime and Updates"))
        runtime_card_layout.addWidget(self.lbl_runtime_card_title)

        rt_row = QHBoxLayout()
        rt_row.setSpacing(12)
        rt_text_col = QVBoxLayout()
        rt_text_col.setSpacing(2)
        self.lbl_runtime_row_title = self._StrongBodyLabel(self.tr("Runtime Components"))
        self.lbl_runtime_status_value = self._CaptionLabel("")
        rt_text_col.addWidget(self.lbl_runtime_row_title)
        rt_text_col.addWidget(self.lbl_runtime_status_value)
        rt_row.addLayout(rt_text_col, 1)

        self.btn_manage_runtime = self._PushButton(self.tr("Manage Runtime"), self)
        self.btn_manage_runtime.clicked.connect(self.open_runtime_dialog)
        rt_row.addWidget(self.btn_manage_runtime)
        runtime_card_layout.addLayout(rt_row)
        self._update_about_runtime_status()

        upd_row = QHBoxLayout()
        upd_row.setSpacing(12)
        upd_text_col = QVBoxLayout()
        upd_text_col.setSpacing(2)
        self.lbl_update_row_title = self._StrongBodyLabel(self.tr("Application Updates"))
        self.lbl_update_row_desc = self._CaptionLabel(
            self.tr("Current version: v{version}").format(version=APP_VERSION)
        )
        self.lbl_update_row_desc.setStyleSheet("color: #909090;")
        upd_text_col.addWidget(self.lbl_update_row_title)
        upd_text_col.addWidget(self.lbl_update_row_desc)
        upd_row.addLayout(upd_text_col, 1)

        self.btn_check_update = self._PushButton(
            FluentIcon.UPDATE, self.tr("Check for Updates"), self
        )
        self.btn_check_update.clicked.connect(self.check_for_updates_action)
        upd_row.addWidget(self.btn_check_update)
        runtime_card_layout.addLayout(upd_row)

        layout.addWidget(runtime_card)

        # 3. About SubEmbed Card (flush-left pixel-aligned metadata rows)
        info_card = self._CardWidget()
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(20, 18, 20, 18)
        info_layout.setSpacing(12)

        about_header = QHBoxLayout()
        about_header.setSpacing(14)
        about_logo = self._create_app_logo_badge(box_size=48, icon_size=34)
        if about_logo is not None:
            about_header.addWidget(about_logo, 0, Qt.AlignVCenter)

        title_v_layout = QVBoxLayout()
        title_v_layout.setContentsMargins(0, 0, 0, 0)
        title_v_layout.setSpacing(2)
        title_v_layout.setAlignment(Qt.AlignVCenter)
        title_line = QHBoxLayout()
        title_line.setSpacing(10)
        app_name = self._SubtitleLabel("SubEmbed")
        version_label = self._StrongBodyLabel(f"v{APP_VERSION}")
        version_label.setStyleSheet("color: #0078D4;")
        title_line.addWidget(app_name)
        title_line.addWidget(version_label)
        title_line.addStretch()
        self.lbl_about_subtitle = self._CaptionLabel(
            self.tr("Lightweight portable subtitle embedding tool")
        )
        self.lbl_about_subtitle.setStyleSheet("color: #909090;")
        title_v_layout.addLayout(title_line)
        title_v_layout.addWidget(self.lbl_about_subtitle)
        about_header.addLayout(title_v_layout, 1)
        info_layout.addLayout(about_header)

        self.lbl_info_title = self._StrongBodyLabel(self.tr("About SubEmbed"))
        info_layout.addWidget(self.lbl_info_title)

        def _make_meta_row(label_widget, value_widget):
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(12)
            label_widget.setFixedWidth(96)
            label_widget.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            value_widget.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            row.addWidget(label_widget)
            row.addWidget(value_widget, 1)
            return row

        self.lbl_author_label = self._Label(self.tr("Author:"))
        info_layout.addLayout(_make_meta_row(self.lbl_author_label, self._Label("Jeoitim Yip")))

        self.lbl_github_label = self._Label(self.tr("GitHub:"))
        repo_url = "https://github.com/Jeoitim/sub-embed"
        github_link = self._Label(
            f'<a href="{repo_url}" style="color: #0078D4; text-decoration: none;">{repo_url}</a>'
        )
        github_link.setOpenExternalLinks(True)
        github_link.setTextFormat(Qt.RichText)
        github_link.setTextInteractionFlags(Qt.TextBrowserInteraction)
        info_layout.addLayout(_make_meta_row(self.lbl_github_label, github_link))

        self.lbl_license_label = self._Label(self.tr("License:"))
        info_layout.addLayout(_make_meta_row(self.lbl_license_label, self._Label("MIT License")))

        layout.addWidget(info_card)

        # 4. Dependencies & Acknowledgements Card
        deps_card = self._CardWidget()
        deps_layout = QVBoxLayout(deps_card)
        deps_layout.setContentsMargins(20, 18, 20, 18)
        deps_layout.setSpacing(10)

        self.lbl_deps_title = self._SubtitleLabel(self.tr("Dependencies and Acknowledgements"))
        deps_layout.addWidget(self.lbl_deps_title)

        pyside_layout = QHBoxLayout()
        self.lbl_pyside_desc = self._Label(self.tr("• <b>PySide6</b>: Official Python bindings for Qt 6"))
        pyside_layout.addWidget(self.lbl_pyside_desc)
        pyside_layout.addStretch()
        self.btn_pyside_link = self._HyperlinkButton(
            "https://pypi.org/project/PySide6/", self.tr("Official Link"), self
        )
        pyside_layout.addWidget(self.btn_pyside_link)
        deps_layout.addLayout(pyside_layout)

        pysf_layout = QHBoxLayout()
        self.lbl_pysf_desc = self._Label(
            self.tr("• <b>PySide6-Fluent-Widgets</b>: Fluent Design widgets for PySide6")
        )
        pysf_layout.addWidget(self.lbl_pysf_desc)
        pysf_layout.addStretch()
        self.btn_pysf_link = self._HyperlinkButton(
            "https://pypi.org/project/PySide6-Fluent-Widgets/", self.tr("Official Link"), self
        )
        pysf_layout.addWidget(self.btn_pysf_link)
        deps_layout.addLayout(pysf_layout)

        ffmpeg_layout = QHBoxLayout()
        self.lbl_ffmpeg_desc = self._Label(self.tr("• <b>FFmpeg</b>: Fast and powerful audio/video codecs"))
        ffmpeg_layout.addWidget(self.lbl_ffmpeg_desc)
        ffmpeg_layout.addStretch()
        self.btn_ffmpeg_link = self._HyperlinkButton("https://ffmpeg.org/", self.tr("Official Link"), self)
        ffmpeg_layout.addWidget(self.btn_ffmpeg_link)
        deps_layout.addLayout(ffmpeg_layout)

        vs_layout = QHBoxLayout()
        self.lbl_vs_desc = self._Label(
            self.tr("• <b>VapourSynth</b>: Modern open-source video processing framework")
        )
        vs_layout.addWidget(self.lbl_vs_desc)
        vs_layout.addStretch()
        self.btn_vs_link = self._HyperlinkButton(
            "https://www.vapoursynth.com/", self.tr("Official Link"), self
        )
        vs_layout.addWidget(self.btn_vs_link)
        deps_layout.addLayout(vs_layout)

        self.lbl_special_thanks = self._CaptionLabel(
            self.tr("Special thanks to all open-source contributors supporting this project and its dependencies.")
        )
        self.lbl_special_thanks.setStyleSheet("color: #909090;")
        deps_layout.addWidget(self.lbl_special_thanks)

        layout.addWidget(deps_card)
        layout.addStretch()

        self.stacked_widget.addWidget(self.settings_scroll)
        self.pages['settings'] = self.settings_scroll

    # ================= 辅助函数与事件 =================

    def switch_to_page(self, name):
        if self.pages.get(name) is None:
            if name == 'home':
                self.create_home_page()
            elif name == 'preset_param':
                self.create_preset_param_page()
            elif name == 'log':
                self.create_log_page()
            elif name == 'queue':
                self.create_queue_page()
            elif name == 'settings':
                self.create_settings_page()
        widget = self.pages.get(name)
        if widget:
            self.stacked_widget.setCurrentWidget(widget)

    def load_presets(self):
        current_sel = self.preset_combo.currentData()

        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()

        presets = self.engine.get_presets()
        self._presets = presets
        for name, data in presets.items():
            # Resolve preset localization metadata (default language needs no locales block)
            metadata = data.get("metadata", {})
            lang_data = resolve_preset_locale(metadata, self.lang)
            translated_name = lang_data.get("name", name) if isinstance(lang_data, dict) else name
            if data.get("source") == "user":
                user_tag = self.tr(" [User]")
                translated_name = f"{translated_name}{user_tag}"
            self.preset_combo.addItem(translated_name, userData=name)

        self.preset_combo.blockSignals(False)

        if current_sel:
            index = self.preset_combo.findData(current_sel)
            if index != -1:
                self.preset_combo.setCurrentIndex(index)
            elif presets:
                self.preset_combo.setCurrentIndex(0)
        else:
            index = self.preset_combo.findData("Default")
            if index == -1:
                index = self.preset_combo.findData("默认")
            if index != -1:
                self.preset_combo.setCurrentIndex(index)
            elif presets:
                self.preset_combo.setCurrentIndex(0)
        self.update_preset_desc()

    def refresh_presets_action(self):
        self.load_presets()
        InfoBar.success(
            title=self.tr("Information"),
            content=self.tr("Presets reloaded ({count} found).").format(count=len(self._presets)),
            parent=self,
            position=InfoBarPosition.TOP_RIGHT,
            duration=2000,
        )

    def open_user_presets_dir(self):
        user_dir = self.engine.get_user_presets_dir()
        QDesktopServices.openUrl(QUrl.fromLocalFile(user_dir))

    def _refresh_runtime_status(self, prompt_if_missing: bool = False):
        status = self.engine.refresh_runtime()
        self._runtime_status = status
        self._update_runtime_banner()
        self._update_about_runtime_status()
        if not status.ok and prompt_if_missing and not self._runtime_prompt_shown:
            self._runtime_prompt_shown = True
            self.open_runtime_dialog()
        return status

    def _update_runtime_banner(self):
        if not hasattr(self, "runtime_banner"):
            return
        status = self._runtime_status
        if status.ok:
            self.runtime_banner.setVisible(False)
            return
        msg = self.tr(
            "Missing required runtime binaries ({files}). Download the official bundle or place your own into components/."
        ).format(files=", ".join(status.missing_files))
        self.lbl_runtime_banner.setText(msg)
        self.runtime_banner.setVisible(True)

    def _update_about_runtime_status(self):
        if not hasattr(self, "lbl_runtime_status_value"):
            return
        status = self._runtime_status
        if status.reason == "ok":
            self.lbl_runtime_status_value.setText(
                self.tr("Official Bundle ({version})").format(
                    version=status.installed_version or RECOMMENDED_RUNTIME_VERSION
                )
            )
            self.lbl_runtime_status_value.setStyleSheet("color: #28a745; font-weight: bold;")
        elif status.reason == "ok_custom":
            self.lbl_runtime_status_value.setText(self.tr("Custom Runtime (Ready)"))
            self.lbl_runtime_status_value.setStyleSheet("color: #28a745; font-weight: bold;")
        elif status.reason == "ok_outdated_bundle":
            self.lbl_runtime_status_value.setText(
                self.tr("Official Bundle ({installed}, recommended {recommended})").format(
                    installed=status.installed_version or "-",
                    recommended=status.recommended_version,
                )
            )
            self.lbl_runtime_status_value.setStyleSheet("color: #d97706; font-weight: bold;")
        else:
            self.lbl_runtime_status_value.setText(
                self.tr("Missing ({files})").format(
                    files=", ".join(status.missing_files)
                )
            )
            self.lbl_runtime_status_value.setStyleSheet("color: #dc3545; font-weight: bold;")

    def open_runtime_dialog(self):
        status = self.engine.get_runtime_status()
        self._runtime_status = status
        dialog = RuntimeSetupDialog(self.engine.bundle_dir, status, self)
        dialog.exec()
        self._refresh_runtime_status(prompt_if_missing=False)
        if dialog.deployed and self._runtime_status.ok:
            self.load_presets()
            InfoBar.success(
                title=self.tr("Runtime Ready"),
                content=self.tr("Runtime components ({version}) are verified and ready to use.").format(
                    version=self._runtime_status.installed_version or RECOMMENDED_RUNTIME_VERSION
                ),
                parent=self,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
            )

    def check_for_updates_action(self):
        if self._update_checker and self._update_checker.isRunning():
            return
        self.btn_check_update.setEnabled(False)
        self.btn_check_update.setText(self.tr("Checking..."))
        self._update_checker = CoreUpdateChecker(APP_VERSION, parent=self)
        self._update_checker.update_found.connect(self._on_update_found)
        self._update_checker.up_to_date.connect(self._on_update_up_to_date)
        self._update_checker.failed.connect(self._on_update_failed)
        self._update_checker.start()

    def _restore_update_button(self):
        if hasattr(self, "btn_check_update"):
            self.btn_check_update.setEnabled(True)
            self.btn_check_update.setText(self.tr("Check for Updates"))

    def _on_update_found(self, update_info):
        self._restore_update_button()
        dialog = CoreUpdateDialog(update_info, self)
        dialog.exec()

    def _on_update_up_to_date(self, version: str):
        self._restore_update_button()
        InfoBar.success(
            title=self.tr("Up to Date"),
            content=self.tr("You are running the latest version (v{version}).").format(version=version),
            parent=self,
            position=InfoBarPosition.TOP_RIGHT,
            duration=3000,
        )

    def _on_update_failed(self, error_msg: str):
        self._restore_update_button()
        InfoBar.error(
            title=self.tr("Update Check Failed"),
            content=error_msg,
            parent=self,
            position=InfoBarPosition.TOP_RIGHT,
            duration=4000,
        )
 
    def update_preset_desc(self):
        presets = self._presets or self.engine.get_presets()
        current_name = self.preset_combo.currentData()
        if current_name in presets:
            preserved_values = None
            if self._loaded_param_preset == current_name:
                preserved_values = self.vpy_param_widget.get_values()
            data = presets[current_name]
            desc = data.get("desc", "")
            is_vpy = data.get("is_vpy", False)
            cmd_template = data.get("cmd_template", "")
            
            # Runtime preset content stays self-contained because it cannot be extracted by lupdate.
            metadata = data.get("metadata", {})
            lang_data = resolve_preset_locale(metadata, self.lang)
            translated_desc = lang_data.get("desc", None) if isinstance(lang_data, dict) else None
            
            if not translated_desc:
                translated_desc = desc

            if not data.get("is_compatible", True):
                reason = data.get("incompatibility_reason")
                if reason == "schema_version":
                    detail = self.tr("schema v{version}").format(version=data.get("schema_version", "?"))
                else:
                    detail = self.tr("Core v{version}+").format(version=data.get("min_core_version") or "?")
                self.preset_desc.setText(
                    self.tr("This preset requires updating SubEmbed before use ({detail}).").format(
                        detail=detail
                    )
                )
                self.preset_desc.setTextColor(QColor("#d97706"), QColor("#fbbf24"))
            else:
                self.preset_desc.setText(
                    self.tr("Preset description: {description}").format(description=translated_desc)
                )
                self.preset_desc.setTextColor(QColor("#606060"), QColor("#d0d0d0"))
            
            # 格式选择框状态与自定义格式显示
            format_match = re.search(r'\{format:([^}]+)\}', cmd_template) if cmd_template else None
            if format_match:
                custom_format = format_match.group(1)
                self.format_combo.blockSignals(True)
                # 清理并添加标准格式 + 自定义格式（如果不在标准格式中）
                self.format_combo.clear()
                standard_formats = ['mp4', 'mkv', 'mov']
                self.format_combo.addItems(standard_formats)
                if custom_format not in standard_formats:
                    self.format_combo.addItem(custom_format)
                self.format_combo.setCurrentText(custom_format)
                self.format_combo.blockSignals(False)
                self.format_combo.setEnabled(False)
            else:
                # 恢复标准格式列表，并尽可能保留先前的选择
                current_format = self.format_combo.currentText()
                standard_formats = ['mp4', 'mkv', 'mov']
                preserved_format = current_format if current_format in standard_formats else 'mp4'
                
                self.format_combo.blockSignals(True)
                self.format_combo.clear()
                self.format_combo.addItems(standard_formats)
                self.format_combo.setCurrentText(preserved_format)
                self.format_combo.blockSignals(False)
                self.format_combo.setEnabled(True)
                
            # 动态加载并确保参数调节 sidebar 常驻
            nav_item = self.navigation_interface.panel.items.get('preset_param')
            if nav_item:
                nav_item.widget.show()
                
            params = data.get("metadata", {}).get("parameters", [])
            if params:
                # 针对已配置的自定义参数列表进行多语言本地化翻译映射
                param_translations = lang_data.get("parameters", {}) if isinstance(lang_data, dict) else {}
                localized_params = []
                for p in params:
                    p_copy = p.copy()
                    pid = p.get("id")
                    
                    if isinstance(param_translations, dict) and pid in param_translations:
                        trans = param_translations[pid]
                        if isinstance(trans, dict):
                            if "name" in trans:
                                p_copy["name"] = trans["name"]
                            if "group" in trans:
                                p_copy["group"] = trans["group"]
                            if "tooltip" in trans:
                                p_copy["tooltip"] = trans["tooltip"]
                            option_translations = trans.get("options")
                            source_options = p.get("options")
                            if isinstance(source_options, list):
                                if isinstance(option_translations, dict):
                                    p_copy["option_labels"] = [
                                        option_translations.get(
                                            option,
                                            option_translations.get(str(option), str(option)),
                                        )
                                        for option in source_options
                                    ]
                                elif (
                                    isinstance(option_translations, list)
                                    and len(option_translations) == len(source_options)
                                ):
                                    p_copy["option_labels"] = option_translations
                                
                    # Localize legacy presets that predate the locales metadata block.
                    if p_copy.get("group") == "几何变换":
                        p_copy["group"] = self.tr("Geometry")
                    elif p_copy.get("group") == "尺寸调整":
                        p_copy["group"] = self.tr("Resize")
                            
                    localized_params.append(p_copy)
                params = localized_params
            else:
                # 默认基础参数列表，使传统 ffmpeg 预设或无参预设也支持基础的 VapourSynth 几何变换与缩放
                params = [
                    {
                        "id": "sub_engine",
                        "name": self.tr("Subtitle Engine"),
                        "type": "select",
                        "default": "subtext",
                        "options": ["subtext", "vsfiltermod"],
                        "option_labels": [
                            self.tr("Subtext (Default)"),
                            self.tr("VSFilterMod (Compatibility)"),
                        ],
                        "group": self.tr("General"),
                        "order": 1,
                        "tooltip": self.tr("Select the subtitle rendering backend")
                    },
                    {
                        "id": "flip_horizontal",
                        "name": self.tr("Horizontal Flip (Flip H)"),
                        "type": "bool",
                        "default": False,
                        "group": self.tr("Geometry"),
                        "order": 2,
                        "tooltip": self.tr("Mirror the video horizontally")
                    },
                    {
                        "id": "flip_vertical",
                        "name": self.tr("Vertical Flip (Flip V)"),
                        "type": "bool",
                        "default": False,
                        "group": self.tr("Geometry"),
                        "order": 3,
                        "tooltip": self.tr("Flip the video vertically")
                    },
                    {
                        "id": "resize_scale",
                        "name": self.tr("Resize Scale"),
                        "type": "slider",
                        "default": "1.0",
                        "options": ["1.0", "0.75", "0.5", "0.25"],
                        "group": self.tr("Resize"),
                        "order": 4,
                        "tooltip": self.tr("Scale the video resolution using fixed steps")
                    }
                ]
            self.vpy_param_widget.load_params(params)
            if preserved_values:
                self.vpy_param_widget.set_values(preserved_values)
            self._loaded_param_preset = current_name

    def on_video_changed(self, video_path):
        if not video_path or not os.path.isfile(video_path): return
        video_dir = os.path.dirname(video_path)
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        
        # 自动更新文件名与输出目录
        self.filename_input.setText(video_name)
        self.output_input.setText(video_dir)
        
        # 自动检测同名外部字幕（先清空，防止旧字幕残留）
        self.sub_input.clear()
        for ext in ['.srt', '.ass', '.ssa']:
            sub_path = os.path.join(video_dir, video_name + ext)
            if os.path.exists(sub_path):
                self.sub_input.setText(sub_path)
                break

    def browse_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select Video"), "", self.tr("Video Files (*.mp4 *.mov *.mkv)")
        )
        if file_path: self.video_input.setText(file_path)

    def browse_subtitle(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select Subtitles"), "", self.tr("Subtitle Files (*.srt *.ass *.ssa)")
        )
        if file_path: self.sub_input.setText(file_path)

    def browse_output(self):
        dir_path = QFileDialog.getExistingDirectory(self, self.tr("Select Output Directory"), "")
        if dir_path:
            self.output_input.setText(dir_path)
            if self.video_input.text():
                self.filename_input.setText(os.path.splitext(os.path.basename(self.video_input.text()))[0])

    def export_log(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, self.tr("Export Log"), "", self.tr("Text Files (*.txt)")
        )
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.log_output.toPlainText())

    def truncate_string(self, text, max_len=25):
        if len(text) <= max_len: return text
        half = (max_len - 3) // 2
        return f"{text[:half]}...{text[-half:]}"

    def show_warning(self, title, content):
        w = self._MessageBox(title, content, self)
        w.hideCancelButton()
        w.exec()

    def show_critical(self, title, content):
        w = self._MessageBox(title, content, self)
        w.hideCancelButton()
        w.exec()

    def clear_queue_action(self):
        is_running = any(t.status is TaskStatus.ENCODING for t in self.engine.queue)
        if is_running:
            confirm = self._MessageBox(
                self.tr("Warning"),
                self.tr("Active tasks are in progress. Clearing the queue will cancel them. Continue?"),
                self,
            )
            if not confirm.exec():
                return
        else:
            confirm = self._MessageBox(
                self.tr("Information"), self.tr("Clear all tasks from the queue?"), self
            )
            if not confirm.exec():
                return

        # 调用引擎清空任务
        self.engine.clear_queue()

        # 从 UI 布局中删除所有任务卡片
        while self.queue_layout.count() > 0:
            item = self.queue_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        
        self.task_widgets.clear()
        
        # 隐藏全局进度条
        self.global_progress.setVisible(False)
        self.global_progress.setValue(0)

    # ================= 核心业务：队列控制 =================

    def add_to_queue_action(self):
        video = self.video_input.text()
        sub = self.sub_input.text()
        output_dir = self.output_input.text()
        filename = self.filename_input.text() or None
        format_val = self.format_combo.currentText()

        if not video:
            self.show_warning(self.tr("Warning"), self.tr("Please select a video file."))
            return

        # 运行前自检 Runtime 底座
        runtime_status = self._refresh_runtime_status(prompt_if_missing=False)
        if not runtime_status.ok:
            self.open_runtime_dialog()
            return

        if not output_dir:
            output_dir = os.path.dirname(video)
            self.output_input.setText(output_dir)

        if not filename:
            filename = os.path.splitext(os.path.basename(video))[0]
            self.filename_input.setText(filename)

        output_path = os.path.join(output_dir, f"{filename}.{format_val}")
        if os.path.exists(output_path):
            self.show_warning(
                self.tr("Warning"),
                self.tr("Output file already exists:\n{path}\n\nChange the filename or output directory and try again.").format(
                    path=output_path
                ),
            )
            return

        current_preset = self.preset_combo.currentData()
        presets = self._presets or self.engine.get_presets()
        if current_preset in presets:
            if not presets[current_preset].get("is_compatible", True):
                self.show_warning(
                    self.tr("Warning"),
                    self.tr("This preset requires updating SubEmbed before use."),
                )
                return
            try:
                # 收集 VapourSynth 的动态参数值
                param_values = self.vpy_param_widget.get_values() if hasattr(self, 'vpy_param_widget') else None
                
                task = self.engine.add_to_queue(video, sub, output_dir, filename, format_val, current_preset, param_values)
                self.switch_to_page('queue')
                self.navigation_interface.setCurrentItem('queue')
                self.create_task_widget(task)

            except ValueError as e:
                self.show_critical(self.tr("Error"), translate_engine_error(e))

    def create_task_widget(self, task):
        card = QFrame()
        card.setObjectName("taskCard")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        info_label = self._Label()
        info_label.setWordWrap(True)
        
        status_label = self._Label(self.tr("Waiting"))
        status_label.setFixedWidth(80)
        status_label.setAlignment(Qt.AlignCenter)
        
        cancel_btn = self._ToolButton(self)
        cancel_btn.setIcon(FluentIcon.CLOSE)
        cancel_btn.setFixedWidth(36)
        cancel_btn.clicked.connect(lambda: self.engine.cancel_task(task.task_id))
        
        layout.addWidget(info_label, 1)
        layout.addWidget(status_label)
        layout.addWidget(cancel_btn)
        
        self.queue_layout.addWidget(card)
        
        self.task_widgets[task.task_id] = {
            "card": card,
            "info": info_label,
            "status": status_label,
            "cancel_btn": cancel_btn
        }
        self.update_task_ui(task.task_id)

    def update_task_ui(self, task_id):
        task = next((t for t in self.engine.queue if t.task_id == task_id), None)
        if not task or task_id not in self.task_widgets: return
            
        widgets = self.task_widgets[task_id]
        
        v_name = self.truncate_string(os.path.basename(task.video), 25)
        o_name = self.truncate_string(os.path.basename(task.output_path), 25)
        
        translated_preset = self._localized_preset_name(task.preset_name)
        info_text = f"<b>{v_name}</b> <span style='color:gray'>|</span> {translated_preset} <span style='color:gray'>|</span> {o_name}"
        widgets["info"].setText(info_text)
        
        status_label = widgets["status"]
        cancel_btn = widgets["cancel_btn"]
        
        # 局部UI状态更新
        if task.status is TaskStatus.WAITING:
            status_label.setText(self.tr("Waiting"))
            status_label.setStyleSheet("color: #808080;")
            cancel_btn.setEnabled(True)
        elif task.status is TaskStatus.ENCODING:
            status_label.setText(f"{task.progress}%")
            status_label.setStyleSheet("color: #0078D4; font-weight: bold;")
            cancel_btn.setEnabled(True)
        elif task.status is TaskStatus.COMPLETED:
            status_label.setText(self.tr("Completed"))
            status_label.setStyleSheet("color: #28a745; font-weight: bold;")
            cancel_btn.setEnabled(False)
        elif task.status is TaskStatus.CANCELLED:
            status_label.setText(self.tr("Cancelled"))
            status_label.setStyleSheet("color: #6c757d;")
            cancel_btn.setEnabled(False)
        elif task.status is TaskStatus.FAILED:
            status_label.setText(self.tr("Failed"))
            status_label.setStyleSheet("color: #dc3545; font-weight: bold;")
            cancel_btn.setEnabled(False)

        # ====== 全局共享进度条逻辑 ======
        if task.status is TaskStatus.ENCODING:
            self.global_progress.setVisible(True)
            self.global_progress.setValue(task.progress)
        elif task.status in {TaskStatus.COMPLETED, TaskStatus.CANCELLED, TaskStatus.FAILED}:
            # 如果当前没有任何任务在“压制中”，则隐藏进度条并归零
            is_running = any(t.status is TaskStatus.ENCODING for t in self.engine.queue)
            if not is_running:
                self.global_progress.setVisible(False)
                self.global_progress.setValue(0)

    def _localized_preset_name(self, preset_name):
        preset = self._presets.get(preset_name, {})
        if not preset:
            self._presets = self.engine.get_presets()
            preset = self._presets.get(preset_name, {})
        metadata = preset.get("metadata", {}) if isinstance(preset, dict) else {}
        language_data = resolve_preset_locale(metadata, self.lang)
        return language_data.get("name", preset_name) if isinstance(language_data, dict) else preset_name

    def _render_log_event(self, event):
        overrides = {}
        if event.message_key == "queue_task_added" and "preset" in event.params:
            overrides["preset"] = self._localized_preset_name(event.params["preset"])
        message = translate_log_event(event, **overrides)
        return f'<span style="color: {event.color};">{message}</span>' if event.color else message

    def _on_log_message(self, event):
        self.log_history.append(event)
        self.log_buffer.append(self._render_log_event(event))

    def flush_log_buffer(self):
        if not self.log_buffer:
            return
        
        # 合并缓冲区日志，单次追加到 UI，显著降低 GUI 绘图开销
        logs_to_append = "<br>".join(self.log_buffer)
        self.log_buffer.clear()
        
        if self.pages.get('log') is not None:
            self.log_output.append(logs_to_append)
