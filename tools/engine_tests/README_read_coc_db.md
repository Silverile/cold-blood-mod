# Чтение CoC .db на Windows

Собрать: `powershell -File scripts/build_coc_db_reader.ps1`.
Нужны локальные исходники OpenXRay и его Release x64 `xrCore.dll`.

Из корня проекта:
```
tools\engine_tests\read_coc_db.exe tools\xray-16\bin\x64\Release\xrCore.dll C:\Games\STALKER-CoC\database\config\scripts.db scripts/sound_theme.script tools/engine_tests/sound_theme.stock.script
```

Архив только читается. Извлекается один явно указанный файл; зашифрованные
архивы не поддерживаются. Код LZHUF берётся из локального движка при сборке,
файлы распаковываются его `rtc_decompress`. EXE, OBJ, generated.cpp и штатные
скрипты — локальные артефакты, в git не включать.
