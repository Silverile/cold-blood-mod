$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$vcvars = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
$oldSearch = $env:NoDefaultCurrentDirectoryInExePath
Push-Location $root
try {
    Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
    cmd /d /c "call `"$vcvars`" >nul && cl /nologo /EHsc /std:c++17 /O2 /Itools\xray-16\src /Itools\xray-16\Externals\LuaJIT\src tools\engine_tests\console_thread_source.cpp /Fo:tools\engine_tests\console_thread_source.obj /Fe:tools\xray-16\bin\x64\Release\console_thread_source.exe /link tools\xray-16\build\lib\x64\Release\LuaJIT.lib"
    if ($LASTEXITCODE -ne 0) { throw 'Console source test compilation failed' }
    & tools/xray-16/bin/x64/Release/console_thread_source.exe
    if ($LASTEXITCODE -ne 0) { throw 'Console source regression failed' }
} finally {
    $env:NoDefaultCurrentDirectoryInExePath = $oldSearch
    Pop-Location
}
