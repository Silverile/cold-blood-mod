$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$vcvars = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
$oldSearch = $env:NoDefaultCurrentDirectoryInExePath
Push-Location $root
try {
    Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
    cmd /d /c "call `"$vcvars`" >nul && cl /nologo /EHsc tools\engine_tests\run_lua_test.cpp /Fo:tools\engine_tests\run_lua_test.obj /Fe:tools\engine_tests\run_lua_test.exe"
    if ($LASTEXITCODE -ne 0) { throw 'Lua test runner compilation failed' }
    & ./tools/engine_tests/run_lua_test.exe (Join-Path $root 'tools/xray-16/bin/x64/Release/LuaJIT.dll') 'tools/engine_tests/sound_theme_test.lua'
    if ($LASTEXITCODE -ne 0) { throw 'sound_theme regression failed' }
} finally {
    $env:NoDefaultCurrentDirectoryInExePath = $oldSearch
    Pop-Location
}
