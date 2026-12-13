# Cold Blood — собственный проект UE5

Техническая цель — пройти короткий маршрут от первого лица, проверить отказ, повторный ответ и открытие ворот. Рабочая версия UE 5.6 выбрана для первой сборки. В проекте нет зависимостей от CoC или STALKERonUE.

## Состояние на 13 декабря 2026 года

Создан исходный проект C++ для Windows. Логика поста проверена отдельным тестом MSVC. Редактор UE и UnrealBuildTool на машине не найдены. Сборка игрового модуля, ввод, коллизии, свет, кириллица и прохождение в Unreal ещё не проверены.

В репозитории исходники находятся в `ue/`. На диске F подготовлена отдельная копия для сборки в `F:\ColdBlood\Project\ColdBlood`. Перед следующей сборкой сверять изменения в обеих папках. Автоматической синхронизации нет.

## Запуск

Установить [UE 5.6 через Epic Games Launcher](https://dev.epicgames.com/documentation/en-us/unreal-engine/install-unreal-engine?application_version=5.6) в `F:\ColdBlood\Engines\UE_5.6`. Для C++ сверить [компоненты Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.6).

В PowerShell из каталога с файлом проекта выполнить

```powershell
.\Build.ps1 -Play
```

Сценарий собирает ColdBloodEditor Win64 Development и запускает игру через редактор. Для другого пути установки передать `-EngineRoot`. Для сборки без запуска убрать `-Play`.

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

Из предоставленных автором архивов Maps.7z и Textures.7z подготовлены 32 локации и служебная сцена. Для Кордона использовать `F:\ColdBlood\Assets\CoC-Textured\l01_escape\l01_escape.glb` и отдельно `F:\ColdBlood\Assets\CoC\l01_escape\l01_escape_collision.glb`. В UE эти файлы ещё не импортированы. Проверки и ограничения описаны в `docs/design/coc-maps.md` основного репозитория. Внешние исходники и производные карты хранить вне Git.
