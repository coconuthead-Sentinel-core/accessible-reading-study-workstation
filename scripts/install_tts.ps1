# install_tts.ps1 — download the Piper neural-TTS engine and the curated
# offline voices (US Female/Male + UK Female/Male), and lay them out under
# ./tts where the app expects piper.exe and the .onnx voice files.
#
# Why this isn't checked into git: each voice model is about 60 MB.
# Distributing binaries via git makes the repo huge.
#
# The voice names live in lyceum/tts_voices.py. This script asks that
# module for the download list. With no -Voice argument it fetches
# Amy (US Female), Ryan (US Male, high), Joe (US Male), Cori (UK Female),
# and Alan (UK Male), and removes retired unstable checkpoints.
# Present compatible files are left in place. -Force downloads again.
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

function Test-VoiceConfigCompatible([string]$JsonPath) {
    if (-not (Test-Path $JsonPath)) { return $false }
    $code = "import json,sys; from lyceum.tts_voices import voice_config_compatible; ok,reason=voice_config_compatible(json.load(open(sys.argv[1], encoding='utf-8'))); print(reason); sys.exit(0 if ok else 2)"
    $msg = & py -3 -c $code $JsonPath 2>$null
    if ($LASTEXITCODE -eq 0) { return $true }
    if ($msg) { Write-Host "Re-downloading incompatible voice config: $msg" }
    return $false
}

# --- 1b. Remove retired unstable voice checkpoints (Q37) ------------
if ($manifest.retired) {
    foreach ($oldId in $manifest.retired) {
        foreach ($ext in @(".onnx", ".onnx.json")) {
            $oldPath = Join-Path $voicesDir "$oldId$ext"
            if (Test-Path $oldPath) {
                Write-Host "Removing retired unstable voice file: $oldId$ext"
                Remove-Item $oldPath -Force
            }
        }
    }
}

# --- 2. Voice models ------------------------------------------------
# Each row names its own URL (pinned to v1.0.0 compatible with piper.exe).
# Also checks any existing .onnx.json so incompatible Piper 1.5.0 configs
# are replaced automatically without needing -Force.
foreach ($row in $manifest.voices) {
    $onnxPath = Join-Path $voicesDir $row.onnx_name
    $jsonPath = Join-Path $voicesDir $row.json_name
    if ((-not $Force) -and (Test-Path $onnxPath) -and (Test-VoiceConfigCompatible $jsonPath)) {
        Write-Host "Already present (compatible): $($row.id)"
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
