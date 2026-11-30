# gamemake セットアップ（Windows）
# setup.bat をダブルクリックで実行してください。何度実行しても大丈夫です。

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

function Ok($m)   { Write-Host "  [OK] $m" -ForegroundColor Green }
function Warn($m) { Write-Host "  [!!] $m" -ForegroundColor Yellow }
function Step($m) { Write-Host ""; Write-Host "== $m" -ForegroundColor Cyan }
$problems = @()

Step "1. Python"
$py = $null
foreach ($cand in @("py -3", "python")) {
    try {
        $v = & cmd /c "$cand --version 2>&1"
        if ($LASTEXITCODE -eq 0 -and $v -match "Python 3\.(\d+)") {
            if ([int]$Matches[1] -ge 10) { $py = $cand; Ok "$v ($cand)"; break }
        }
    } catch {}
}
if (-not $py) {
    Warn "Python 3.10 以上が見つかりません。https://www.python.org/downloads/ からインストールし、"
    Warn "インストーラーで「Add python.exe to PATH」にチェックを入れてください。"
    $problems += "Python"
} else {
    & cmd /c "$py -m pip install --upgrade --quiet -r tools\requirements.txt"
    if ($LASTEXITCODE -eq 0) { Ok "pillow / numpy / scipy をインストールしました" }
    else { Warn "pip install に失敗しました"; $problems += "pip" }
}

Step "2. Git"
if (Get-Command git -ErrorAction SilentlyContinue) { Ok (git --version) }
else { Warn "Git for Windows が必要です（Claude Code も使います）: https://git-scm.com/download/win"; $problems += "Git" }

Step "3. Claude Code"
if (Get-Command claude -ErrorAction SilentlyContinue) { Ok "claude コマンドがあります" }
else {
    Warn "Claude Code が見つかりません。PowerShell で次を実行してインストールしてください:"
    Warn "    irm https://claude.ai/install.ps1 | iex"
    Warn "（Claude デスクトップアプリの Claude Code を使う場合は不要です）"
}

Step "4. Unity プロジェクト (Game フォルダ)"
$game = Join-Path $Root "Game"
if (Test-Path (Join-Path $game "Assets")) {
    $src = Join-Path $Root "unity-kit\Assets"
    $dst = Join-Path $game "Assets"
    $copied = 0; $kept = 0
    Get-ChildItem -Path $src -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($src.Length + 1)
        $to = Join-Path $dst $rel
        # データ(JSON)はゲーム側で編集されるので、既にあれば上書きしない。ツール類は常に最新にする
        if ((Test-Path $to) -and $rel -like "Resources\Data\*") { $kept++; return }
        New-Item -ItemType Directory -Force -Path (Split-Path $to) | Out-Null
        Copy-Item -Path $_.FullName -Destination $to -Force
        $copied++
    }
    Ok "キット（エディタ拡張・翻訳システム・ゲームデータ・フォント）を Game\Assets にコピー: $copied 件（既存データ保持 $kept 件）"
    $ver = Join-Path $game "ProjectSettings\ProjectVersion.txt"
    if (Test-Path $ver) { Ok ((Get-Content $ver | Select-Object -First 1)) }
} else {
    Warn "Unity プロジェクトがまだありません。Unity Hub で次のように作ってから、もう一度 setup.bat を実行してください:"
    Warn "    新しいプロジェクト → テンプレート「Universal 2D」"
    Warn "    プロジェクト名: Game"
    Warn "    場所: $Root"
    $problems += "Unity"
}

Step "5. 素材フォルダ"
$cats = "player","enemies","items","tiles","furniture","ui","effects","backgrounds"
foreach ($c in $cats) { New-Item -ItemType Directory -Force -Path (Join-Path $Root "art\raw\$c") | Out-Null }
$n = (Get-ChildItem -Path (Join-Path $Root "art\raw") -Recurse -Include *.png,*.jpg,*.jpeg,*.webp -ErrorAction SilentlyContinue).Count
Ok "art\raw\ に画像 $n 枚"
if ($n -eq 0) { Warn "prompts\chatgpt\README.md の手順で ChatGPT で生成し、art\raw\<カテゴリ>\ に保存してください" }

Write-Host ""
if ($problems.Count -eq 0) {
    Write-Host "準備完了！ このフォルダで Claude Code を起動し、 /build-game と入力してください。" -ForegroundColor Green
} else {
    Write-Host ("未完了: " + ($problems -join ", ") + " — 上の [!!] を対応して、もう一度実行してください。") -ForegroundColor Yellow
}
