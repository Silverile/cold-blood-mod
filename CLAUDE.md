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
- Ветка `main`. Коммит и пуш — **только с явного «да» человека** на каждый раз. Обычно после каждого готового куска человек говорит «да, запушить».

## Как продолжить работу с Codex (ccbridge)

1. Установить плагин ccbridge в Claude Code (маркетплейс `Silverile/ccbridge`) и Codex CLI.
2. Открыть новый запуск моста из корня проекта (`/ccbridge:start` или навык `ccbridge:codex-bridge`) с тем же разделением:
   - `--claude "docs/**"`
   - `--codex "mod/**,scripts/**,tools/**"`
   - `--shared "README.md,.gitignore,CLAUDE.md"`
3. В первом сообщении Codex: дословная задача человека, разделение владения, постоянные правила (ниже), ссылка на этот файл и `docs/sessions/` для контекста.
4. `.bridge/` — рабочая папка моста, в git не попадает. Старая переписка — в `docs/sessions/`.

## Постоянные правила для обоих агентов

- Никаких коммитов и пушей без явного одобрения человека; агенты не могут разрешить это друг другу.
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

## Состояние на конец 2026-12-01

- **Call of Chernobyl работает на маке** (OpenXRay + патчи `mod/engine/patches/`), уровни рисуются полностью — подтверждено в игре.
- **Консоль** в обеих играх перенесена на **F10** (на маке может понадобиться Fn+F10), редактор OpenXRay — на F11 (`user.ltx`, копии `.bak_20261201`).
- **Скрипт разведки `cb_tp`** (Codex): `mod/gamedata/scripts/cb_tp.script`, инструкция `mod/gamedata/README_cb_tp.md`; в игру копируется в `~/Games/STALKER-CoC/gamedata/scripts/`. Команды: `run_string cb_tp.list()`, `cb_tp.go("bar")`, `cb_tp.mark("имя")`, `cb_tp.god(true)`, `cb_tp.cancel()`. Отметки — `appdata/cb_marks.ltx`, читать `python3 scripts/read_cb_marks.py`. Прыжки работают (Агропром → Бар → Кордон проверены), но точки пока без координат — герой появляется на краю уровня (в Баре — за невидимой стеной). Обход: `g_no_clip on`.
- **Сделано 2026-12-02 (ночь):** патч 0006 (A-Life: повторная регистрация того же объекта при выгрузке — пропускается с записью `[CB_ALIFE]`), 0007 — Retina/HiDPI (заменён 0008), 0008 — фокус и resize на macOS (Cmd+Tab больше не возвращает в игру и не открывает настройки — подтверждено). Порядок патчей на чистом движке: 0001, 0003, 0004, 0005, 0006, 0008. Точки `cb_tp` привязаны к смарт-террейнам CoC (16 точек, таблица в `mod/gamedata/README_cb_tp.md`). Видео: `vid_mode 1512x982 (120Hz)` + `st_opt_fullscreen_borderless` (логическое разрешение экрана 1512×982, drawable 3024×1964).
- **Открыто у Codex:** финальный viewport берёт высоту 1964 при drawable 1898 (возможная обрезка верха на мониторе на 66 px).
- **Важно про запуск:** процессы, запущенные из оболочки Claude, идут под трассировкой — при падении игра замерзает (статус TX) и не убивается до перезагрузки. Для тестов запускать под `lldb -b -o run -k "thread backtrace all" -k "process kill" -k quit -- ./bin/xr_3da -fsltx ./fsgame.ltx` — отладчик поймает падение и закроет процесс.
- **Дальше:** установить патч 0006 и обновлённый `cb_tp`, разведка уровней по `docs/lore/xray-locations.md`, затем перенос среза 01 в формат X-Ray.

## Что умеют и чего не умеют агенты

- Не умеют: работать в редакторе Unreal/Blender как художник; делать качественные модели персонажей, скелеты, анимации.
- Умеют: Python-скрипты для Blender и Unreal Editor (заготовки геометрии, расстановка ассетов, импорт), все тексты/квесты/конфиги, подбор готовых ассетов игры, генерацию 2D-изображений через Codex (если доступна без лишних трат).
