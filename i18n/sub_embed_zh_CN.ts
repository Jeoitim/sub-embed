<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="zh_CN">
<context>
    <name>CoreUpdateDialog</name>
    <message>
        <location filename="../gui.py" line="263" />
        <source>New Version Available: v{version}</source>
        <translation>发现新版本：v{version}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="268" />
        <source>Current version: v{current}  →  Latest version: v{latest}</source>
        <translation>当前版本：v{current}  →  最新版本：v{latest}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="277" />
        <source>Portable update: simply download the new Core zip and overwrite the files in the root folder. Your components/ runtime and presets/user/ personal presets will be completely preserved.</source>
        <translation>绿色版更新只需下载新版 Core 压缩包并覆盖根目录文件，您的 components/ 运行底座与 presets/user/ 个人预设均会被完整保留。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="289" />
        <source>No release notes provided.</source>
        <translation>暂无更新日志。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="293" />
        <source>Open Download Link</source>
        <translation>打开下载链接</translation>
    </message>
    <message>
        <location filename="../gui.py" line="294" />
        <source>Close</source>
        <translation>关闭</translation>
    </message>
</context>
<context>
    <name>EngineError</name>
    <message>
        <location filename="../localization.py" line="365" />
        <source>The compiled Vpy script for preset [{preset}] contains a syntax error.
Error: {error} (line {line})
Code: {code}</source>
        <translation>预设 [{preset}] 编译后的 Vpy 脚本存在语法错误。
错误：{error}（第 {line} 行）
代码：{code}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="371" />
        <source>Preset not found: {preset}</source>
        <translation>未找到预设：{preset}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="372" />
        <source>Unsupported placeholder: {placeholder}</source>
        <translation>不支持的占位符：{placeholder}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="375" />
        <source>Runtime components are missing ({missing}). Please download the official Runtime package or place ffmpeg.exe and vapoursynth/vspipe.exe into components/.</source>
        <translation>缺少运行底座核心文件（{missing}）。请下载官方运行底座，或自行将 ffmpeg.exe 与 vapoursynth/vspipe.exe 放入 components/ 目录。</translation>
    </message>
    <message>
        <location filename="../localization.py" line="379" />
        <source>Preset [{preset}] requires a newer version of SubEmbed (schema v{schema_version}, supported v{supported_schema}, min Core {min_core_version}). Please update the application and try again.</source>
        <translation>预设 [{preset}] 需要更新 SubEmbed 主程序后使用（schema v{schema_version}，当前支持 v{supported_schema}，最低 Core {min_core_version}）。</translation>
    </message>
    </context>
<context>
    <name>MainUI</name>
    <message>
        <location filename="../gui.py" line="403" />
        <location filename="../gui.py" line="593" />
        <source>Home</source>
        <translation>主页</translation>
    </message>
    <message>
        <location filename="../gui.py" line="407" />
        <location filename="../gui.py" line="637" />
        <location filename="../gui.py" line="638" />
        <location filename="../gui.py" line="1063" />
        <source>Preset Parameters</source>
        <translation>预设参数</translation>
    </message>
    <message>
        <location filename="../gui.py" line="411" />
        <location filename="../gui.py" line="594" />
        <location filename="../gui.py" line="631" />
        <location filename="../gui.py" line="1132" />
        <source>Task Queue</source>
        <translation>任务队列</translation>
    </message>
    <message>
        <location filename="../gui.py" line="415" />
        <location filename="../gui.py" line="595" />
        <source>Log</source>
        <translation>日志</translation>
    </message>
    <message>
        <location filename="../gui.py" line="479" />
        <location filename="../gui.py" line="553" />
        <location filename="../gui.py" line="1480" />
        <location filename="../gui.py" line="1839" />
        <source>Information</source>
        <translation>提示</translation>
    </message>
    <message>
        <location filename="../gui.py" line="480" />
        <source>A task is currently encoding. Exit and cancel it?</source>
        <translation>当前有任务正在压制，确定退出并取消任务吗？</translation>
    </message>
    <message>
        <location filename="../gui.py" line="663" />
        <location filename="../gui.py" line="1235" />
        <source>Open Languages Folder</source>
        <translation>打开语言目录</translation>
    </message>
    <message>
        <location filename="../gui.py" line="578" />
        <source>Could not load translation resources.</source>
        <translation>无法加载翻译资源。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="419" />
        <location filename="../gui.py" line="596" />
        <location filename="../gui.py" line="646" />
        <location filename="../gui.py" line="1177" />
        <source>Settings</source>
        <translation>设置</translation>
    </message>
    <message>
        <location filename="../gui.py" line="554" />
        <source>Language packs refreshed ({count} found).</source>
        <translation>已刷新语言包列表（共 {count} 个）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="599" />
        <location filename="../gui.py" line="845" />
        <source>Lightweight and fast subtitle embedding tool</source>
        <translation>轻量级、极速的字幕视频压制工具</translation>
    </message>
    <message>
        <location filename="../gui.py" line="600" />
        <location filename="../gui.py" line="890" />
        <source>Media and Subtitle Sources</source>
        <translation>媒体与字幕源</translation>
    </message>
    <message>
        <location filename="../gui.py" line="601" />
        <location filename="../gui.py" line="896" />
        <source>Source Video File</source>
        <translation>视频源文件</translation>
    </message>
    <message>
        <location filename="../gui.py" line="602" />
        <location filename="../gui.py" line="899" />
        <source>Select or drag a video file here...</source>
        <translation>选择或直接拖入视频文件...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="603" />
        <location filename="../gui.py" line="911" />
        <source>Source Subtitle File</source>
        <translation>字幕源文件</translation>
    </message>
    <message>
        <location filename="../gui.py" line="605" />
        <location filename="../gui.py" line="915" />
        <source>Select a subtitle file (supports same-name SRT, ASS, or SSA detection)...</source>
        <translation>选择字幕文件（支持自动检测同名 SRT、ASS 或 SSA）...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="607" />
        <location filename="../gui.py" line="933" />
        <source>Output and Encoding Settings</source>
        <translation>输出与编码设置</translation>
    </message>
    <message>
        <location filename="../gui.py" line="608" />
        <location filename="../gui.py" line="939" />
        <source>Output Directory</source>
        <translation>输出保存目录</translation>
    </message>
    <message>
        <location filename="../gui.py" line="609" />
        <location filename="../gui.py" line="942" />
        <source>Defaults to the source video directory...</source>
        <translation>默认保存到视频文件同目录...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="610" />
        <location filename="../gui.py" line="957" />
        <source>Output Filename</source>
        <translation>输出文件名</translation>
    </message>
    <message>
        <location filename="../gui.py" line="611" />
        <location filename="../gui.py" line="959" />
        <source>Defaults to the input filename...</source>
        <translation>默认使用输入文件名...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="612" />
        <location filename="../gui.py" line="966" />
        <source>Container Format</source>
        <translation>封装格式</translation>
    </message>
    <message>
        <location filename="../gui.py" line="613" />
        <location filename="../gui.py" line="979" />
        <source>Encoding Preset</source>
        <translation>压制预设</translation>
    </message>
    <message>
        <location filename="../gui.py" line="614" />
        <location filename="../gui.py" line="988" />
        <source>Open User Presets</source>
        <translation>打开用户预设目录</translation>
    </message>
    <message>
        <location filename="../gui.py" line="615" />
        <location filename="../gui.py" line="995" />
        <source>Refresh presets</source>
        <translation>刷新预设列表</translation>
    </message>
    <message>
        <location filename="../gui.py" line="616" />
        <location filename="../gui.py" line="867" />
        <source>Setup / Upgrade Runtime</source>
        <translation>部署 / 升级运行底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="617" />
        <location filename="../gui.py" line="872" />
        <source>Refresh runtime status</source>
        <translation>刷新运行底座状态</translation>
    </message>
    <message>
        <location filename="../gui.py" line="619" />
        <location filename="../gui.py" line="1025" />
        <source>Add to Task Queue</source>
        <translation>加入任务队列</translation>
    </message>
    <message>
        <location filename="../gui.py" line="623" />
        <location filename="../gui.py" line="1100" />
        <source>Log Output</source>
        <translation>日志输出</translation>
    </message>
    <message>
        <location filename="../gui.py" line="624" />
        <location filename="../gui.py" line="1117" />
        <location filename="../gui.py" line="1806" />
        <source>Export Log</source>
        <translation>导出日志</translation>
    </message>
    <message>
        <location filename="../gui.py" line="632" />
        <location filename="../gui.py" line="1138" />
        <source>Clear Queue</source>
        <translation>清空队列</translation>
    </message>
    <message>
        <location filename="../gui.py" line="640" />
        <location filename="../gui.py" line="1067" />
        <source>Fine-tune the selected preset (keep the defaults if you are unsure)</source>
        <translation>针对当前选择的预设微调参数（不了解参数时请保持默认）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="642" />
        <location filename="../gui.py" line="1077" />
        <source>Restore Defaults</source>
        <translation>恢复默认</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1630" />
        <source>This preset requires updating SubEmbed before use ({detail}).</source>
        <translation>该预设需要更新 SubEmbed 主程序后使用（{detail}）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1903" />
        <source>This preset requires updating SubEmbed before use.</source>
        <translation>该预设需要更新 SubEmbed 主程序后使用。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="680" />
        <location filename="../gui.py" line="1342" />
        <source>Author:</source>
        <translation>作者：</translation>
    </message>
    <message>
        <location filename="../gui.py" line="681" />
        <location filename="../gui.py" line="1345" />
        <source>GitHub:</source>
        <translation>GitHub：</translation>
    </message>
    <message>
        <location filename="../gui.py" line="682" />
        <location filename="../gui.py" line="1355" />
        <source>License:</source>
        <translation>许可证：</translation>
    </message>
    <message>
        <location filename="../gui.py" line="668" />
        <location filename="../gui.py" line="1267" />
        <source>Manage Runtime</source>
        <translation>管理运行底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="670" />
        <location filename="../gui.py" line="1277" />
        <source>Application Updates</source>
        <translation>软件更新</translation>
    </message>
    <message>
        <location filename="../gui.py" line="672" />
        <location filename="../gui.py" line="1279" />
        <source>Current version: v{version}</source>
        <translation>当前版本：v{version}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="674" />
        <location filename="../gui.py" line="1287" />
        <location filename="../gui.py" line="1576" />
        <source>Check for Updates</source>
        <translation>检查更新</translation>
    </message>
    <message>
        <location filename="../gui.py" line="676" />
        <location filename="../gui.py" line="1328" />
        <source>About SubEmbed</source>
        <translation>关于 SubEmbed</translation>
    </message>
    <message>
        <location filename="../gui.py" line="678" />
        <location filename="../gui.py" line="1320" />
        <source>Lightweight portable subtitle embedding tool</source>
        <translation>轻量级纯绿色便携字幕压制工具</translation>
    </message>
    <message>
        <location filename="../gui.py" line="684" />
        <location filename="../gui.py" line="1366" />
        <source>Dependencies and Acknowledgements</source>
        <translation>技术依赖与致谢</translation>
    </message>
    <message>
        <location filename="../gui.py" line="685" />
        <location filename="../gui.py" line="1370" />
        <source>• &lt;b&gt;PySide6&lt;/b&gt;: Official Python bindings for Qt 6</source>
        <translation>• &lt;b&gt;PySide6&lt;/b&gt;：Qt 6 官方 Python 绑定</translation>
    </message>
    <message>
        <location filename="../gui.py" line="687" />
        <location filename="../gui.py" line="1381" />
        <source>• &lt;b&gt;PySide6-Fluent-Widgets&lt;/b&gt;: Fluent Design widgets for PySide6</source>
        <translation>• &lt;b&gt;PySide6-Fluent-Widgets&lt;/b&gt;：PySide6 的 Fluent Design 控件库</translation>
    </message>
    <message>
        <location filename="../gui.py" line="689" />
        <location filename="../gui.py" line="1392" />
        <source>• &lt;b&gt;FFmpeg&lt;/b&gt;: Fast and powerful audio/video codecs</source>
        <translation>• &lt;b&gt;FFmpeg&lt;/b&gt;：快速强大的音视频编解码工具</translation>
    </message>
    <message>
        <location filename="../gui.py" line="691" />
        <location filename="../gui.py" line="1401" />
        <source>• &lt;b&gt;VapourSynth&lt;/b&gt;: Modern open-source video processing framework</source>
        <translation>• &lt;b&gt;VapourSynth&lt;/b&gt;：现代开源视频处理框架</translation>
    </message>
    <message>
        <location filename="../gui.py" line="693" />
        <location filename="../gui.py" line="694" />
        <location filename="../gui.py" line="695" />
        <location filename="../gui.py" line="696" />
        <location filename="../gui.py" line="1374" />
        <location filename="../gui.py" line="1386" />
        <location filename="../gui.py" line="1395" />
        <location filename="../gui.py" line="1406" />
        <source>Official Link</source>
        <translation>官方链接</translation>
    </message>
    <message>
        <location filename="../gui.py" line="698" />
        <location filename="../gui.py" line="1412" />
        <source>Special thanks to all open-source contributors supporting this project and its dependencies.</source>
        <translation>特别感谢所有支持本项目及其依赖的开源社区贡献者。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1013" />
        <source>Preset description: select a preset</source>
        <translation>预设说明：请选择预设</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1455" />
        <source> [User]</source>
        <translation> [用户]</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1481" />
        <source>Presets reloaded ({count} found).</source>
        <translation>已重新加载预设（共 {count} 个）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1553" />
        <source>Runtime Ready</source>
        <translation>运行底座已就绪</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1554" />
        <source>Runtime components ({version}) are verified and ready to use.</source>
        <translation>运行底座（{version}）已校验通过，可以正常使用。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1566" />
        <source>Checking...</source>
        <translation>检查中...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1586" />
        <source>Up to Date</source>
        <translation>已是最新版本</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1587" />
        <source>You are running the latest version (v{version}).</source>
        <translation>当前已是最新版本（v{version}）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1596" />
        <source>Update Check Failed</source>
        <translation>检查更新失败</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1626" />
        <source>schema v{version}</source>
        <translation>schema v{version}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1628" />
        <source>Core v{version}+</source>
        <translation>Core v{version}+</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1637" />
        <source>Preset description: {description}</source>
        <translation>预设说明：{description}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1710" />
        <location filename="../gui.py" line="1739" />
        <location filename="../gui.py" line="1748" />
        <source>Geometry</source>
        <translation>几何变换</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1712" />
        <location filename="../gui.py" line="1758" />
        <source>Resize</source>
        <translation>尺寸调整</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1721" />
        <source>Subtitle Engine</source>
        <translation>字幕渲染引擎</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1726" />
        <source>Subtext (Default)</source>
        <translation>Subtext（默认）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1727" />
        <source>AssRender (High Performance)</source>
        <translation>AssRender（高性能）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1728" />
        <source>VSFilterMod (Compatibility)</source>
        <translation>VSFilterMod（兼容性）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1730" />
        <source>General</source>
        <translation>常规设置</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1732" />
        <source>Select the subtitle rendering backend</source>
        <translation>选择用于加载并绘制字幕的渲染后端</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1736" />
        <source>Horizontal Flip (Flip H)</source>
        <translation>水平翻转（Flip H）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1741" />
        <source>Mirror the video horizontally</source>
        <translation>水平镜像翻转画面</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1745" />
        <source>Vertical Flip (Flip V)</source>
        <translation>垂直翻转（Flip V）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1750" />
        <source>Flip the video vertically</source>
        <translation>垂直翻转画面</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1754" />
        <source>Resize Scale</source>
        <translation>画面缩放倍数</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1760" />
        <source>Scale the video resolution using fixed steps</source>
        <translation>按固定刻度调整画面分辨率比例</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1787" />
        <source>Select Video</source>
        <translation>选择视频</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1787" />
        <source>Video Files (*.mp4 *.mov *.mkv)</source>
        <translation>视频文件 (*.mp4 *.mov *.mkv)</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1793" />
        <source>Select Subtitles</source>
        <translation>选择字幕</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1793" />
        <source>Subtitle Files (*.srt *.ass *.ssa)</source>
        <translation>字幕文件 (*.srt *.ass *.ssa)</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1798" />
        <source>Select Output Directory</source>
        <translation>选择输出目录</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1806" />
        <source>Text Files (*.txt)</source>
        <translation>文本文件 (*.txt)</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1831" />
        <location filename="../gui.py" line="1870" />
        <location filename="../gui.py" line="1890" />
        <location filename="../gui.py" line="1902" />
        <source>Warning</source>
        <translation>警告</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1832" />
        <source>Active tasks are in progress. Clearing the queue will cancel them. Continue?</source>
        <translation>当前有正在处理的任务，清空队列将取消这些任务。确定继续吗？</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1839" />
        <source>Clear all tasks from the queue?</source>
        <translation>确定清空队列中的所有任务吗？</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1870" />
        <source>Please select a video file.</source>
        <translation>请选择视频文件。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1891" />
        <source>Output file already exists:
{path}

Change the filename or output directory and try again.</source>
        <translation>输出文件已存在：
{path}

请更改文件名或输出目录后重试。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="578" />
        <location filename="../gui.py" line="1916" />
        <source>Error</source>
        <translation>错误</translation>
    </message>
    <message>
        <location filename="../gui.py" line="647" />
        <location filename="../gui.py" line="1187" />
        <source>Appearance and Language</source>
        <translation>外观与语言</translation>
    </message>
    <message>
        <location filename="../gui.py" line="648" />
        <location filename="../gui.py" line="1195" />
        <source>Theme</source>
        <translation>界面主题</translation>
    </message>
    <message>
        <location filename="../gui.py" line="649" />
        <location filename="../gui.py" line="1197" />
        <source>Choose between dark and light interface styles</source>
        <translation>在暗色与亮色界面风格之间切换</translation>
    </message>
    <message>
        <location filename="../gui.py" line="652" />
        <location filename="../gui.py" line="1206" />
        <source>Dark</source>
        <translation>暗色</translation>
    </message>
    <message>
        <location filename="../gui.py" line="653" />
        <location filename="../gui.py" line="1207" />
        <source>Light</source>
        <translation>亮色</translation>
    </message>
    <message>
        <location filename="../gui.py" line="660" />
        <location filename="../gui.py" line="1218" />
        <source>Language</source>
        <translation>语言</translation>
    </message>
    <message>
        <location filename="../gui.py" line="661" />
        <location filename="../gui.py" line="1220" />
        <source>Switch UI and preset display language (drop .ts/.qm into i18n/)</source>
        <translation>切换界面与预设显示语言（将 .ts/.qm 放入 i18n/ 目录即可识别）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="664" />
        <location filename="../gui.py" line="1241" />
        <source>Refresh languages</source>
        <translation>刷新语言包列表</translation>
    </message>
    <message>
        <location filename="../gui.py" line="666" />
        <location filename="../gui.py" line="1254" />
        <source>Runtime and Updates</source>
        <translation>运行底座与更新</translation>
    </message>
    <message>
        <location filename="../gui.py" line="667" />
        <location filename="../gui.py" line="1261" />
        <source>Runtime Components</source>
        <translation>运行底座组件</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1509" />
        <source>Missing required runtime binaries ({files}). Download the official bundle or place your own into components/.</source>
        <translation>缺少运行底座核心文件（{files}）。请下载官方懒人底座，或自行放入 components/ 目录。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1520" />
        <source>Official Bundle ({version})</source>
        <translation>官方整合底座（{version}）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1526" />
        <source>Custom Runtime (Ready)</source>
        <translation>自定义运行环境（已就绪）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1530" />
        <source>Official Bundle ({installed}, recommended {recommended})</source>
        <translation>官方整合底座（{installed}，推荐 {recommended}）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1538" />
        <source>Missing ({files})</source>
        <translation>缺失（{files}）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1928" />
        <location filename="../gui.py" line="1969" />
        <source>Waiting</source>
        <translation>等待中</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1977" />
        <source>Completed</source>
        <translation>已完成</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1981" />
        <source>Cancelled</source>
        <translation>已取消</translation>
    </message>
    <message>
        <location filename="../gui.py" line="1985" />
        <source>Failed</source>
        <translation>失败</translation>
    </message>
</context>
<context>
    <name>RuntimeManager</name>
    <message>
        <location filename="../runtime_manager.py" line="396" />
        <source>Downloading runtime package...</source>
        <translation>正在下载运行底座压缩包...</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="422" />
        <source>Verifying and extracting runtime package...</source>
        <translation>正在校验并解压运行底座...</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="440" />
        <source>Validating runtime environment...</source>
        <translation>正在校验运行底座完整性...</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="446" />
        <source>Runtime validation failed after extraction: {detail}</source>
        <translation>解压后运行底座校验失败：{detail}</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="457" />
        <source>Download failed (HTTP {code}): {reason}
URL: {url}</source>
        <translation>下载失败（HTTP {code}）：{reason}
地址：{url}</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="573" />
        <source>Failed to check for updates (HTTP {code}).</source>
        <translation>检查更新失败（HTTP {code}）。</translation>
    </message>
    <message>
        <location filename="../runtime_manager.py" line="579" />
        <source>Failed to check for updates: {error}</source>
        <translation>检查更新失败：{error}</translation>
    </message>
</context>
<context>
    <name>RuntimeSetupDialog</name>
    <message>
        <location filename="../gui.py" line="104" />
        <location filename="../gui.py" line="226" />
        <source>Download &amp; Deploy Runtime</source>
        <translation>一键下载并部署运行底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="132" />
        <source>Open Download Guide</source>
        <translation>打开下载指引</translation>
    </message>
    <message>
        <location filename="../gui.py" line="138" />
        <source>Open components Folder</source>
        <translation>打开 components 目录</translation>
    </message>
    <message>
        <location filename="../gui.py" line="142" />
        <source>Refresh Detection</source>
        <translation>刷新检测</translation>
    </message>
    <message>
        <location filename="../gui.py" line="153" />
        <source>Later</source>
        <translation>稍后</translation>
    </message>
    <message>
        <location filename="../gui.py" line="62" />
        <source>Manage Runtime Components</source>
        <translation>管理运行底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="64" />
        <source>Runtime Components Setup</source>
        <translation>部署运行底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="79" />
        <source>Option 1: One-Click Official Bundle Download</source>
        <translation>方案一：一键下载官方懒人底座</translation>
    </message>
    <message>
        <location filename="../gui.py" line="116" />
        <source>Option 2: Manual Download or Custom Runtime (BYOR)</source>
        <translation>方案二：手动下载或自备运行底座（BYOR）</translation>
    </message>
    <message>
        <location filename="../gui.py" line="84" />
        <source>Downloads the recommended official Runtime bundle ({version}, .zip), verifies it, and deploys components/ and matching presets/builtin/ into the app directory.</source>
        <translation>后台下载推荐的官方整合底座（{version}，.zip 格式），校验完整性后部署 components/ 与配套官方预设 presets/builtin/ 至程序根目录。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="122" />
        <source>Download the official Runtime .zip from RUNTIME.md and extract it into your SubEmbed/ root folder (deploys components/ and presets/builtin/), or place your own ffmpeg.exe and vapoursynth/ into the folder below, then click Refresh Detection:
{path}</source>
        <translation>前往 RUNTIME.md 下载官方运行底座 .zip 并解压至 SubEmbed/ 根目录（含 components/ 与配套 presets/builtin/），或直接将你自行维护的 ffmpeg.exe 与 vapoursynth/ 放入以下目录后点击“刷新检测”：
{path}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="160" />
        <source>Missing required binaries ({files}). Download the official Runtime bundle ({recommended}) or place your own binaries into components/.</source>
        <translation>缺少运行底座核心文件（{files}）。请下载官方整合底座（{recommended}），或自行将对应文件放入 components/ 目录。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="164" />
        <source>Custom runtime detected and ready. You may keep using it, or optionally replace it with the official recommended bundle ({recommended}).</source>
        <translation>检测到自定义运行环境且已就绪。你可以继续使用，也可以按需替换为官方推荐整合底座（{recommended}）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="168" />
        <source>Official bundle ({installed}) is ready. A newer recommended bundle ({recommended}) is available if you wish to upgrade.</source>
        <translation>当前官方整合底座（{installed}）已就绪；如需升级，可选择更新至推荐版本（{recommended}）。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="170" />
        <source>Official Runtime bundle ({version}) is ready.</source>
        <translation>官方整合底座（{version}）已就绪。</translation>
    </message>
    <message>
        <location filename="../gui.py" line="191" />
        <source>Cancelling...</source>
        <translation>正在取消...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="197" />
        <source>Connecting to GitHub...</source>
        <translation>正在连接 GitHub...</translation>
    </message>
    <message>
        <location filename="../gui.py" line="198" />
        <source>Cancel Download</source>
        <translation>取消下载</translation>
    </message>
    <message>
        <location filename="../gui.py" line="236" />
        <source>Runtime deployed successfully!</source>
        <translation>运行底座部署成功！</translation>
    </message>
    <message>
        <location filename="../gui.py" line="241" />
        <source>Deployment failed: {error}</source>
        <translation>部署失败：{error}</translation>
    </message>
    <message>
        <location filename="../gui.py" line="245" />
        <source>Download cancelled.</source>
        <translation>已取消下载。</translation>
    </message>
</context>
<context>
    <name>Startup</name>
    <message>
        <location filename="../main.py" line="26" />
        <source>Starting SubEmbed...</source>
        <translation>正在启动 SubEmbed...</translation>
    </message>
    <message>
        <location filename="../main.py" line="35" />
        <source>Loading core components...</source>
        <translation>正在加载核心组件...</translation>
    </message>
    <message>
        <location filename="../main.py" line="49" />
        <source>Missing Dependency</source>
        <translation>缺少依赖</translation>
    </message>
    <message>
        <location filename="../main.py" line="50" />
        <source>PySide6-Fluent-Widgets was not found. Run
`pip install PySide6-Fluent-Widgets` and try again.</source>
        <translation>未检测到 PySide6-Fluent-Widgets 库。请运行
`pip install PySide6-Fluent-Widgets` 后重试。</translation>
    </message>
    <message>
        <location filename="../main.py" line="63" />
        <source>Initializing interface...</source>
        <translation>正在初始化界面...</translation>
    </message>
</context>
<context>
    <name>TranscodeLog</name>
    <message>
        <location filename="../localization.py" line="302" />
        <source>&lt;b&gt;[Warning]&lt;/b&gt; Runtime components are missing (components/ffmpeg.exe not found). Please complete or restore the Runtime package.</source>
        <translation>&lt;b&gt;[警告]&lt;/b&gt; 未检测到运行底座（缺少 components/ffmpeg.exe），请先部署或修复运行底座。</translation>
    </message>
    <message>
        <location filename="../localization.py" line="306" />
        <source>[System] Runtime components verified and ready ({version}).</source>
        <translation>[系统] 运行底座已就绪（{version}）。</translation>
    </message>
    <message>
        <location filename="../localization.py" line="310" />
        <source>[System] Registered the portable VapourSynth Python runtime mapping.</source>
        <translation>[系统] 已注册便携版 VapourSynth Python 运行库映射。</translation>
    </message>
    <message>
        <location filename="../localization.py" line="314" />
        <source>&lt;b&gt;[Queue]&lt;/b&gt; Task added: {video} ({preset})</source>
        <translation>&lt;b&gt;[队列]&lt;/b&gt; 已添加任务：{video}（{preset}）</translation>
    </message>
    <message>
        <location filename="../localization.py" line="317" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Encoding started...</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 开始压制...</translation>
    </message>
    <message>
        <location filename="../localization.py" line="320" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Command: {cmd}</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 执行命令：{cmd}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="321" />
        <source>[System] Loaded portable VapourSynth runtime: {dir}</source>
        <translation>[系统] 已加载便携版 VapourSynth 运行环境：{dir}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="324" />
        <source>&lt;b&gt;[Queue]&lt;/b&gt; All tasks completed</source>
        <translation>&lt;b&gt;[队列]&lt;/b&gt; 所有任务处理完毕</translation>
    </message>
    <message>
        <location filename="../localization.py" line="327" />
        <source>[System] Removed temporary Vpy file: {filename}</source>
        <translation>[系统] 已清理临时 Vpy 文件：{filename}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="330" />
        <source>&lt;b&gt;[Queue]&lt;/b&gt; Task queue cleared</source>
        <translation>&lt;b&gt;[队列]&lt;/b&gt; 任务队列已清空</translation>
    </message>
    <message>
        <location filename="../localization.py" line="333" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Removed incomplete file: {filename}</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 已删除未完成文件：{filename}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="336" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Failed to remove file: {error}</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 删除文件失败：{error}</translation>
    </message>
    <message>
        <location filename="../localization.py" line="339" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Task cancelled</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 任务已取消</translation>
    </message>
    <message>
        <location filename="../localization.py" line="342" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Encoding completed</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 压制成功</translation>
    </message>
    <message>
        <location filename="../localization.py" line="345" />
        <source>&lt;b&gt;[{video}]&lt;/b&gt; Encoding failed (exit code: {exit_code})</source>
        <translation>&lt;b&gt;[{video}]&lt;/b&gt; 压制失败（退出码：{exit_code}）</translation>
    </message>
</context>
<context>
    <name>VpyPresetParamWidget</name>
    <message>
        <location filename="../vpy_param_widget.py" line="161" />
        <source>General</source>
        <translation>常规设置</translation>
    </message>
</context>
</TS>
