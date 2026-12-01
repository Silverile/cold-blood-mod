# Иконки первого среза: промпты и условия запуска

Дата: 1 декабря 2026 года. Основание: предметы в `docs/design/slice-01.md` и запрос человека, переданный Claude сообщением #16.

## Статус

**Изображения ещё не генерировались; PNG отсутствуют.** Ни один промпт ниже не отправлен генератору. Это подготовленные точные тексты для будущих вызовов, а не журнал выполненной генерации.

Доступен встроенный инструмент `image_gen.imagegen` (вызов среды: `image_gen__imagegen`), не требующий API-ключа по установленному навыку imagegen. Конкретный backend/model инструмент в доступной схеме не раскрывает; записывать `gpt-image-2` как фактически использованную модель нельзя. CLI/API не запускались.

Человек разрешил генерацию **только без отдельной оплаты/платных кредитов**. По [официальной документации OpenAI Pricing](https://learn.chatgpt.com/docs/pricing), генерация расходует включённые лимиты, а после их исчерпания может расходовать кредиты. В этом сеансе нет проверенного способа узнать остаток лимита текущего аккаунта или запретить инструменту списание кредитов. Поэтому вызов не использован как платная проба.

Для продолжения нужно подтвердить, что вызовы покрываются включённым лимитом и не могут списать платные кредиты, либо получить отдельное явное разрешение человека на расход с указанным бюджетом. Не нужны новый аккаунт, покупка или передача API-ключа для самого встроенного пути; отсутствие такого требования не означает бесплатность конкретного вызова.

## Планируемые файлы и параметры

| Предмет | Будущий файл | Запрошенный мастер | Фактический результат |
| --- | --- | --- | --- |
| CB_Item_ChipCMT | CB_Item_ChipCMT.png | 1024 × 1024, PNG RGBA | Не создан |
| CB_Item_Ledger | CB_Item_Ledger.png | 1024 × 1024, PNG RGBA | Не создан |
| CB_Item_Hoop | CB_Item_Hoop.png | 1024 × 1024, PNG RGBA | Не создан |

По одному вызову на предмет; без референсных изображений. Параметр `transparent_background: true`. Размер указан в промпте: отдельного параметра размера доступная схема встроенного инструмента не предоставляет. Фактический размер, альфу, инструмент/возвращённые метаданные модели и окончательный текст вызова записать после генерации. Не выдавать желаемые параметры за параметры готового файла.

Все три предмета должны иметь согласованные свет, ракурс и реалистичность. Мелкие надписи — вторичная деталь; читаемость силуэта важнее. Официальные иконки/логотипы/шрифты GSC и текстуры игры не используются как исходники.

## Точный подготовленный промпт: CB_Item_ChipCMT

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: a fictional military control circuit board from the Purga-D missile system, partially enclosed in a rugged olive-drab protective metal housing. Show a clearly visible green printed circuit board, a few dark electronic components, an edge connector, worn screws, chipped paint and localized scorch marks. It must read as a portable control module rather than a complete weapon. The design is fictional, not a reconstruction of actual military electronics.
Composition: one isolated object, centered, fully visible, three-quarter top-down product view, occupying about 80 percent of the square with clear space around every edge. Broad readable silhouette and restrained detail suitable for a small inventory thumbnail.
Lighting and materials: realistic matte painted metal, solder mask and dark plastic; soft neutral studio light from the upper left, subtle contact shading confined to the object. Muted utilitarian colors. No environment or floor.
Text: a small worn generic Cyrillic identification stencil reading exactly "ЦМТ" on the casing. No other readable text, numbers, brands or insignia. Use plain generic stencil lettering, not any existing game font.
Constraints: make an original realistic game-item render. Do not copy any existing game icon, official asset, logo, recognizable UI layout or proprietary typography. No frame, caption, watermark, hands, person, weapon, extra objects, background shadow plane or checkerboard pattern. Keep transparency real, including around the connector and casing edges.
```

## Точный подготовленный промпт: CB_Item_Ledger

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: one battered olive-brown military field notebook containing Captain Chuprenko's records, with a few aged delivery slips tucked inside. A rough fabric cover, worn rounded corners, dirty paper edges, a simple metal clip and creased loose sheets should suggest field records about diverted supplies. The notebook and tucked-in papers form one coherent inventory item, not a scattered collection.
Composition: centered, fully visible, three-quarter top-down product view matching a utilitarian equipment catalog, occupying about 80 percent of the square with clear space around every edge. Keep its silhouette readable as a small inventory thumbnail.
Lighting and materials: realistic coarse cloth, stained cardboard, dull metal and aged paper; soft neutral studio light from the upper left, subtle contact shading confined to the object. Muted utilitarian colors. No environment or floor.
Text: only the small generic Cyrillic label "НАКЛАДНЫЕ" may be readable. Other notes are indistinct pencil strokes, not real names, addresses, account numbers or identifiable documents. Use plain generic lettering, not any existing game font.
Constraints: make an original realistic game-item render. Do not copy any existing game icon, official asset, logo, recognizable UI layout or proprietary typography. No flags, insignia, frame, caption, watermark, hands, person, extra objects, background shadow plane or checkerboard pattern. Keep transparency real around the papers, notebook and clip.
```

## Точный подготовленный промпт: CB_Item_Hoop

```text
Use case: product-mockup
Asset type: original inventory item icon for a realistic post-apocalyptic survival game mod.
Create one image only, intended as a 1024 by 1024 pixel square PNG with a genuine transparent background.
Subject: the fictional anomalous artifact "Medusa Hoop", a single blue shimmering ring. Its continuous circular body has a plausible solid mineral-like surface with subtle translucent depth, irregular fine texture and cool blue light shimmering inside it. The center is an open hole. It should look like an uncanny found object in a grounded survival world, not a jewelry advertisement or a magical portal.
Composition: one isolated ring, centered, fully visible in a slightly tilted three-quarter top-down view, occupying about 80 percent of the square with clear space around every edge. Clear strong silhouette suitable for a small inventory thumbnail.
Lighting and materials: soft neutral studio light from the upper left, restrained blue internal luminescence and fine highlights. The ring body remains clearly readable and is not washed out by bloom. Confine the shimmer to the ring and a very narrow softly fading edge; keep the outer background and central hole transparent. No environment or floor.
Text: none.
Constraints: make an original realistic game-item render. Do not copy any existing game artifact icon, official asset, logo, recognizable UI layout or proprietary typography. No snakes, face, jewelry setting, stand, frame, caption, watermark, hands, person, extra objects, background shadow plane, large glow rectangle or checkerboard pattern. This is a static inventory icon, not an animation or a simulated gameplay effect.
```

## Импорт в Zone Kit: подтверждено и неизвестно

**Подтверждено для Unreal Engine:** PNG входит в поддерживаемые форматы импорта текстур через Content Browser. Источник: [Epic Games, Textures](https://dev.epicgames.com/documentation/en-us/unreal-engine/textures-in-unreal-engine). Это общая документация UE, не спецификация инвентарных иконок конкретной версии S.T.A.L.K.E.R. 2.

**Не установлено по официальной документации Zone Kit:** обязательный размер и соотношение сторон инвентарной иконки, отдельная текстура или атлас, настройки альфы/материала UI, допустимая компрессия, mipmaps, имя поля привязки иконки в прототипе предмета. Проверка поиска по официальным руководствам не дала надёжной спецификации. Не переносить автоматически форматы старой трилогии или габариты ячеек инвентаря на размер исходной текстуры S.T.A.L.K.E.R. 2.

**Наш выбор для исходников, не требование SDK:** квадратный мастер PNG RGBA 1024 × 1024, настоящая прозрачность, отдельный файл на предмет. После осмотра готового аналога в установленном Zone Kit подготовить нужный конечный размер/формат. Квадратный мастер не означает, что все предметы должны занимать одинаковое число ячеек или использовать квадратное отображение в игре.

Порядок проверки на Windows:

1. Найти в SDK один обычный квестовый предмет и его фактическую цепочку привязки иконки. Записать версии игры/SDK и параметры текстуры/материала; оригиналы не изменять.
2. Импортировать копию одной будущей PNG в папку мода. Если игре нужен атлас или другой способ привязки, следовать найденному аналогу вместо выдуманного универсального поля.
3. Проверить альфа-канал, ориентацию, масштаб, цвет и прозрачность в инвентаре, описании предмета и остальных применимых окнах. Изменять настройки компрессии и mipmaps по проверенному UI-аналогу, а не объявлять произвольный preset обязательным.
4. Проверить иконку на светлом и тёмном фоне и в малом размере: без клетчатого фона, прямоугольника свечения и обрезанных краёв. Надписи ЦМТ/НАКЛАДНЫЕ не должны быть условием узнаваемости.
5. Проверить упакованный мод в игре, загрузку сохранения и отсутствие подмены иконок других предметов. До этого статус — «сгенерированный исходник, импорт не проверен».

## Условия использования будущего результата

Сейчас результат отсутствует; отдельная лицензия на PNG не назначена. Не маркировать будущие изображения как CC0, public domain или официальные ассеты GSC.

[OpenAI Terms of Use](https://openai.com/policies/terms-of-use/) предусматривают передачу пользователю прав OpenAI на Output в допустимой законом мере; результат может быть неуникальным. Конкретные применимые условия зависят от аккаунта/договора, через который выполнена генерация. Это не лицензия на исходные произведения, названия или сторонние материалы и не гарантия авторско-правовой охраны результата. При генерации зафиксировать применимый режим аккаунта без персональных/платёжных данных; лицензию распространения проекта выбирает владелец, она здесь не выдумывается.

Для промптов не используются официальные изображения, логотипы и фирменные шрифты. Соблюдение запроса об оригинальности дополнительно проверить по самому результату; один текст промпта не является такой проверкой.
