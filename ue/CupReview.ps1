param(
    [ValidateSet('BaseCordon','CupCordon')][string]$Level = 'CupCordon',
    [string]$EngineRoot = 'F:\ColdBlood\UE_5.9'
)
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'ColdBlood.uproject'
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$map = "/Game/LocalOnly/CB$Level/$Level"
$start = [DateTime]::UtcNow
& $editor $project $map -game -CBCupReview -unattended -NoSplash -NoSound -NoP4 -RenderOffscreen -windowed -ResX=1600 -ResY=1200 "-abslog=$PSScriptRoot\Saved\$($Level)_Cup.log" "-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=True,[/Script/Engine.RendererSettings]:r.DynamicGlobalIlluminationMethod=1,[/Script/Engine.RendererSettings]:r.ReflectionMethod=1" "-ExecCmds=r.Streaming.PoolSize 2560,r.ScreenPercentage 100,r.Tonemapper.Sharpen 0.4"
if ($LASTEXITCODE) {throw "UE $LASTEXITCODE"}
foreach ($i in 0..2) {
    $file = Get-Item -LiteralPath "$PSScriptRoot\Saved\$($Level)_Cup$i.png"
    if ($file.LastWriteTimeUtc -lt $start) {throw "Missing $file"}
    Write-Output $file.FullName
    Copy-Item -LiteralPath $file.FullName -Destination 'F:\ColdBlood\Assets\Remaster\Cordon\Cup\PBR'
}
