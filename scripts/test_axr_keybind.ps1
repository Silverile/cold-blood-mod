$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$vcvars = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
$exe = Join-Path $root 'tools/engine_tests/run_lua_test.exe'
$obj = Join-Path $root 'tools/engine_tests/run_lua_test.obj'
$oldSearch = $env:NoDefaultCurrentDirectoryInExePath
Push-Location $root
try {
    Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
    cmd /d /c "call `"$vcvars`" >nul && cl /nologo /EHsc tools\engine_tests\run_lua_test.cpp /Fo:`"$obj`" /Fe:`"$exe`""
    if ($LASTEXITCODE -ne 0) { throw 'Lua test runner compilation failed' }
    & $exe (Join-Path $root 'tools/xray-16/bin/x64/Release/LuaJIT.dll') 'tools/engine_tests/axr_keybind_test.lua'
    if ($LASTEXITCODE -ne 0) { throw 'axr_keybind regression failed' }
} finally {
    $env:NoDefaultCurrentDirectoryInExePath = $oldSearch
    Pop-Location
    Remove-Item -LiteralPath $exe,$obj -ErrorAction SilentlyContinue
}
