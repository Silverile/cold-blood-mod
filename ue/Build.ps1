param(
    [string]$EngineRoot = 'F:\ColdBlood\Engines\UE_5.6',
    [switch]$Play
)
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'ColdBlood.uproject'
$build = Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat'
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (!(Test-Path -LiteralPath $build) -or !(Test-Path -LiteralPath $editor)) {
    throw "Unreal Engine 5.6 missing in $EngineRoot. Use -EngineRoot to specify the installed directory."
}
& $build ColdBloodEditor Win64 Development "-Project=$project" -WaitMutex
if ($LASTEXITCODE -ne 0) { throw "Editor build failed ($LASTEXITCODE)" }
if ($Play) {
    & $editor $project -game -windowed -ResX=1280 -ResY=720 -log
}
