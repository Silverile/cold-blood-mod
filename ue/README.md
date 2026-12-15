# Cold Blood — собственный проект UE5

## Сборка и запуск на 15 декабря 2026 года

Рабочая копия — `F:\ColdBlood\Project\ColdBlood-UE59`. Старую копию 5.6 сохранили отдельно. Исходники в `ue/` и рабочую копию сверять вручную. Не копировать в Git созданные редактором настройки с локальными ключами.

Проверена сборка ColdBloodEditor Win64 Development с UE 5.9.0 из `F:\ColdBlood\UE_5.9`, Visual Studio 2022 Build Tools, MSVC 14.44 и .NET Framework 4.8 SDK. Без последнего компонента сборка прерывалась на SwarmInterface. Для другого пути движка указать `-EngineRoot`.

В PowerShell из рабочей копии выполнить одну из команд

```powershell
.\Build.ps1                # Только сборка
.\Build.ps1 -BaseCordon    # Текущая деревня с исходными предметами CoC
.\Build.ps1 -BaseCordonSmoke # Проход, два спуска и пять снимков
.\Build.ps1 -AshCordon     # Предыдущий вариант деревни
.\Build.ps1 -AshCordonSmoke # Проход, два спуска и пять снимков
.\Build.ps1 -DetailCordon  # Два обновлённых дома, берёзы и Lumen
.\Build.ps1 -DetailCordonSmoke # Проход и три контрольных ракурса
.\Build.ps1 -ArtCordon     # Кордон с новыми материалами и освещением
.\Build.ps1 -ArtCordonSmoke # Проверка и снимок Saved\ArtCordonSmoke.png
.\Build.ps1 -Cordon        # Полный Кордон, старт в деревне новичков
.\Build.ps1 -CordonSmoke   # Проверка камеры, ходьбы и коллизии
.\Build.ps1 -Village       # Прогулка по участку Кордона, WASD и мышь
.\Build.ps1 -VillageSmoke  # Автопроход, журнал и кадр в Saved
.\Build.ps1 -Play          # Тест поста на Entry
```

## Пост на Entry

Тестовый пост строится при старте игры из стандартных кубов на пустой карте Entry. В открытом редакторе геометрия появляется только после запуска Play. Временный пароль и планировка служат для проверки механики. В основной сценарий они не включены.

1. Подойти к устройству справа от ворот с помощью WASD и мыши. Нажать F.
2. Выбрать 1 и убедиться, что ворота остаются закрыты. Нажать F ещё раз.
3. Отойти от поста и проверить отмену диалога. Вернуться, нажать F и выбрать 2.
4. Пройти через открывшиеся ворота до сообщения о завершении. Сохранение прогресса пока отсутствует.

## Отдельная проверка без UE

В консоли разработчика Visual Studio x64 из каталога проекта выполнить

```bat
cl /nologo /EHsc /std:c++20 /W4 /WX /utf-8 Tests\PostStateTest.cpp /Fo:F:\ColdBlood\Builds\PostStateTest.obj /Fe:F:\ColdBlood\Builds\PostStateTest.exe
F:\ColdBlood\Builds\PostStateTest.exe
```

## Карты

Карты Cordon и Village уже есть в рабочей копии на F. В Git локальные ресурсы не входят. Для чистой копии подготовить GLB по [инструкции](../docs/design/coc-maps.md), собрать проект и один раз запустить импорт из корня репозитория

```powershell
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = 'F:\ColdBlood\Project\ColdBlood-UE59\ColdBlood.uproject'
$script = (Resolve-Path scripts/ue_import_village.py).Path
& $editor $project "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -NullRHI
```

Проверить отметку `CB_VILLAGE_OK` в журнале редактора. Импортёр отказывается перезаписывать каталог с ресурсами.
Для полного Кордона использовать те же переменные PowerShell и отдельный набор файлов. Запускать только для новой карты.

```powershell
python scripts/cordon_pilot.py F:\ColdBlood\Assets --full
& $editor $project "-ExecutePythonScript=$script" -CBCordon -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -NullRHI
```

Отметка импорта — `CB_CORDON_OK`. Карта хранится в `Content\LocalOnly\CBCordon\Cordon.umap`. Управление на обеих картах одинаковое. При движении мыши вверх камера поднимается. В проекте используется отрицательный коэффициент UE InputPitchScale и включён bEnableLegacyInputScales.

## Визуальная версия ArtCordon

На F уровень готов. Для повторной сборки в чистом проекте сначала создать Cordon. Затем из корня репозитория запустить команды ниже с теми же переменными `$editor` и `$project`. Для материалов нужен рендеринг. Первый сценарий создаёт отдельную карту, второй добавляет на неё объёмные доски и корректирует оттенки травы и камней. Существующую карту ArtCordon первый сценарий не перезаписывает.

```powershell
python scripts/cordon_surfaces.py
python scripts/cordon_fence.py
foreach ($name in 'ue_cordon_art', 'ue_cordon_fence') {
    $script = (Resolve-Path "scripts/$name.py").Path
    & $editor $project "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
    if ($LASTEXITCODE -ne 0) { throw $name }
}
```

Контрольные отметки в журнале редактора — `CB_SURFACES 144`, `CB_ART_READY`, `CB_FENCE_READY`. Геометрия и материалы сохраняются в `Content\LocalOnly\CBArtCordon`. Уровень ссылается на меши и текстуры исходного Cordon, обе папки нужны для работы.

## DetailCordon

На F карта уже подготовлена. Запускать через `-DetailCordon`. Этот режим передаёт движку настройки Lumen и генерации полей расстояний через командную строку. При прямом открытии карты в редакторе настройки света могут отличаться. Первая загрузка требует времени на подготовку шейдеров.

Для чистой сборки сначала создать ArtCordon и добавить ограды. Из корня репозитория запустить команды ниже с теми же переменными `$editor` и `$project`. Для генерации нужны NumPy и Pillow. Карта зависит от предыдущих папок Cordon и ArtCordon.

```powershell
python scripts/village_pbr.py
python scripts/village_models.py
$script = (Resolve-Path scripts/ue_village_detail.py).Path
& $editor $project "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
```

Ожидаются отметки `CB_DETAIL_INPUT 18 7` и `CB_DETAIL_READY`. Импортёр не заменяет сохранённый уровень. Результаты автоматической проверки находятся в `Saved`. Кадр `DetailCordonSmoke.png` снимается от лица персонажа. Для `Gable.png` и `Ruin.png` тест переключается на отдельную камеру.

## Каталог моделей

Локальная страница `F:\ColdBlood\Assets\Catalog\index.html` содержит поиск по имени, пути, материалам и русским ключевым словам. Рядом сохраняются models.csv и records.json. Для сборки нужны индексы meshes.db0.tsv и meshes.db1.tsv, извлечённые DDS с индексами, экспортированные GLB карт и зависимости из раздела BaseCordon.

```powershell
& scripts/build_coc_db_reader.ps1
$r = 'F:\ColdBlood\References\TextureSources'
foreach ($i in 0,1) {
    & tools/engine_tests/read_coc_db.exe tools/xray-16/bin/x64/Release/xrCore.dll "$r\Textures\meshes.db$i" --models "$r\models$i" | Set-Content "$r\models$i.txt" -Encoding utf8
    if ($LASTEXITCODE) { throw "meshes.db$i" }
}
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
python scripts/coc_library.py $r F:\ColdBlood\Assets\CoC-Textured F:\ColdBlood\Assets\Catalog
```

Срез от 15 декабря 2026 года включает 1 376 OGF и 13 DM. Из 33 проверенных сцен 26 дали 3 292 записи повторяемой геометрии. После объединения по совпадению вершин, нормалей, UV, индексов и имён текстур осталось 1 455 карточек с карт. Архивные пути сохраняются раздельно даже при одинаковом превью. Исключены оружейные ресурсы, ряд боевых объектов и слитая геометрия уровней. Серым показаны участки без DDS у контейнера и двух вариантов камыша.

Проверены декодирование всех изображений, поиск матраса, выбор Кордона, фильтр пропущенных текстур и последняя страница. Логику интерфейса проверили в Node с имитацией DOM. Прямой доступ к локальной вкладке заблокирован браузером. Для обновления только страницы и CSV добавить `--publish`. Модели и превью остаются вне Git.

## CupCordon

Для просмотра новой кружки в рабочей копии выполнить `.\Build.ps1 -CupCordon`. Уровень создан из BaseCordon. При обновлении меняются только две кружки в CupCordon. Для проверки ходьбы и подвалов использовать `-CupCordonSmoke`. [Сравнение в UE](file:///F:/ColdBlood/Assets/Remaster/Cordon/Cup/PBR/index.html) открывается локально.

Для повторной сборки нужны исходный OGF из индекса props0, локальный образец эмали Ivory.png в папке Cup, Pillow, NumPy, SciPy и ModernGL. Запуск из корня репозитория после синхронизации исходников ue и сборки редактора. Исходная текстура, GLB и снимки остаются на диске F.

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$cup = 'F:\ColdBlood\Assets\Remaster\Cordon\Cup'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
python scripts/cup_pbr.py
& 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' "$t\ColdBlood.uproject" "-ExecutePythonScript=$((Resolve-Path scripts/ue_cup_pbr.py).Path)" -unattended -NoSound -NoP4 -RenderOffscreen
& "$t\CupReview.ps1" BaseCordon
& "$t\CupReview.ps1" CupCordon
Copy-Item scripts/cup_review.html "$cup\PBR\index.html"
```

## BaseCordon

Текущий вариант описан в [журнале деревни](../docs/design/rookie-village.md#basecordon). Для первого создания требуется готовая AshCordon с обоими спусками. Повторный запуск скрипта обновляет объекты с зарезервированным префиксом `CoC_` в BaseCordon. Для каталога нужны NumPy, Pillow и ModernGL. Команды выполняются из корня репозитория после подготовки индексов DDS.

```powershell
& scripts/build_coc_db_reader.ps1
$r = 'F:\ColdBlood\References\TextureSources'
foreach ($i in 0,1) {
    & tools/engine_tests/read_coc_db.exe tools/xray-16/bin/x64/Release/xrCore.dll "$r\Textures\meshes.db$i" --props "$r\props$i" | Set-Content "$r\props$i.txt" -Encoding utf8
}
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
python scripts/coc_catalog.py $r F:\ColdBlood\Assets\Catalog
python scripts/coc_props.py $r F:\ColdBlood\Assets\Pilot\Props taburet_village taburet_wood_01 dev_guitar dev_conserv item_sleepbag kitchen_krujka box_wood_02 stul_wood_01 dev_rukzak dev_bred kitchen_kastrula kitchen_miska
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = 'F:\ColdBlood\Project\ColdBlood-UE59\ColdBlood.uproject'
& $editor $project "-ExecutePythonScript=$((Resolve-Path scripts/ue_base_cordon.py).Path)" -unattended -NoSound -NoP4 -RenderOffscreen
```

Проверить отметку `CB_BASE_READY 17`. Варианты с общими именами кадров перезаписывают дополнительные снимки друг друга.

## AshCordon

Для [деревни новичков](../docs/design/rookie-village.md) использовать `-AshCordon`. Уровень в рабочей копии готов. Базовые карты и их ресурсы сохранить. При подготовке с нуля сначала создать DetailCordon. Затем из корня репозитория запустить команды ниже с прежними переменными `$editor` и `$project`.

```powershell
python scripts/village_pbr.py --ash
python scripts/ash_camp.py
python scripts/ash_beds.py
foreach ($name in 'ue_ash_camp', 'ue_ash_beds') {
    $script = (Resolve-Path "scripts/$name.py").Path
    & $editor $project "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
    if ($LASTEXITCODE -ne 0) { throw $name }
}
```

Проверить отметки `CB_ASH_READY` и `CB_BEDS_READY`. Карта находится в `Content\LocalOnly\CBAshCordon`. Автопроверка сохраняет в Saved кадр от первого лица AshCordonSmoke.png и виды с отладочной камеры Camp.png, AshRuin.png, Refuge.png и RadioRoom.png. Входы проверяются раздельно, персонаж переносится на площадку перед каждым порогом и идёт вниз с помощью штатного компонента движения.

## LivedCordon

Сначала собрать CupCordon и синхронизировать код и Build.ps1 с рабочей копией. Команды из корня репозитория для локального индекса CoC и установленного UE 5.9.

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
$models = python scripts/rookie_gallery.py --models
if ($LASTEXITCODE) { throw 'Проверить ведомость' }
python scripts/coc_props.py F:\ColdBlood\References\TextureSources F:\ColdBlood\Assets\Pilot\Lived @models
if ($LASTEXITCODE) { throw 'Ошибка экспорта' }
$script = (Resolve-Path scripts/ue_rookie_dressing.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Ошибка импорта' }
& "$t\Build.ps1" -LivedCordonSmoke
& "$t\Build.ps1" -RookieTour
python scripts/rookie_gallery.py
```

Проверить `CB_LIVED_READY 64 18` и `CB_TOUR frames=18`. Галерея хранится в `F:\ColdBlood\Assets\Village`. Для прогулки запустить `& "$t\Build.ps1" -LivedCordon`. Повторный импорт в LivedCordon пересоздаёт объекты с метками RookieProp_ и RookieView_, обновляет координаты из MOVES и использует уже импортированные меши. Для смены материалов нужен отдельный проход.

## HearthCordon

[Сравнение с LivedCordon](file:///F:/ColdBlood/Assets/Remaster/Cordon/Hearth/Review/index.html). Исходная карта и галерея из раздела выше должны быть на месте. Сначала синхронизировать код и Build.ps1 с рабочей копией и собрать редактор. Для генераторов нужны NumPy, Pillow и SciPy.

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
foreach ($name in 'hearth_materials','hearth_models') {
    python "scripts/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
$script = (Resolve-Path scripts/ue_hearth.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Проверить импорт HearthCordon' }
& "$t\Build.ps1" -HearthCordon -RookieTour
python scripts/hearth_gallery.py
& "$t\Build.ps1" -HearthCordonSmoke
```

Контрольные сообщения — `CB_HEARTH_READY 34 18` и `CB_TOUR frames=18`. Прогулка — `& "$t\Build.ps1" -HearthCordon`. Уровень хранится в Content\LocalOnly\CBHearthCordon. При первом запуске импортёр копирует LivedCordon, при повторном обновляет модели по хешу GLB на отдельной карте. Файлы Hearth00–17 не перезаписывают Rookie00–17. Сравнение использует исходные кадры из Assets\Village и новые из Saved.

## KitCordon

[Сравнение с HearthCordon](file:///F:/ColdBlood/Assets/Remaster/Cordon/Kit/Review/index.html). Нужны собранная карта HearthCordon, её локальные материалы и галерея из предыдущего раздела. Генератор этикеток использует локальный шрифт Arial Bold в Windows. После синхронизации кода и сборки редактора выполнить из корня репозитория.

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
foreach ($name in 'kit_materials','kit_models') {
    python "scripts/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
$script = (Resolve-Path scripts/ue_hearth.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -CBKit -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Проверить импорт KitCordon' }
& "$t\Build.ps1" -KitCordon -RookieTour
python scripts/hearth_gallery.py --kit
& "$t\Build.ps1" -KitCordonSmoke
```

Контрольные сообщения — `CB_KIT_READY 23 18` и `CB_TOUR frames=18`. Прогулка — `& "$t\Build.ps1" -KitCordon`. Отдельная карта в Content\LocalOnly\CBKitCordon. Команда с -CBKit при повторном запуске обновляет только эту карту. Высоты опор заданы в KIT_Z. Кадры Kit00–17 сравниваются с Hearth00–17, исходные изображения остаются без изменений.

## HouseCordon

[Сравнение с KitCordon](file:///F:/ColdBlood/Assets/Remaster/Cordon/House/Review/index.html). Сначала нужны исходный CBCordon.glb из Assets\Pilot\CBCordon, материалы HearthCordon, уровень и галерея KitCordon. Синхронизировать код, включая Build.ps1, и собрать редактор. Команды из корня репозитория.

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
foreach ($name in 'house_materials','house_models') {
    python "scripts/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
$script = (Resolve-Path scripts/ue_hearth.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -CBHouse -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Проверить импорт HouseCordon' }
& "$t\Build.ps1" -HouseCordon -RookieTour
python scripts/hearth_gallery.py --house
& "$t\Build.ps1" -HouseCordonSmoke
```

Контрольные сообщения — `CB_HOUSE_READY 76 18` при проверке прежних камер и `CB_TOUR frames=21` после съёмки. Для прогулки запустить `& "$t\Build.ps1" -HouseCordon`. Уровень хранится в Content\LocalOnly\CBHouseCordon. Повторный запуск -CBHouse обновляет его материалы и пересоздаёт объекты HouseDetail_ и HouseView_. Новые меши загружаются по хешу GLB. Для воспроизведения нужны исходные локальные данные CoC и та же нумерация слотов в CBCordon.glb.

## Дворы деревни новичков · YardCordon

Нужны локальный HouseCordon, CBCordon.glb из Pilot, материалы Hearth, Kit и House, Python с NumPy, Pillow и SciPy. Из корня репозитория после синхронизации и сборки C++ в рабочей копии выполнить

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
foreach ($name in 'yard_materials','yard_models') {
    python "scripts/$name.py"
    if ($LASTEXITCODE) { throw $name }
}
$script = (Resolve-Path scripts/ue_hearth.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -CBYard -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Проверить импорт YardCordon' }
& "$t\Build.ps1" -YardCordon -RookieTour
python scripts/hearth_gallery.py --yard
& "$t\Build.ps1" -YardCordonSmoke
```

При первом импорте создаётся копия HouseCordon. Повторный запуск обновляет материал грунта и четыре объекта YardDetail_ в YardCordon. Контроль импорта — `CB_YARD_READY 4 21`. Если изменились пути в ROUTES, пересобрать и материал, и модели, иначе травяные кочки останутся на прежних местах. Галерея использует 21 исходный PNG из House\Review. Для прогулки запустить `& "$t\Build.ps1" -YardCordon`.

## Деревья и ветер · WindCordon

Нужны локальные YardCordon, CBCordon.glb, текстуры Yard, предыдущая галерея Yard и те же зависимости Python. Для ролика нужен FFmpeg с libx264 из PATH или пакет imageio-ffmpeg в F:\ColdBlood\Builds\windtools. После синхронизации C++ и Build.ps1 с рабочей копией выполнить из корня репозитория

```powershell
$t = 'F:\ColdBlood\Project\ColdBlood-UE59'
$editor = 'F:\ColdBlood\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:PYTHONPATH = 'F:\ColdBlood\Tools\renderlib'
& "$t\Build.ps1"
python scripts/wind_models.py
if ($LASTEXITCODE) { throw 'Проверить геометрию' }
$script = (Resolve-Path scripts/ue_hearth.py).Path
& $editor "$t\ColdBlood.uproject" "-ExecutePythonScript=$script" -CBWind -unattended -NoSplash -NoSound -NoP4 -NoLiveCoding -RenderOffscreen
if ($LASTEXITCODE) { throw 'Проверить импорт WindCordon' }
& "$t\Build.ps1" -WindCordon -RookieTour
& "$t\Build.ps1" -WindClip
python scripts/wind_movie.py
python scripts/hearth_gallery.py --wind
& "$t\Build.ps1" -WindCordonSmoke
```

Прогулка — `& "$t\Build.ps1" -WindCordon`. Первый импорт создаёт отдельную карту на основе YardCordon. Повторный импорт пересоздаёт WindDetail_ и обновляет материалы M_Gale_. В режиме -WindClip камеры 14, 13 и 17 снимают по 96 кадров после 48 кадров прогрева. Снимки хранятся в Saved\WindClip. Видео и галерея находятся в F:\ColdBlood\Assets\Remaster\Cordon\Wind\Review.
