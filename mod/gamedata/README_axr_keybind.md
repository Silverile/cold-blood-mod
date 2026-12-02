# Привязки CoC на OpenXRay

`scripts/axr_keybind.script` — штатный скрипт установленного CoC 1.4.22 с исправлением
трёх обработчиков клавиатуры. Скопировать в `gamedata/scripts/` закрытой игры.
Пересборка движка не нужна; существующий `configs/axr_options.ltx` сохраняется.

Штатный код проверяет `key_bindings[v]` перед `DIK_keys`. Для встроенных
`DIK_NUMPADENTER` и `DIK_NUMPAD0` строгий luabind OpenXRay выбрасывает `no static`.
Эти значения уже есть в таблице defaults, поэтому удаление файла настроек
не исправляет причину. Имя `func_or_userdata` в трассировке относится к вызову
callback; в исходном `axr_keybind.script:344` объявлен `on_key_press`.

Исправление безопасно получает числовые enum через `pcall`, сохраняет обработку
действий `kCUSTOM*` через `dik_to_bind`, а физические клавиши читает из настроек.
Неизвестные/пустые имена не вызывают действие. Общая семантика luabind не меняется.

Источник: `database/config/scripts.db`, SHA-256
`ef7db90e3363022867c83f1171a65df5e484ab05017a3d0e7639b601b86bc1a8`.
Извлечённый штатный скрипт: SHA-256
`47485794b59464564d2c69d43534c67e35384673a2848e7aeaae42f2a5e0dc3d`.

Проверка Windows: `powershell -File scripts/test_axr_keybind.ps1`.
Использует LuaJIT.dll сборки OpenXRay и userdata с бросающим `__index`.
Проверены press/release/hold, новые и существующие настройки, переназначенная
клавиша, отсутствующий enum и пустое имя. На штатном скрипте тот же тест падает
с `no static 'DIK_NUMPADENTER'`. Запуск новой игры с исправлением ещё не проверен.
