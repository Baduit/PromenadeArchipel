# Builds promenade.apworld and the BepInEx plugin into dist/.
# Usage: tools\build.ps1 [-Archipelago ..\Archipelago] [-GameDir "C:\...\Promenade"]
param(
    [string]$Archipelago = (Join-Path $PSScriptRoot "..\..\Archipelago"),
    [string]$GameDir = "C:\Program Files (x86)\Steam\steamapps\common\Promenade"
)
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$dist = Join-Path $root "dist"
New-Item -ItemType Directory -Force $dist | Out-Null

Push-Location $Archipelago
try {
    & .venv\Scripts\python.exe Launcher.py "Build APWorlds" -- "Promenade"
    Copy-Item build\apworlds\promenade.apworld $dist -Force
} finally { Pop-Location }

dotnet build (Join-Path $root "mod\APPromenade") -c Release "-p:GameDir=$GameDir"
$out = Join-Path $root "mod\APPromenade\bin\Release\netstandard2.1"
$plugin = Join-Path $dist "APPromenade"
New-Item -ItemType Directory -Force $plugin | Out-Null
Copy-Item (Join-Path $out "APPromenade.dll"), (Join-Path $out "Archipelago.MultiClient.Net.dll") $plugin -Force
Write-Host "Built into $dist"
