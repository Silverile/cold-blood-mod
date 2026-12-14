param(
    [string]$EngineRoot = 'F:\ColdBlood\UE_5.9',
    [switch]$Play,
    [switch]$Village,
    [switch]$VillageSmoke
)
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'ColdBlood.uproject'
$build = Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat'
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (!(Test-Path -LiteralPath $build) -or !(Test-Path -LiteralPath $editor)) {
    throw "Unreal Engine 5.9 missing in $EngineRoot. Use -EngineRoot to specify the installed directory."
}
& $build ColdBloodEditor Win64 Development "-Project=$project" -WaitMutex
if ($LASTEXITCODE -ne 0) { throw "Editor build failed ($LASTEXITCODE)" }
if ($Village -or $VillageSmoke) {
    $map = '/Game/LocalOnly/CBVillage/Village'
    if (!(Test-Path -LiteralPath "$PSScriptRoot\Content\LocalOnly\CBVillage\Village.umap")) {
        throw 'Missing local map. Run scripts/ue_import_village.py in Unreal Editor first.'
    }
    if ($VillageSmoke) {
        $cmd = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
        $log = Join-Path $PSScriptRoot 'Saved\VillageSmoke.log'
        $shot = Join-Path $PSScriptRoot 'Saved\VillageSmoke.png'
        $start = [DateTime]::UtcNow
        & $cmd $project $map -game -CBVillageSmoke -unattended -NoSplash -NoSound -NoP4 -RenderOffscreen -windowed -ResX=1280 -ResY=720 "-abslog=$log"
        if ($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch 'CB_WALK PASS' -Quiet) -or
            !(Test-Path -LiteralPath $shot) -or (Get-Item -LiteralPath $shot).LastWriteTimeUtc -lt $start) {
            throw "Village walk failed. See $log"
        }
        Write-Output "Village walk passed. Screenshot: $shot"
    } else {
        & $editor $project $map -game -windowed -ResX=1280 -ResY=720
    }
} elseif ($Play) {
    & $editor $project -game -windowed -ResX=1280 -ResY=720 -log
}
