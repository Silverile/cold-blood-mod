# Иконки первого среза: промпты и условия запуска

Дата: 1 декабря 2026 года. Основание: предметы в `docs/design/slice-01.md` и запрос человека, переданный Claude сообщением #16.

## Статус

**Созданы три текущие PNG и одна архивная версия ЦМТ; импорт в Zone Kit и проверка в игре не выполнялись.** Первый набор: 3 вызова, по одному на предмет. По сообщению #20 выполнен ещё один вызов для редизайна ЦМТ, без дополнительной переделки. Всего за два хода: 4 вызова. Результаты визуально просмотрены. Видимых надписей, логотипов и водяных знаков не обнаружено; полного сравнения с каталогом официальных иконок GSC не проводилось.

Использован встроенный инструмент `image_gen.imagegen` (вызов среды: `image_gen__imagegen`), `transparent_background: true`. Первый набор создан без входных изображений; текущий ЦМТ — с нашей предыдущей версией как референсом (см. раздел переработки). Ответы инструмента содержали `image_url` и `output_hint`, но не название backend/model; точная модель не установлена. CLI/API и API-ключ не использовались. PNG скопированы в проект без изменения пикселей; исходные результаты генератора сохранены на месте.

Разрешение человека передано Claude сообщением #18: «Генерация протестирована в другом проекте, с моей подпиской генерация бесплатна». Это сняло прежнюю остановку. Бесплатность принята по подтверждению человека; фактическое списание/остаток лимита независимо не проверялись. Покупки и регистрация не выполнялись.

По последнему требованию #18 исключён весь читаемый текст. Поэтому перед вызовом строка `Text:` в каждом из трёх подготовленных промптов заменена на общий запрет букв/цифр/логотипов. Ниже записаны **точные отправленные промпты**, включая это изменение и отдельный редизайн ЦМТ по #20. Маркировки ЦМТ и НАКЛАДНЫЕ намеренно не нарисованы.

## Файлы и фактические параметры

| Предмет | Файл | Запрошенный мастер | Фактический результат |
| --- | --- | --- | --- |
| CB_Item_ChipCMT | CB_Item_ChipCMT.png | 1024 × 1024, PNG RGBA | 1254 × 1254, PNG RGBA, 8 бит на канал; альфа есть |
| CB_Item_Ledger | CB_Item_Ledger.png | 1024 × 1024, PNG RGBA | 1254 × 1254, PNG RGBA, 8 бит на канал; альфа есть |
| CB_Item_Hoop | CB_Item_Hoop.png | 1024 × 1024, PNG RGBA | 1254 × 1254, PNG RGBA, 8 бит на канал; альфа есть |

Размер 1024 × 1024 был пожеланием в промпте: отдельного параметра размера доступная схема встроенного инструмента не предоставляет. Фактически текущие и архивное изображения имеют 1254 × 1254; они не уменьшались и не перекодировались. Это не степень двойки и не подтверждённый размер игровой иконки: конечный размер выбрать по реальному аналогу в SDK.

Проверены сигнатура PNG, IHDR, CRC блоков и распакованные пиксели RGBA с восстановлением PNG-фильтров. Во всех текущих файлах углы полностью прозрачны; есть как полностью прозрачные, так и полупрозрачные/непрозрачные пиксели. У кольца центральный пиксель полностью прозрачен. У слабой альфы встречаются пиксели на границах холста; перед финальным импортом проверить края на светлом и тёмном фоне. Большинство пикселей поверхности имеет неполную альфу, поэтому вид на фоне игры нужно оценить отдельно.

| Файл | Прозрачные пиксели A=0 | Полупрозрачные 0<A<255 | Непрозрачные A=255 | Результат визуального осмотра |
| --- | --- | --- | --- | --- |
| CB_Item_ChipCMT.png | 977790 | 594337 | 389 | Тонкая тёмная плата с крупным центральным чипом в открытом металлическом пенале; без надписей и бытовых портов |
| CB_Item_ChipCMT_v1.png (архив) | 796511 | 775437 | 568 | Прежний громоздкий оливковый корпус; заменён по сообщению #20 |
| CB_Item_Ledger.png | 740193 | 831350 | 973 | Потрёпанный тканевый блокнот, вложенные листы и металлический зажим; без надписей |
| CB_Item_Hoop.png | 1039589 | 531889 | 1038 | Синее минеральное кольцо с внутренним свечением, открытым центром; без надписей |

SHA-256 сохранённых файлов:

```text
1efcc536e998fe7844d1fab7ff7adcd55094593720131517b3cbfb8bea99fb99  CB_Item_ChipCMT.png
fc000adb3ff97a7ec8eb2ca2f0a3f12244fb9b12b271016af74deed9cdfa2199  CB_Item_ChipCMT_v1.png
37d3cfafd133423b3956e85c2bc219a98d8ed720a2b02d0b1741a47208e3b932  CB_Item_Ledger.png
e709950113f52409280f02dba31c9d15d839231d54ce9af46c1211e2faae77a3  CB_Item_Hoop.png
```

Все три предмета должны иметь согласованные свет, ракурс и реалистичность. Мелкие надписи — вторичная деталь; читаемость силуэта важнее. Официальные иконки/логотипы/шрифты GSC и текстуры игры не использовались как исходники.

## Переработка ЦМТ по сообщению #20

Сверены К1 гл.6 (модуль с центральным микрочипом, размер не больше купюры, карманный контейнер), гл.13 (хранение платы в пенале) и гл.15 (проверка деталей и схем щупами). Первая версия оказалась слишком громоздкой. Исходная иконка сохранена без изменений как `CB_Item_ChipCMT_v1.png`; текущая `CB_Item_ChipCMT.png` заменена новой версией.

Новый силуэт — тонкая продолговатая тёмная плата с плотной схемотехникой и крупным центральным чипом в открытом узком металлическом пенале. Материал подложки, точное расположение компонентов и металл пенала — художественная интерпретация, не установленная иллюстрация романа. Числа 157 × 69 мм в промпте служат ориентиром масштаба/пропорций; точный физический размер по растровой иконке не проверяется.

Выполнен один вызов встроенного image_gen в режиме редизайна с `transparent_background: true` и единственным `referenced_image_paths`: `mod/art/icons/CB_Item_ChipCMT_v1.png` (передан абсолютный путь в текущем проекте). Референс — наша предыдущая генерация для качества рендера и освещения, не официальный ассет. Дополнительных переделок в этом ходе не было. Название модели инструмент не вернул. Разрешение на генерацию подтверждено человеком через Claude #20, со ссылкой на #18.

При визуальном осмотре: пенал открыт, большая часть платы видна, бытовых портов, читаемого текста и логотипов не обнаружено. Независимость от всех существующих официальных иконок не проверена полным сравнением. Новая версия также не импортировалась в SDK/игру.

## Точный отправленный промпт: CB_Item_ChipCMT (текущая версия)

```text
Use case: precise-object-edit
Asset type: original inventory icon for a realistic post-apocalyptic survival game mod.
The reference is the previous icon to redesign completely. Preserve only its realistic rendering quality, soft neutral upper-left lighting and transparent-background presentation. Replace the bulky square olive casing and exposed consumer-style edge connector entirely. The replacement must have a clearly different, thin, long and narrow silhouette.

Subject: a fictional secret high-technology CMT transformation control module from the Purga-D system. The board itself is approximately banknote-sized, about 157 mm long and 69 mm wide, only a few millimeters thick: a slender rectangle with a length-to-width ratio near 2.3 to 1. Its dimensions are design guidance only, never printed in the image. Show an unusual dark ceramic-composite substrate, extremely dense sophisticated microcircuitry, fine metallic traces and tiny diagnostic probe contact points. A prominent large central transformation microchip should anchor the design. Make the electronics advanced and unfamiliar but physically plausible, not a generic green desktop motherboard or magic object.

The board is resting partially slid out of a slim open brushed-metal pocket protective pen-case. The case is fitted closely to the long narrow board, with a thin open lid behind it, subtle protective lining and minimal thickness. Clearly reveal most of the board and its central chip. The case and board form one compact coherent item. The result should read as delicate expensive proprietary technology carried in a pocket, not a rugged vehicle component or an SSD.

Composition: one isolated item on a genuine transparent background, fully visible and centered, slightly diagonal across a square canvas in a three-quarter top-down product view. Preserve clear margins on every side. The long narrow proportions must be obvious. Aim for a 1024 by 1024 pixel PNG. Use crisp readable forms suitable for a small inventory thumbnail.

Materials and lighting: restrained photorealistic brushed metal, dark ceramic, densely integrated black components and fine silver or muted gold circuit traces. Subtle handling wear only. Soft studio light from the upper left and object-local shading. No dramatic glow, floor or scene.

Text: none. No readable writing, letters, digits, markings, serial numbers, labels, logos or insignia anywhere.
Avoid: bulky square green military housing, big screw lugs, chunky connectors, SATA, USB, PCIe, HDMI, ordinary consumer ports, desktop RAM or SSD silhouettes, copying any official game icon or asset, proprietary typography, frames, captions, watermarks, weapons, hands, extra loose components, measurement graphics, checkerboard background or opaque shadow plane. Keep actual alpha transparency around the entire item.
```

## Точный отправленный промпт: CB_Item_ChipCMT_v1 (архив)

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: a fictional military control circuit board from the Purga-D missile system, partially enclosed in a rugged olive-drab protective metal housing. Show a clearly visible green printed circuit board, a few dark electronic components, an edge connector, worn screws, chipped paint and localized scorch marks. It must read as a portable control module rather than a complete weapon. The design is fictional, not a reconstruction of actual military electronics.
Composition: one isolated object, centered, fully visible, three-quarter top-down product view, occupying about 80 percent of the square with clear space around every edge. Broad readable silhouette and restrained detail suitable for a small inventory thumbnail.
Lighting and materials: realistic matte painted metal, solder mask and dark plastic; soft neutral studio light from the upper left, subtle contact shading confined to the object. Muted utilitarian colors. No environment or floor.
Text: none. No readable writing, letters, numbers, labels, logos or insignia anywhere on the object.
Constraints: make an original realistic game-item render. Do not copy any existing game icon, official asset, logo, recognizable UI layout or proprietary typography. No frame, caption, watermark, hands, person, weapon, extra objects, background shadow plane or checkerboard pattern. Keep transparency real, including around the connector and casing edges.
```

## Точный отправленный промпт: CB_Item_Ledger

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: one battered olive-brown military field notebook containing Captain Chuprenko's records, with a few aged delivery slips tucked inside. A rough fabric cover, worn rounded corners, dirty paper edges, a simple metal clip and creased loose sheets should suggest field records about diverted supplies. The notebook and tucked-in papers form one coherent inventory item, not a scattered collection.
Composition: centered, fully visible, three-quarter top-down product view matching a utilitarian equipment catalog, occupying about 80 percent of the square with clear space around every edge. Keep its silhouette readable as a small inventory thumbnail.
Lighting and materials: realistic coarse cloth, stained cardboard, dull metal and aged paper; soft neutral studio light from the upper left, subtle contact shading confined to the object. Muted utilitarian colors. No environment or floor.
Text: none. No readable writing, letters, numbers, labels, logos or insignia anywhere on the object.
Constraints: make an original realistic game-item render. Do not copy any existing game icon, official asset, logo, recognizable UI layout or proprietary typography. No flags, insignia, frame, caption, watermark, hands, person, extra objects, background shadow plane or checkerboard pattern. Keep transparency real around the papers, notebook and clip.
```

## Точный отправленный промпт: CB_Item_Hoop

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: the fictional anomalous artifact "Medusa Hoop", a single blue shimmering ring. Its continuous circular body has a plausible solid mineral-like surface with subtle translucent depth, irregular fine texture and cool blue light shimmering inside it. The center is an open hole. It should look like an uncanny found object in a grounded survival world, not a jewelry advertisement or a magical portal.
Composition: one isolated ring, centered, fully visible in a slightly tilted three-quarter top-down view, occupying about 80 percent of the square with clear space around every edge. Clear strong silhouette suitable for a small inventory thumbnail.
Lighting and materials: soft neutral studio light from the upper left, restrained blue internal luminescence and fine highlights. The ring body remains clearly readable and is not washed out by bloom. Confine the shimmer to the ring and a very narrow softly fading edge; keep the outer background and central hole transparent. No environment or floor.
Text: none. No readable writing, letters, numbers, labels, logos or insignia anywhere on the object.
Constraints: make an original realistic game-item render. Do not copy any existing game artifact icon, official asset, logo, recognizable UI layout or proprietary typography. No snakes, face, jewelry setting, stand, frame, caption, watermark, hands, person, extra objects, background shadow plane, large glow rectangle or checkerboard pattern. This is a static inventory icon, not an animation or a simulated gameplay effect.
```

## Импорт в Zone Kit: подтверждено и неизвестно

**Подтверждено для Unreal Engine:** PNG входит в поддерживаемые форматы импорта текстур через Content Browser. Источник: [Epic Games, Textures](https://dev.epicgames.com/documentation/en-us/unreal-engine/textures-in-unreal-engine). Это общая документация UE, не спецификация инвентарных иконок конкретной версии S.T.A.L.K.E.R. 2.

**Не установлено по официальной документации Zone Kit:** обязательный размер и соотношение сторон инвентарной иконки, отдельная текстура или атлас, настройки альфы/материала UI, допустимая компрессия, mipmaps, имя поля привязки иконки в прототипе предмета. Проверка поиска по официальным руководствам не дала надёжной спецификации. Не переносить автоматически форматы старой трилогии или габариты ячеек инвентаря на размер исходной текстуры S.T.A.L.K.E.R. 2.

**Наш выбор для исходников, не требование SDK:** квадратный мастер PNG RGBA 1024 × 1024, настоящая прозрачность, отдельный файл на предмет. После осмотра готового аналога в установленном Zone Kit подготовить нужный конечный размер/формат. Квадратный мастер не означает, что все предметы должны занимать одинаковое число ячеек или использовать квадратное отображение в игре.

Порядок проверки на Windows:

1. Найти в SDK один обычный квестовый предмет и его фактическую цепочку привязки иконки. Записать версии игры/SDK и параметры текстуры/материала; оригиналы не изменять.
2. Импортировать копию одной PNG в папку мода. Если игре нужен атлас или другой способ привязки, следовать найденному аналогу вместо выдуманного универсального поля.
3. Проверить альфа-канал, ориентацию, масштаб, цвет и прозрачность в инвентаре, описании предмета и остальных применимых окнах. Изменять настройки компрессии и mipmaps по проверенному UI-аналогу, а не объявлять произвольный preset обязательным.
4. Проверить иконку на светлом и тёмном фоне и в малом размере: без клетчатого фона, прямоугольника свечения и обрезанных краёв. Предмет должен узнаваться по силуэту, без надписей.
5. Проверить упакованный мод в игре, загрузку сохранения и отсутствие подмены иконок других предметов. До этого статус — «сгенерированный исходник, импорт не проверен».

## Условия использования результата

Отдельная лицензия распространения PNG не назначена. Изображения не объявляются CC0, public domain или официальными ассетами GSC.

[OpenAI Terms of Use](https://openai.com/policies/terms-of-use/) предусматривают передачу пользователю прав OpenAI на Output в допустимой законом мере; результат может быть неуникальным. Конкретные применимые условия зависят от аккаунта/договора, через который выполнена генерация. Это не лицензия на исходные произведения, названия или сторонние материалы и не гарантия авторско-правовой охраны результата. Использован встроенный инструмент в текущей подписке по подтверждению человека; точный тариф/договор не устанавливался и платёжные данные не запрашивались. Лицензию распространения проекта выбирает владелец, она здесь не выдумывается.

Для промптов не используются официальные изображения, логотипы и фирменные шрифты. Визуальный просмотр результатов выполнен; видимых логотипов, текста или явной знакомой официальной композиции не обнаружено. Независимость от всех существующих иконок не доказана полным сопоставлением.
