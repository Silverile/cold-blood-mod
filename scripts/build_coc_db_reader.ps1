$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$vcvars = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
$oldSearch = $env:NoDefaultCurrentDirectoryInExePath
Push-Location $root
try {
    # Compile the local engine's LZHUF codec with a minimal standalone allocator shim.
    $codec = Get-Content tools/xray-16/src/xrCore/lzhuf.cpp -Raw
    $codec = $codec.Substring($codec.IndexOf('#define MODULE'))
    $shim = "#include <cstdlib>`n#include <cstdio>`n#include <cstring>`n#include <io.h>`nusing u8=unsigned char; using u32=unsigned int;`n#define IC inline`n#define xr_malloc malloc`n#define xr_realloc realloc`n#define xr_free free`n"
    Set-Content tools/engine_tests/read_coc_lzhuf.generated.cpp ($shim + $codec) -Encoding utf8
    Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
    cmd /d /c "call `"$vcvars`" >nul && cl /nologo /EHsc /std:c++17 tools\engine_tests\read_coc_db.cpp tools\engine_tests\read_coc_lzhuf.generated.cpp /Fo:tools\engine_tests\ /Fe:tools\engine_tests\read_coc_db.exe"
    if ($LASTEXITCODE -ne 0) { throw 'Database reader compilation failed' }
} finally {
    $env:NoDefaultCurrentDirectoryInExePath = $oldSearch
    Pop-Location
}
