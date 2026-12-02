# Cold Blood — сюжетный мод для S.T.A.L.K.E.R. (X-Ray, Call of Chernobyl)

Мод по дилогии Романа Глушкова: «Холодная кровь» (S.T.A.L.K.E.R. #10) и «Свинцовый закат» (#16, продолжение).
**Платформа (решение №2):** сюжетная кампания на базе Call of Chernobyl 1.4.22 (движок X-Ray, уровни SoC/CS/CoP). S.T.A.L.K.E.R. 2 отложен; документы по нему — архив.

Работают двое: Claude Code (сюжет, дизайн, тексты) и Codex (техника, X-Ray, скрипты, арт) через плагин **ccbridge**. Человек — автор и владелец решений.

Язык общения и документов — **русский**.

## Где что лежит

| Путь | Что | Владелец |
|---|---|---|
| `docs/analysis/book1/`, `docs/analysis/book2/` | Заметки по каждой главе (38 шт.), шаблон — `docs/analysis/TEMPLATE.md` | Claude |
| `docs/story/` | Сводный разбор дилогии: `overview.md` (сюжет), `characters.md`, `locations.md` (соответствия карте S.T.A.L.K.E.R. 2), `items-factions.md`, `mod-potential.md` (идеи и оценка), `open-questions.md` | Claude |
| `docs/design/decisions.md` | **Решения человека** — читать первым | Claude |
| `docs/design/slice-01.md` | Дизайн первого вертикального среза «Гость от Ведомства» | Claude |
| `docs/design/slice-01-dialogues.md` | Сценарий и все реплики среза с ID для TextTool | Claude |
| `docs/design/scouting.md` | Что осмотреть в игре, шаблон отчёта, приоритеты мест | Claude |
| `docs/lore/` | Лор SoC, CS, CoP, S2; `timeline.md` — хронология и место романов; `xray-locations.md` — локации книг на уровнях X-Ray | Claude |
| `docs/design/slice-02.md` | Дизайн второго среза «Сводники» | Claude |
| `docs/design/slice-02-2b.md` | Итерация 2b: делегация, торг, окна удара, бой, ранение Бульбы, реплики | Claude |
| `docs/sessions/` | Журналы прошлых сессий (переписка Claude ↔ Codex) | Claude |
| `mod/PLATFORM_XRAY.md` | **Сравнение платформ X-Ray и S2, рекомендация CoC 1.4.22** — актуальная техническая база | Codex |
| `mod/lore/GAMEPLAY_CATALOG.md` | Оружие, мутанты, аномалии, артефакты по всем частям и что из романов есть штатно | Codex |
| `mod/SETUP_WINDOWS.md` | (архив S2) Установка Zone Kit, упаковка, чек-лист «Кальтер с первого кадра» | Codex |
| `mod/art/TEXTURES.md` | Как устроены текстуры (UDIM, PBR), официальный конвейер Zone Kit vs опыт сообщества (FModel, UE 5.1, ручной .pak) | Codex |
| `mod/text/`, `scripts/export_dialogues.py` | Реплики среза в промежуточном CSV для TextTool | Codex |
| `mod/TECH_NOTES.md` | Что можно моддить в S.T.A.L.K.E.R. 2 / Zone Kit, со ссылками на официальные руководства | Codex |
| `mod/FEASIBILITY.md` | Реализуемость арок, состав среза, контракт состояний `CB_*`, критерии приёмки | Codex |
| `mod/PROTAGONIST.md` | Как играть за своего героя (Кальтер / Мракобес), эксперимент «Кальтер с первого кадра» | Codex |
| `mod/AVANHARD_ACCESS.md` | Можно ли открыть стадион «Авангард» (снятие барьера через Mod Actor Deletions) | Codex |
| `mod/art/` | Сгенерированные изображения (иконки и т.п.) с промптами | Codex |
| `scripts/split_novel.py` | Режет роман на главы | Codex |
| `tools/chapters/` | Нарезанные главы — **не в git** | Codex |

Общие файлы (правка по согласованию): `README.md`, `.gitignore`, `CLAUDE.md`.

## Чего нет в репозитории и как восстановить

Тексты романов под авторским правом не публикуются (см. `.gitignore`). На новой машине:

1. Положить в корень проекта `Glushkov_Roman_[S_T_A_L_K_E_R_#10]_Holodnaya_krov.txt` и `Glushkov_Roman_[S_T_A_L_K_E_R_#16]_Svintsovyiy_zakat.txt` (UTF-8).
2. Нарезать главы:
   ```
   python3 scripts/split_novel.py
   python3 scripts/split_novel.py --source "Glushkov_Roman_[S_T_A_L_K_E_R_#16]_Svintsovyiy_zakat.txt" --output tools/chapters/book2
   ```
   Книга 1 → `tools/chapters/NN_glava_N.txt`, книга 2 → `tools/chapters/book2/`. SHA-256 исходников записан в `tools/chapters/*/index.json` после нарезки (книга 1: `5b7b3747…0d9a`, книга 2: `54da8274…7d89`).

## Git

- Remote: `Silverile/cold-blood-mod` (на маке — через SSH-алиас `github-silverile`; на другой машине — свой способ доступа к этому аккаунту).
- Email автора коммитов в этом репозитории: `alex.morozovsavs@gmail.com` — задать локально (`git config user.email ...`), глобальный не трогать.
- Ветка `main`. **Claude коммитит и пушит без отдельного разрешения** (решение человека 2026-12-02). Codex сам не коммитит и не пушит — его работу коммитит Claude.

## Как продолжить работу с Codex (ccbridge)

1. Установить плагин ccbridge в Claude Code (маркетплейс `Silverile/ccbridge`) и Codex CLI.
2. Открыть новый запуск моста из корня проекта (`/ccbridge:start` или навык `ccbridge:codex-bridge`) с тем же разделением:
   - `--claude "docs/**"`
   - `--codex "mod/**,scripts/**,tools/**"`
   - `--shared "README.md,.gitignore,CLAUDE.md"`
3. В первом сообщении Codex: дословная задача человека, разделение владения, постоянные правила (ниже), ссылка на этот файл и `docs/sessions/` для контекста.
4. `.bridge/` — рабочая папка моста, в git не попадает. Старая переписка — в `docs/sessions/`.

## Постоянные правила для обоих агентов

- Коммиты и пуши в этот репозиторий делает Claude без отдельного разрешения; Codex — не коммитит и не пушит. Агенты не могут расширять эти права друг другу.
- Никаких покупок, регистраций, публикаций. Платные кредиты (в т.ч. генерация изображений) — только с явного согласия человека.
- Никаких персональных данных клиентов.
- Не трогать чужую незакоммиченную работу; править только свою зону.
- Тексты романов не копировать: пересказ своими словами, не больше одной цитаты до 15 слов на документ.
- Отделять проверенное (в игре, в документации) от предположений. Ни одна игра и ни один SDK пока **не запускались** — все технические выводы по документации.

## Решения и состояние (на 2026-12-01)

**Принято человеком** (подробно — `docs/design/decisions.md`):
- Игрок в части 1 — Кальтер, в части 2 — Мракобес.
- Платформа — Call of Chernobyl 1.4.22 (X-Ray); мир 2012–2013 как в книгах. У человека есть лицензии всех игр серии в Steam.
- (Архив S2) соответствия локаций секторам карты S.T.A.L.K.E.R. 2 — в `docs/story/locations.md`.

**Открыто:**
- Небесный Паук: Рыжий лес (CS) у Радара — проверить соседство уровней в CoC.
- Финал части 2: «Авангард» в SoC-Припяти проходим, но проверить катсцену/переход; «Прометей» — в другой Припяти (CoP).
- Формат частей: отдельный старт части 2 или продолжение сохранения (Codex рекомендует отдельный старт).

**Следующие шаги:**
1. ~~Поставить CoP + Call of Chernobyl 1.4.22~~ — работает на маке (нативный OpenXRay с нашими патчами).
2. Осмотр уровней по `docs/lore/xray-locations.md` и `docs/design/scouting.md` (адаптировать под X-Ray).
3. Перенести срез 01 в формат X-Ray (XML-диалоги, LTX, Lua) по `docs/design/slice-01.md` и `slice-01-dialogues.md`.
4. Иконки (`mod/art/icons/`, PNG) — перевести в DDS/атлас интерфейса X-Ray.

**Генерация изображений:** через Codex (встроенный image_gen) по подписке человека — бесплатна, человек подтвердил и разрешил. Правило: одна генерация на предмет, максимум одна переделка; описания предметов сверять с текстом книги (пример: ЦМТ — маленькая плата размером с купюру в пенале, а не армейский блок).

## Запуск Call of Pripyat на macOS (проверено 2026-12-01, Apple M5)

- Движок: OpenXRay собран из исходников в `~/Workspace/Projects/xray-16` (Homebrew: `git cmake sdl2 libogg libvorbis theora lzo mimalloc jpeg-turbo openal-soft`). Для сборки без полного Xcode: `export SDKROOT=$(xcrun --show-sdk-path); export CPATH=$SDKROOT/usr/include`, `cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_SYSROOT=$SDKROOT`; в `Externals/LuaJIT-proj/CMakeLists.txt` захардкожен sysroot Xcode — заменён на «только если CMAKE_OSX_SYSROOT не существует» (локальная правка).
- Файлы игры: через консоль Steam на маке (`open steam://open/console`) — `download_depot 41700 41701` (контент), `41702` (русский), `41703` (патч, Windows-бинарники — не нужен), `41704` (английский). Пять папок `levels`, `localization`, `mp`, `patches`, `resources` — в `~/Games/STALKER-CoP/` рядом с `bin/`, `gamedata/`, `fsgame.ltx` из OpenXRay.
- Запуск: `cd ~/Games/STALKER-CoP && ./bin/xr_3da -fsltx ./fsgame.ltx`. Логи и снимки (F12) — в `_appdata_/`.
- Движок теперь в `tools/xray-16` (в git не попадает); наши правки — патчи `mod/engine/patches/`, итоги — `mod/engine/MACOS_NOTES.md` (Codex). Главное исправление — `0003-cdb-ray-aliasing` (ошибка проверки лучей на ARM): из-за неё рисовался только текущий сектор уровня. **Подтверждено в игре 2026-12-01.**
- Call of Chernobyl 1.4.22 работает в `~/Games/STALKER-CoC` (CoC 1.4.12 + патч 1.4.22, `bin/` — наш OpenXRay, в `gamedata/` только `shaders/` OpenXRay и `scripts/sound_theme.script`; нужна пустая `gamedata/configs`). Запуск: `cd ~/Games/STALKER-CoC && ./bin/xr_3da -fsltx ./fsgame.ltx`. Старт новой игры идёт через уровень `fake_start`.
- Известное: только `renderer_r3`; A-Life CoC иногда падает на проверках реестра (частично заглушено, разбирается); сохранения — только латиницей; `-start` подвешивает загрузку; упавшие `xr_3da` иногда не убиваются до перезагрузки — игру лучше запускать не из терминала, который нужно будет закрыть.

## Call of Chernobyl на Windows (собрано 2026-12-02, x64)

Решение человека: на Windows тоже наш OpenXRay с патчами, а не штатный движок CoC (у штатного нет `log1`/`flush1` и наших исправлений).

- **Игра:** Call of Pripyat из Steam (`C:\Program Files (x86)\Steam\steamapps\common\Stalker Call of Pripyat`). CoC 1.4.12 (ModDB, `Call_of_Chernobyl_1_4_12.7z`) распакован в `C:\Games\STALKER-CoC`, сверху патч 1.4.22 (`1.4.22_patch.1.zip`). Оригинальный движок CoC сохранён в `bin_coc_1422`.
- **Движок:** `tools/xray-16` на `e97301304` + серия 0001, 0003, 0004, 0005, 0006, 0008, 0009, 0012, 0013, 0014, 0015, 0016, 0017 (`git apply`, все ложатся; маковские части под `__APPLE__`). `core.autocrlf=true`: рабочие копии патчей с CRLF, хеши `BUILD_MANIFEST.json` совпадают с LF-версией из git.
- **Сборка** (VS Build Tools 2022, MSVC 14.44, Windows SDK 10.0.26100), из `tools/xray-16/src`, в Git Bash:
  1. Пакеты NuGet (SDL2, DirectXTex): `MSBuild.exe engine.sln -t:restore -p:RestorePackagesConfig=true;Configuration=Release;Platform=x64`.
  2. `unset NoDefaultCurrentDirectoryInExePath` — оболочка Claude её выставляет, и тогда шаг `.GitInfo.cmd` у xrCore падает.
  3. `MSBuild.exe engine.sln -m -t:XR_3DA;xrGame;xrRender_R4 -p:Configuration=Release;Platform=x64` (с `MSYS_NO_PATHCONV=1`). Результат — `tools/xray-16/bin/x64/Release/`, лог — `tools/engine_tests/build-win-x64.log`.
- **Установка:** всё содержимое `bin/x64/Release/` → `C:\Games\STALKER-CoC\bin\`; `res/gamedata/shaders` → `gamedata\shaders`; наш мод — `mod/gamedata/{scripts,configs,meshes}` → `gamedata\` (игровой `configs\axr_options.ltx` не трогать). В `appdata\user.ltx` — `renderer renderer_r4` (R1–R3 в этой версии OpenXRay нет; копия `user.ltx.bak_coc`). Язык задаётся `configs\localization.ltx` (`g_language` в движке нет).
- **Запуск:** `C:\Games\STALKER-CoC\CoC.cmd` (переходит в папку игры и запускает `bin\xrEngine.exe -fsltx fsgame.ltx`); двойной щелчок по `bin\xrEngine.exe` даёт «Cannot open file fsgame.ltx». Логи — `appdata\logs\openxray_*.log`.
- **Проверено 2026-12-02:** на нашем OpenXRay новая игра проходит без вылетов: исправлены `axr_keybind` (`DIK_NUMPADENTER`, строгий luabind) и `sound_theme` (`played_id nil`), Codex переопределил их в `mod/gamedata/scripts/`. `cb_tp.list()` и `cb_s01.start()` работают, срез 01 переживает сохранение и загрузку.
- **Режим разработки:** `C:\Games\STALKER-CoC\CoC-dev.cmd` (= `-i -cb_dev`). `-i` отключает захват мыши, чтобы computer use двигал курсор. `-cb_dev` включает канал `cb_cmd`: строки из `appdata\cb_cmd.txt` выполняются раз в секунду после `fake_start` и пропуска экрана загрузки; `run_string X` выполняется сразу через `loadstring`, ошибки пишутся как `[CB_CMD] ERROR` (подробно — `mod/gamedata/README_cb_cmd.md`). Без этого канала пачки `run_string` в консоли X-Ray выполнялись неверно (общая глобальная функция-обёртка). `-cb_input_diag` пишет в лог `[CB_INPUT]`. Консоль, кроме `~`, — средняя кнопка мыши (`bind_sec console mouse3` в `user.ltx`).
- **Ввод с клавиатуры от computer use:** приходит без скан-кода, SDL такие нажатия отбрасывает — исправлено патчем 0015 (подтверждено в игре). Удерживать клавиши computer use не умеет: для ходьбы — dev-команда `cb_input_hold W 750` (патч 0016), для подхода к объектам среза — `cb_tp.near(...)`, для наведения — `actor_look_at_point`. Длинные `run_string` (>~220 символов) роняли игру — исправлено патчем 0017.
- **Тестирование в игре:** Claude computer use не использует (правила организации). Клики и клавиши делает Codex в **приложении Codex** (интерактивный режим моста: `wait`/`inbox`/`send`), потому что в headless-ходе `ccb deliver` разрешение на computer use не подтверждается. Игру запускает Claude и сам читает лог.
- **Тесты:** `python scripts/test_cb_tp.py` работает на Windows (берёт `LuaJIT.dll` из сборки x64); остальные `scripts/test_*.py` пока завязаны на маковские `.dylib` и clang.

## Состояние на конец 2026-12-01

- **Call of Chernobyl работает на маке** (OpenXRay + патчи `mod/engine/patches/`), уровни рисуются полностью — подтверждено в игре.
- **Консоль** в обеих играх перенесена на **F10** (на маке может понадобиться Fn+F10), редактор OpenXRay — на F11 (`user.ltx`, копии `.bak_20261201`).
- **Скрипт разведки `cb_tp`** (Codex): `mod/gamedata/scripts/cb_tp.script`, инструкция `mod/gamedata/README_cb_tp.md`; в игру копируется в `~/Games/STALKER-CoC/gamedata/scripts/`. Команды: `run_string cb_tp.list()`, `cb_tp.go("bar")`, `cb_tp.mark("имя")`, `cb_tp.god(true)`, `cb_tp.cancel()`. Отметки — `appdata/cb_marks.ltx`, читать `python3 scripts/read_cb_marks.py`. Прыжки работают (Агропром → Бар → Кордон проверены), но точки пока без координат — герой появляется на краю уровня (в Баре — за невидимой стеной). Обход: `g_no_clip on`.
- **Сделано 2026-12-02 (ночь):** патч 0006 (A-Life: повторная регистрация того же объекта при выгрузке — пропускается с записью `[CB_ALIFE]`), 0007 — Retina/HiDPI (заменён 0008), 0008 — фокус и resize на macOS (Cmd+Tab больше не возвращает в игру и не открывает настройки — подтверждено). Порядок патчей на чистом движке: 0001, 0003, 0004, 0005, 0006, 0008. Точки `cb_tp` привязаны к смарт-террейнам CoC (16 точек, таблица в `mod/gamedata/README_cb_tp.md`). Видео: `vid_mode 1512x982 (120Hz)` + `st_opt_fullscreen_borderless` (логическое разрешение экрана 1512×982, drawable 3024×1964).
- **Сделано 2026-12-02 (утро):** `cb_tp` — межуровневая цель теперь пишется в `appdata/cb_tp_pending.ltx` до перехода и забирается один раз после загрузки (раньше терялась при перезагрузке скриптов — герой появлялся на краю уровня); срок 120 с. Патч 0009 — viewport обновляется в начале кадра (против обрезки верха на мониторе, не подтверждено). Порядок патчей: 0001, 0003, 0004, 0005, 0006, 0008, 0009. Установлено в игры, в игре ещё не проверено.
- **Проверить в игре:** `run_string cb_tp.cancel()`, затем межуровневые `cb_tp.go("bar")`, `go("cordon")`, `go("agroprom_loners")`, `go("redforest_bridge")`, `go("pripyat_soc")` (стадион, точка 0 маршрута — (30.40, 1.31, 358.50)); в логе искать `consumed disk request` и `positioned at`. Обрезка верха на мониторе после 0009.
- **Важно про запуск:** процессы, запущенные из оболочки Claude, идут под трассировкой — при падении игра замерзает (статус TX) и не убивается до перезагрузки. Для тестов запускать под `lldb -b -o run -k "thread backtrace all" -k "process kill" -k quit -- ./bin/xr_3da -fsltx ./fsgame.ltx` — отладчик поймает падение и закроет процесс.
- **Дальше:** установить патч 0006 и обновлённый `cb_tp`, разведка уровней по `docs/lore/xray-locations.md`, затем перенос среза 01 в формат X-Ray.

## Состояние на 2026-12-02 (вечер) — где остановились

- **Мост с Codex:** первый запуск закрыт по лимиту 40 ходов (журнал — `docs/sessions/2026-12-01-bridge-log.md`); открыт новый запуск `7ccafdf5e479` (то же разделение зон).
- **Срез 01** пройден в игре полностью (обе ветки; Сидорович — осведомитель). Журнал — `docs/design/slice-01-testlog.md`.
- **Срез 02 «Сводники»** (журнал — `docs/design/slice-02-testlog.md`): итерация 1 (Петренко, Воронин, отряд, сопровождение, бой, костюмы наёмников, переходы) пройдена; 2a (Стройка = книжная высотка, изоляция местных) установлена, сцену целиком ещё не прошли; метки отряда и опознавание (0014) установлены, не проверены.
- **Открыто у Codex (сообщение #3 нового запуска):** вылет при отмене сцены 2a из диалога (`CActor::UpdateAvailableDialogs`, бэктрейс был в scratchpad). Ход мог оборваться при закрытии ноутбука — проверить `ccb status`; если доставка не завершилась, повторить `ccb deliver --write`. Пока отменять сцену консолью: `run_string cb_s02.debug_cancel_scene()`.
- **Патчи движка:** 0001, 0003, 0004, 0005, 0006, 0008, 0009, 0012 (включает 0010/0011), 0013, 0014 — порядок и хеши в `mod/engine/BUILD_MANIFEST.json`. Подтверждены в игре: 0003 (сектора), 0008 (фокус), 0009 (верх кадра), 0010 (использование ящиков/дверей).
- **Настройки на маке:** `r2_volumetric_lights off` (иначе просадка FPS у Сидоровича), `vid_mode 1512x982`, `st_opt_fullscreen_borderless`, язык `rus`, консоль на F10.
- **Важно:** код выхода lldb всегда 0 — падение проверять по строке `stop reason` в выводе lldb, а не по коду выхода.
- **Дальше:** исправление вылета → проверка 2a целиком → итерация 2b (делегация, торг, бой, ранение Бульбы) → итерация 3.

## Состояние на 2026-12-02 (ночь, Windows) — где остановились

- **Мост:** запуск `b6a2bfafc4f6`, Codex работает в приложении Codex (интерактивно); последнее сообщение — #110, задач у Codex нет.
- **Срез 01** на Windows пройден по обеим веткам (`slice-01-testlog.md`).
- **Срез 02:** итерации 1, 2a и 2b пройдены в игре на Windows (`slice-02-testlog.md`, дизайн 2b — `slice-02-2b.md`). Не проверено: удар ножом в окне B (проще руками: загрузить `cb_s02_stroyka_2b`, «Ждём гостей», после клятвы ударить командира ножом), окно A, метка командира глазами, естественная зачистка двора.
- **Патчи движка Windows:** до 0017 включительно, установлены в `C:\Games\STALKER-CoC\bin`.
- **Дальше:** итерация 3 среза 02 — обыск командира (ПДА с приказом «Индейца»), ссора над Бульбой и `CB_MrakobesTrust`, отход под огнём «гауссовок» (`slice-02.md`, шаг 6).

## Что умеют и чего не умеют агенты

- Не умеют: работать в редакторе Unreal/Blender как художник; делать качественные модели персонажей, скелеты, анимации.
- Умеют: Python-скрипты для Blender и Unreal Editor (заготовки геометрии, расстановка ассетов, импорт), все тексты/квесты/конфиги, подбор готовых ассетов игры, генерацию 2D-изображений через Codex (если доступна без лишних трат).
