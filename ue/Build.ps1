param(
    [string]$EngineRoot = 'F:\ColdBlood\UE_5.9',
    [switch]$Play,
    [switch]$Village,
    [switch]$VillageSmoke,
    [switch]$Cordon,
    [switch]$CordonSmoke,
    [switch]$ArtCordon,
    [switch]$ArtCordonSmoke,
    [switch]$DetailCordon,
    [switch]$DetailCordonSmoke,
    [switch]$BaseCordon,
    [switch]$BaseCordonSmoke,
    [switch]$CupCordon,
    [switch]$CupCordonSmoke,
    [switch]$LivedCordon,
    [switch]$LivedCordonSmoke,
    [switch]$HearthCordon,
    [switch]$HearthCordonSmoke,
    [switch]$KitCordon,
    [switch]$KitCordonSmoke,
    [switch]$HouseCordon,
    [switch]$HouseCordonSmoke,
    [switch]$WindCordon,
    [switch]$WindCordonSmoke,
    [switch]$WindClip,
    [switch]$YardCordon,
    [switch]$YardCordonSmoke,
    [switch]$RookieTour,
    [switch]$AshCordon,
    [switch]$AshCordonSmoke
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
$cup = $CupCordon -or $CupCordonSmoke
$campSmoke = $AshCordonSmoke -or $BaseCordonSmoke -or $CupCordonSmoke -or $LivedCordonSmoke -or $HearthCordonSmoke -or $KitCordonSmoke -or $HouseCordonSmoke -or $YardCordonSmoke -or $WindCordonSmoke
$wind = $WindCordon -or $WindCordonSmoke -or $WindClip
$yard = $wind -or $YardCordon -or $YardCordonSmoke
$house = $yard -or $HouseCordon -or $HouseCordonSmoke
$kit = $house -or $KitCordon -or $KitCordonSmoke
$hearth = $kit -or $HearthCordon -or $HearthCordonSmoke
$lived = $hearth -or $LivedCordon -or $LivedCordonSmoke -or $RookieTour
$ash = $BaseCordon -or $AshCordon -or $AshCordonSmoke -or $BaseCordonSmoke -or $cup -or $lived
$detail = $DetailCordon -or $DetailCordonSmoke -or $ash
if ($Village -or $VillageSmoke -or $Cordon -or $CordonSmoke -or $ArtCordon -or $ArtCordonSmoke -or $detail) {
    $lighting = @()
    if ($detail) {
        $level = if ($wind) { 'WindCordon' } elseif ($yard) { 'YardCordon' } elseif ($house) { 'HouseCordon' } elseif ($kit) { 'KitCordon' } elseif ($hearth) { 'HearthCordon' } elseif ($lived) { 'LivedCordon' } elseif ($cup) { 'CupCordon' } elseif ($BaseCordon -or $BaseCordonSmoke) { 'BaseCordon' } elseif ($ash) { 'AshCordon' } else { 'DetailCordon' }
        $lighting = @(
            "-ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=True,[/Script/Engine.RendererSettings]:r.DynamicGlobalIlluminationMethod=1,[/Script/Engine.RendererSettings]:r.ReflectionMethod=1",
            "-ExecCmds=r.Streaming.PoolSize 2560"
        )
    } elseif ($ArtCordon -or $ArtCordonSmoke) {
        $level = 'ArtCordon'
    } elseif ($Cordon -or $CordonSmoke) {
        $level = 'Cordon'
    } else {
        $level = 'Village'
    }
    $map = "/Game/LocalOnly/CB$level/$level"
    if (!(Test-Path -LiteralPath "$PSScriptRoot\Content\LocalOnly\CB$level\$level.umap")) {
        throw 'Missing local map. Run scripts/ue_import_village.py in Unreal Editor first.'
    }
    if ($WindClip) {
        $cmd = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
        $log = "$PSScriptRoot\Saved\WindClip.log"
        & $cmd $project $map -game -CBWindClip -usefixedtimestep -fps=24 -unattended -NoSplash -NoSound -NoP4 -RenderOffscreen -windowed -ResX=1280 -ResY=800 "-abslog=$log" @lighting
        if ($LASTEXITCODE -or !(Select-String -Path $log -Pattern 'CB_WIND frames=288' -Quiet)) { throw 'Incomplete wind clip' }
    } elseif ($RookieTour) {
        $prefix = if ($wind) { 'Wind' } elseif ($yard) { 'Yard' } elseif ($house) { 'House' } elseif ($kit) { 'Kit' } elseif ($hearth) { 'Hearth' } else { 'Rookie' }
        $cmd = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
        $log = "$PSScriptRoot\Saved\${prefix}Tour.log"
        $start = [DateTime]::UtcNow
        & $cmd $project $map -game -CBRookieTour -unattended -NoSplash -NoSound -NoP4 -RenderOffscreen -windowed -ResX=1440 -ResY=900 "-abslog=$log" @lighting
        $frames = Select-String -Path $log -Pattern 'CB_TOUR frames=(\d+)'
        $count = if ($house) { 21 } else { 18 }
        if ($LASTEXITCODE -or !$frames -or [int]$frames.Matches[0].Groups[1].Value -ne $count) { throw 'Incomplete tour' }
        for ($i=0; $i -lt [int]$frames.Matches[0].Groups[1].Value; $i++) {
            $file = Get-Item -LiteralPath ("$PSScriptRoot\Saved\${prefix}{0:D2}.png" -f $i)
            if ($file.LastWriteTimeUtc -lt $start) {throw "Stale $file"}
        }
        Write-Output $frames.Line
    } elseif ($VillageSmoke -or $CordonSmoke -or $ArtCordonSmoke -or $DetailCordonSmoke -or $campSmoke) {
        $cmd = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
        $log = Join-Path $PSScriptRoot "Saved\${level}Smoke.log"
        $shot = Join-Path $PSScriptRoot "Saved\${level}Smoke.png"
        $start = [DateTime]::UtcNow
        & $cmd $project $map -game -CBVillageSmoke -unattended -NoSplash -NoSound -NoP4 -RenderOffscreen -windowed -ResX=1280 -ResY=720 "-abslog=$log" @lighting
        if ($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch 'CB_WALK PASS' -Quiet) -or
            !(Test-Path -LiteralPath $shot) -or (Get-Item -LiteralPath $shot).LastWriteTimeUtc -lt $start) {
            throw "$level walk failed. See $log"
        }
        if ($DetailCordonSmoke -or $campSmoke) {
            if ($campSmoke) {
                foreach ($side in 'LEFT', 'RIGHT') {
                    if (!(Select-String -LiteralPath $log -SimpleMatch "CB_CELLAR $side PASS" -Quiet)) {
                        throw "Cellar $side failed. See $log"
                    }
                }
            }
            $views = if ($ash) { 'Camp', 'AshRuin', 'Refuge', 'RadioRoom' } else { 'Gable', 'Ruin' }
            foreach ($view in $views) {
                $file = Join-Path $PSScriptRoot "Saved\$view.png"
                if (!(Test-Path -LiteralPath $file) -or (Get-Item -LiteralPath $file).LastWriteTimeUtc -lt $start) {
                    throw "Missing inspection frame $view. See $log"
                }
            }
        }
        Write-Output "$level walk passed. Screenshot: $shot"
    } else {
        & $editor $project $map -game -windowed -ResX=1280 -ResY=720 @lighting
    }
} elseif ($Play) {
    & $editor $project -game -windowed -ResX=1280 -ResY=720 -log
}
