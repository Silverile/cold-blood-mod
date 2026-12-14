# Cold Blood — собственный проект UE5

## Сборка и запуск на 14 декабря 2026 года

Рабочая копия — `F:\ColdBlood\Project\ColdBlood-UE59`. Старую копию 5.6 сохранили отдельно. Исходники в `ue/` и рабочую копию сверять вручную. Не копировать в Git созданные редактором настройки с локальными ключами.

Проверена сборка ColdBloodEditor Win64 Development с UE 5.9.0 из `F:\ColdBlood\UE_5.9`, Visual Studio 2022 Build Tools, MSVC 14.44 и .NET Framework 4.8 SDK. Без последнего компонента сборка прерывалась на SwarmInterface. Для другого пути движка указать `-EngineRoot`.

В PowerShell из рабочей копии выполнить одну из команд

```powershell
.\Build.ps1                # Только сборка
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
