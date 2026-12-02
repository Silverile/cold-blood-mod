# Windows: клавиатура через computer use

Проверено 2026-12-02: с `-i` работают клики и ввод текста в консоль.
`bind_sec console mouse3` открывает консоль. `press_key` для Return, Enter,
KP_Enter и grave не дал ожидаемого действия. Формат нативных сообщений
от sky не измерялся; нулевой скан-код остаётся гипотезой.

Локальный NuGet содержит SDL 2.32.4 (библиотеки/заголовки), исходника
`SDL_windowsevents.c` в нём нет. Проверен официальный исходник тега
[release-2.32.4](https://github.com/libsdl-org/SDL/blob/release-2.32.4/src/video/windows/SDL_windowsevents.c).
Никакие исходники/бинарники SDL не загружены в рабочую папку.

`WindowsScanCodeToSDLScanCode` (228–309) использует скан-код из lParam;
VK-fallback ограничен стрелками, Control и V. Для Return, grave и F10
такого fallback нет. Главное: обработчики WM_KEYDOWN/UP (972–1013)
вызывают SDL_SendKeyboardKey только при известном скан-коде.

Следовательно, при нулевом скан-коде этих клавиш SDL отбрасывает событие
до `CInput::KeyUpdate`. Подмена `keysym.scancode` по `keysym.sym` в движке
не исправит эту ветку. Патч 0015 такого вида не создавался.

Для подтверждения причины нужна диагностика нативного WM_KEYDOWN/UP на
границе SDL (VK и lParam, без изменения доставки), затем исправление
VK-fallback в SDL либо отправки скан-кодов в инструменте. Обычная смена
привязки консоли не решит отсутствие Enter. В исходнике OpenXRay фильтр
SDL_GetKeyboardFocus ограничен XR_PLATFORM_APPLE и не влияет на Windows.

## Патч 0015: восстановление перед SDL

`0015-windows-zero-scancode.patch` устанавливает `SDL_SetWindowsMessageHook`
на время жизни CInput, только на Windows. Для окна игры в фокусе и сообщений
клавиш с нулевыми scan-битами lParam он получает Windows scan через
`MapVirtualKeyW(..., MAPVK_VK_TO_VSC_EX)`, переводит Set-1 в SDL scancode
и добавляет SDL_KEYDOWN/UP. Путь доходит до собственного keyboardState движка
и IR_OnKeyboardPress/Release. Внутренний SDL_GetKeyboardState этим не меняется.

Обрабатываются буквы/цифры, F1–F12, Return/KP Enter, Escape/Tab/Space,
Shift/Alt и основные OEM-клавиши. Существующие SDL VK-fallback (в частности
стрелки, Control, V, Backspace) исключены, чтобы не было дублирования.
Сообщения с физическим скан-кодом не изменяются; SDL_TEXTINPUT не меняется.
Редкие/нестандартные клавиши без scan могут остаться неподдержанными.

Однократный `[CB_INPUT] vk=... scan 0 -> ...` подтверждает срабатывание.
Для измерения добавить `-cb_input_diag`: первые восемь нативных сообщений
клавиатуры записываются с VK и lParam, лог сразу сбрасывается на диск.
На текущем запущенном процессе измерение не проводилось — нужна установка
собранного движка и новый запуск. В игре патч ещё не проверен.

Тест `tools/engine_tests/windows_zero_scan.cpp` не отправляет ввод: проверяет
перевод кодов, MapVirtualKey для Return/F10 и исключения уже обработанных SDL
VK. Он проходит с локальными заголовками SDL 2.32.4 и MSVC.

Release x64 собран MSVC 14.44.35207: цели XR_3DA, xrGame, xrRender_R4.
Лог — `tools/engine_tests/build-win-0015.log`. Из-за устаревшего PCH выполнен
Rebuild; хеши всех изменившихся DLL/EXE записаны в `BUILD_MANIFEST.json`
(`windows_0015`). Установка Codex не выполнялась. Для согласованного комплекта
скопировать перечисленные бинарники из `tools/xray-16/bin/x64/Release/` в `bin/`
закрытой игры. SDL2.dll не изменялась. Код исправления находится в xrEngine.dll.
