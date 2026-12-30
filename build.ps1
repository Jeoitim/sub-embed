# SubEmbed - Pure Portable Build Script (Core / Runtime decoupled)
param(
    [string]$Version = "1.1.1",
    [switch]$BuildRuntime,
    [string]$RuntimeVersion = "2026.12.31"
)

$ErrorActionPreference = "Stop"

# 1. Output directory & Python resolver
$OutputDir = "outputs"
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
}

$PythonExe = "python"
if (Test-Path ".venv\Scripts\python.exe") {
    $PythonExe = ".venv\Scripts\python.exe"
}

function Invoke-PythonZip {
    param(
        [Parameter(Mandatory = $true)][string]$SourceDir,
        [Parameter(Mandatory = $true)][string]$ArchivePath,
        [string]$RootPrefix = ""
    )

    if (Test-Path $ArchivePath) {
        Remove-Item -Path $ArchivePath -Force
    }

    $zipScript = @'
import os
import sys
import zipfile

source_dir = os.path.abspath(sys.argv[1])
archive_path = os.path.abspath(sys.argv[2])
root_prefix = sys.argv[3].strip("/\\")

with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for dirpath, dirnames, filenames in os.walk(source_dir):
        dirnames.sort()
        filenames.sort()
        for filename in filenames:
            full_path = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(full_path, source_dir).replace("\\", "/")
            arc_name = f"{root_prefix}/{rel_path}" if root_prefix else rel_path
            zf.write(full_path, arc_name)
'@

    & $PythonExe -c $zipScript $SourceDir $ArchivePath $RootPrefix
    if ($LASTEXITCODE -ne 0) {
        throw "创建 zip 压缩包失败: $ArchivePath (退出码: $LASTEXITCODE)"
    }
}

# ==============================================================================
# Runtime + built-in presets packaging mode: outputs/SubEmbed_Runtime_<RuntimeVersion>.zip
# ==============================================================================
if ($BuildRuntime) {
    Write-Host "正在打包独立运行底座 Runtime ($RuntimeVersion)..." -ForegroundColor Cyan

    $ComponentsDir = "components"
    $FfmpegSrc = Join-Path $ComponentsDir "ffmpeg.exe"
    $VapourSynthSrc = Join-Path $ComponentsDir "vapoursynth"
    $VspipeSrc = Join-Path $VapourSynthSrc "vspipe.exe"
    $VspipePkgSrc = Join-Path $VapourSynthSrc "Lib\site-packages\vapoursynth\vspipe.exe"

    if (-not (Test-Path $FfmpegSrc)) {
        throw "未找到 $FfmpegSrc，无法打包 Runtime。"
    }
    if (-not (Test-Path $VspipeSrc) -and -not (Test-Path $VspipePkgSrc)) {
        throw "未找到 $VspipeSrc 或 $VspipePkgSrc，无法打包 Runtime。"
    }

    $RuntimeStaging = Join-Path $OutputDir "_runtime_staging"
    if (Test-Path $RuntimeStaging) {
        Remove-Item -Path $RuntimeStaging -Recurse -Force
    }
    New-Item -ItemType Directory -Path $RuntimeStaging | Out-Null

    try {
        $StagedComponents = Join-Path $RuntimeStaging "components"
        New-Item -ItemType Directory -Path $StagedComponents | Out-Null
        Copy-Item -Path $FfmpegSrc -Destination (Join-Path $StagedComponents "ffmpeg.exe") -Force
        Copy-Item -Path $VapourSynthSrc -Destination (Join-Path $StagedComponents "vapoursynth") -Recurse -Force
        Write-Host " [OK] 已复制 ffmpeg.exe 与 vapoursynth/ -> components/" -ForegroundColor Green

        # Strip dev bloat from staged VapourSynth directory
        $StagedVS = Join-Path $StagedComponents "vapoursynth"
        Get-ChildItem -Path $StagedComponents -Recurse -Filter "*.pdb" | Remove-Item -Force
        foreach ($RelDir in @("include", "pkgconfig", "wheel", "vs-temp-dl")) {
            $Target = Join-Path $StagedVS $RelDir
            if (Test-Path $Target) {
                Remove-Item -Path $Target -Recurse -Force
            }
        }
        $GetPip = Join-Path $StagedVS "get-pip.py"
        if (Test-Path $GetPip) {
            Remove-Item -Path $GetPip -Force
        }
        Get-ChildItem -Path $StagedComponents -Recurse -Directory -Filter "*.dist-info" | Remove-Item -Recurse -Force
        Get-ChildItem -Path $StagedComponents -Recurse -Directory -Filter "*.egg-info" | Remove-Item -Recurse -Force
        Get-ChildItem -Path $StagedComponents -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
        Write-Host " [OK] 已清理 .pdb / include / pkgconfig / wheel / vs-temp-dl / get-pip.py / .dist-info / .egg-info / __pycache__" -ForegroundColor Green

        # Bundle matching official built-in presets with Runtime (never touches presets/user/)
        $BuiltinPresetsSrc = "presets/builtin"
        if (-not (Test-Path $BuiltinPresetsSrc)) {
            throw "未找到内置预设目录: $BuiltinPresetsSrc"
        }
        $StagedBuiltinPresets = Join-Path $RuntimeStaging "presets/builtin"
        New-Item -ItemType Directory -Path (Join-Path $RuntimeStaging "presets") -Force | Out-Null
        Copy-Item -Path $BuiltinPresetsSrc -Destination $StagedBuiltinPresets -Recurse -Force
        Write-Host " [OK] 已同步配套官方内置预设: $BuiltinPresetsSrc -> presets/builtin/" -ForegroundColor Green

        # Write UTF-8 (no BOM) runtime.json into both staging and local components/
        $ManifestJson = @{ runtime_version = $RuntimeVersion } | ConvertTo-Json -Compress
        $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText((Join-Path (Resolve-Path $StagedComponents).Path "runtime.json"), $ManifestJson, $Utf8NoBom)
        [System.IO.File]::WriteAllText((Join-Path (Resolve-Path $ComponentsDir).Path "runtime.json"), $ManifestJson, $Utf8NoBom)
        Write-Host " [OK] 已写入 runtime.json: $ManifestJson" -ForegroundColor Green

        $RuntimeArchive = Join-Path $OutputDir "SubEmbed_Runtime_${RuntimeVersion}.zip"
        Write-Host "正在压缩 Runtime 包 -> $RuntimeArchive ..." -ForegroundColor Yellow
        Invoke-PythonZip -SourceDir $RuntimeStaging -ArchivePath $RuntimeArchive -RootPrefix ""

        $FileInfo = Get-Item $RuntimeArchive
        $Hash = (Get-FileHash $RuntimeArchive -Algorithm SHA256).Hash
        $SizeMB = [Math]::Round($FileInfo.Length / 1MB, 2)
        Write-Host " [OK] Runtime 打包完成: $($FileInfo.FullName) ($SizeMB MB)" -ForegroundColor Green
        Write-Host "      SHA256: $Hash" -ForegroundColor Cyan
    } finally {
        if (Test-Path $RuntimeStaging) {
            Remove-Item -Path $RuntimeStaging -Recurse -Force
        }
    }
    exit 0
}

# ==============================================================================
# Core-only build mode: outputs/SubEmbed_v<Version>_Portable-Core.zip
# ==============================================================================
Write-Host "正在构建 SubEmbed Core v$Version (纯绿色便携版)..." -ForegroundColor Cyan

# 2. Compile all Qt translation resources (i18n/sub_embed_*.ts)
$TranslationFiles = Get-ChildItem -Path "i18n" -Filter "sub_embed_*.ts" -ErrorAction SilentlyContinue
if ($TranslationFiles) {
    $TranslationCompiler = ".venv/Scripts/pyside6-lrelease.exe"
    if (-not (Test-Path $TranslationCompiler)) {
        $TranslationCompiler = "pyside6-lrelease"
    }
    if (Get-Command $TranslationCompiler -ErrorAction SilentlyContinue) {
        foreach ($TsFile in $TranslationFiles) {
            & $TranslationCompiler $TsFile.FullName
            if ($LASTEXITCODE -ne 0) {
                throw "Qt 翻译资源编译失败: $($TsFile.Name)"
            }
            Write-Host " [OK] 已编译翻译资源: $($TsFile.Name)" -ForegroundColor Green
        }
    } else {
        Write-Host " [!] 未找到 pyside6-lrelease，将使用仓库中已有的 .qm/.ts 文件" -ForegroundColor Yellow
    }
}

# 3. Generate Windows multi-size icon
$IcoFile = "assets/icon.ico"
$PngFile = "assets/icon.png"
if (Test-Path $PngFile) {
    Write-Host "正在生成 Windows 多尺寸图标 (assets/icon.ico)..." -ForegroundColor Yellow
    & $PythonExe -c "from PIL import Image; img = Image.open('$PngFile'); img.save('$IcoFile', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])" 2>&1 | Out-Null
    if (Test-Path $IcoFile) {
        Write-Host " [OK] 图标生成成功" -ForegroundColor Green
    } else {
        Write-Host " [!] 警告: 图标生成失败，将使用 Nuitka 默认转换" -ForegroundColor Red
    }
}

# 4. Assemble Nuitka standalone arguments
$NuitkaArgs = @(
    "--standalone",
    "--msvc=latest",
    "--show-memory",
    "--show-progress",
    "--jobs=1",
    "--assume-yes-for-downloads",
    "--plugin-enable=pyside6",
    "--windows-console-mode=disable",
    "--output-dir=$OutputDir",
    "--output-filename=SubEmbed",
    "--lto=yes"
)

if (Test-Path $IcoFile) {
    $NuitkaArgs += "--windows-icon-from-ico=$IcoFile"
} elseif (Test-Path $PngFile) {
    $NuitkaArgs += "--windows-icon-from-ico=$PngFile"
}

$UseUpx = $false
if (Get-Command "upx" -ErrorAction SilentlyContinue) {
    $UseUpx = $true
    Write-Host "检测到 UPX，将在打包完成后自动压缩 Core exe 和 dll 文件以缩减体积。" -ForegroundColor Green
} else {
    Write-Host "未检测到 UPX。如需进一步缩减体积，可将 upx 加入系统 PATH。" -ForegroundColor Yellow
}

$Excludes = @(
    "scipy", "numpy", "pyqt5", "matplotlib", "pandas",
    "PySide6.Qt3DAnimation", "PySide6.Qt3DCore", "PySide6.Qt3DExtras", "PySide6.Qt3DInput",
    "PySide6.Qt3DLogic", "PySide6.Qt3DRender", "PySide6.QtBluetooth", "PySide6.QtCharts",
    "PySide6.QtDataVisualization", "PySide6.QtDesigner", "PySide6.QtLocation", "PySide6.QtMultimedia",
    "PySide6.QtMultimediaWidgets", "PySide6.QtNfc", "PySide6.QtPdf", "PySide6.QtPdfWidgets",
    "PySide6.QtPositioning", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickWidgets",
    "PySide6.QtQuickControls2", "PySide6.QtRemoteObjects", "PySide6.QtSensors", "PySide6.QtSerialPort",
    "PySide6.QtSpatialAudio", "PySide6.QtSql", "PySide6.QtTest", "PySide6.QtUiTools",
    "PySide6.QtWebChannel", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick", "PySide6.QtWebSockets", "PySide6.QtNetwork", "PySide6.QtOpenGL",
    "PySide6.QtDBus", "PySide6.QtPrintSupport"
)

foreach ($Exc in $Excludes) {
    $NuitkaArgs += "--nofollow-import-to=$Exc"
}

$NuitkaArgs += "--follow-imports"
$NuitkaArgs += "main.py"

Write-Host "开始运行 Nuitka 进行 Standalone 编译..." -ForegroundColor Cyan
$NuitkaExe = $null
foreach ($Candidate in @(".venv\Scripts\nuitka.exe", ".venv\Scripts\nuitka.cmd")) {
    if (Test-Path $Candidate) {
        $NuitkaExe = $Candidate
        break
    }
}
if (-not $NuitkaExe) {
    $NuitkaCommand = Get-Command "nuitka" -ErrorAction SilentlyContinue
    if ($NuitkaCommand) {
        $NuitkaExe = $NuitkaCommand.Source
    }
}
if (-not $NuitkaExe) {
    throw "未找到 Nuitka。请先在当前 Python 环境安装 nuitka。"
}

& $NuitkaExe @NuitkaArgs
if ($LASTEXITCODE -ne 0) {
    throw "Nuitka 编译失败，退出码: $LASTEXITCODE"
}

# 5. Locate dist directory & verify executable
$DistPath = $null
foreach ($Candidate in @("$OutputDir/SubEmbed.dist", "$OutputDir/main.dist")) {
    if (Test-Path $Candidate) {
        $DistPath = $Candidate
        break
    }
}
if (-not $DistPath) {
    $DistPath = Get-ChildItem -Path "$OutputDir/*.dist" -Directory |
        Sort-Object LastWriteTime -Descending |
        Select-Object -ExpandProperty FullName -First 1
}
if (-not $DistPath -or -not (Test-Path $DistPath)) {
    throw "Nuitka 编译完成后未找到 .dist 输出目录。"
}
if (-not (Test-Path (Join-Path $DistPath "SubEmbed.exe"))) {
    throw "Nuitka 编译未生成 SubEmbed.exe，停止后续资源同步。"
}

Write-Host "打包完成！生成的程序位于: $DistPath" -ForegroundColor Cyan
Write-Host "`n正在同步 Core 资源（仅 assets/ 与 i18n/，不包含 components/ 与 presets/）..." -ForegroundColor Yellow

# Ensure no stale Runtime/Preset directories remain in Core dist
foreach ($Excluded in @("components", "presets")) {
    $OldPath = Join-Path $DistPath $Excluded
    if (Test-Path $OldPath) {
        Remove-Item -Path $OldPath -Recurse -Force
    }
}

foreach ($Folder in @("assets", "i18n")) {
    if (Test-Path $Folder) {
        $Dest = Join-Path $DistPath $Folder
        if (Test-Path $Dest) {
            Remove-Item -Path $Dest -Recurse -Force
        }
        Copy-Item -Path $Folder -Destination $Dest -Recurse -Force
        Write-Host " [OK] 已同步目录: $Folder -> $Dest" -ForegroundColor Green
    } else {
        Write-Host " [!] 警告: 未找到源目录 $Folder" -ForegroundColor Red
    }
}

# 6. Optional UPX compression on Core binaries
if ($UseUpx) {
    Write-Host "`n正在使用 UPX 压缩 Core 二进制文件..." -ForegroundColor Yellow
    $upxCount = 0
    Get-ChildItem -Path $DistPath -Recurse -Include "*.exe", "*.dll" | ForEach-Object {
        & upx --best "$($_.FullName)" 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            $upxCount++
        }
    }
    Write-Host " [OK] UPX 压缩完成，共处理 $upxCount 个文件" -ForegroundColor Green
}

# 7. Create portable Core .zip archive with unified top-level SubEmbed/ folder
$CoreArchive = Join-Path $OutputDir "SubEmbed_v${Version}_Portable-Core.zip"
Write-Host "`n正在打包便携版 Core 压缩包 -> $CoreArchive ..." -ForegroundColor Yellow
Invoke-PythonZip -SourceDir $DistPath -ArchivePath $CoreArchive -RootPrefix "SubEmbed"

$FileInfo = Get-Item $CoreArchive
$Hash = (Get-FileHash $CoreArchive -Algorithm SHA256).Hash
$SizeMB = [Math]::Round($FileInfo.Length / 1MB, 2)
Write-Host " [OK] Core 打包完成: $($FileInfo.FullName) ($SizeMB MB)" -ForegroundColor Green
Write-Host "      SHA256: $Hash" -ForegroundColor Cyan
