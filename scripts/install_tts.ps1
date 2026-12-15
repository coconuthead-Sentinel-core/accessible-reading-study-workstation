# install_tts.ps1 — download the Piper neural-TTS engine and the two
# default voices, and lay them out under ./tts where the app expects
# piper.exe and the .onnx voice files.
#
# Why this isn't checked into git: the two voice models are about 60 MB
# each. Distributing binaries via git makes the repo huge.
#
# The voice names live in lyceum/tts_voices.py. This script asks that
# module for the download list. With no -Voice argument it fetches
# en_US-amy-medium (female) and en_US-ryan-medium (male). A present
# file is left in place. -Force downloads again.
#
# Run from the repo root:
#   powershell -ExecutionPolicy Bypass -File scripts\install_tts.ps1

param(
    [string[]]$Voice = @(),
    [switch]$Force
)

$ErrorActionPreference = "Stop"

$repoRoot  = Resolve-Path "$PSScriptRoot\.."
$ttsDir    = Join-Path $repoRoot "tts"
$voicesDir = Join-Path $ttsDir "voices"

function Get-VoiceManifest([string[]]$Ids) {
    $code = "import json,sys; from lyceum.tts_voices import install_manifest; ids=sys.argv[1:]; print(json.dumps(install_manifest(tuple(ids) if ids else None)))"
    $raw = & py -3 -c $code @Ids
    if ($LASTEXITCODE -ne 0 -or -not $raw) {
        Write-Error "Could not read the voice list from lyceum.tts_voices. The installer stopped."
        exit 1
    }
    return ($raw | ConvertFrom-Json)
}

$manifest = Get-VoiceManifest $Voice

New-Item -ItemType Directory -Path $ttsDir    -Force | Out-Null
New-Item -ItemType Directory -Path $voicesDir -Force | Out-Null

# --- 1. Piper engine binary (Windows x64) ---------------------------
$piperExe = Join-Path $ttsDir "piper.exe"
if ($Force -or -not (Test-Path $piperExe)) {
    $piperRelease = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip"
    $piperZip     = Join-Path $env:TEMP "piper_windows_amd64.zip"

    Write-Host "Downloading Piper engine..."
    Invoke-WebRequest -Uri $piperRelease -OutFile $piperZip -UseBasicParsing

    Write-Host "Extracting Piper into $ttsDir ..."
    Expand-Archive -Path $piperZip -DestinationPath $ttsDir -Force
    $inner = Join-Path $ttsDir "piper"
    if (Test-Path $inner) {
        Get-ChildItem $inner -Force | Move-Item -Destination $ttsDir -Force
        Remove-Item $inner -Recurse -Force
    }
    Remove-Item $piperZip -Force
} else {
    Write-Host "Piper engine already present."
}

# --- 2. Voice models ------------------------------------------------
# Each row names its own URL. A -Voice value used to change only the
# file name while the download stayed Amy.
foreach ($row in $manifest.voices) {
    $onnxPath = Join-Path $voicesDir $row.onnx_name
    $jsonPath = Join-Path $voicesDir $row.json_name
    if ((-not $Force) -and (Test-Path $onnxPath) -and (Test-Path $jsonPath)) {
        Write-Host "Already present: $($row.id)"
        continue
    }
    Write-Host "Downloading voice model: $($row.id) ..."
    Invoke-WebRequest -Uri $row.onnx_url -OutFile $onnxPath -UseBasicParsing
    Invoke-WebRequest -Uri $row.json_url -OutFile $jsonPath -UseBasicParsing
}

Write-Host ""
Write-Host "Piper TTS installed under: $ttsDir"
Write-Host "Voices: $($manifest.voices.id -join ', ')"
Write-Host "Restart Sentinel, then open the voice menu."
