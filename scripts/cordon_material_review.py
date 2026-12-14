"""Парные рендеры оригинальных OGF без изменений в картах UE."""
import html
import json
from pathlib import Path
import numpy as np
from PIL import Image
from coc_catalog import Renderer
from coc_props import parts, inventory
from cordon_material_briefs import OUT, CAT, SOURCE

PROBES = [
    ('01-wood', r'wood\wood_plank6', 'Доски', 'box_wood_02'),
    ('02-kitchen', r'prop\prop_kitchen_stuff', 'Посуда', 'kitchen_kastrula'),
    ('03-mattress', r'prop\prop_mattress2', 'Матрас', 'mattress02'),
]


def seam(path):
    # Сравнение соседних пикселей на стыке и внутри тайла в пространстве sRGB.
    with Image.open(path) as im:
        rgb = np.asarray(im, dtype='f')[:, :, :3]
    ratios = []
    for axis in (1, 0):
        edge = np.abs(rgb.take(0,axis)-rgb.take(-1,axis)).mean()
        interior = np.abs(np.diff(rgb,axis=axis)).mean()
        ratios.append(round(float(edge/max(interior,.001)),2))
    return ratios


def main():
    renderer = Renderer()
    db = dict(inventory(SOURCE))
    rows = json.loads((CAT/'records.json').read_text('utf8'))
    dest = OUT/'Review'
    dest.mkdir(exist_ok=True)
    sections = []
    for folder,key,title,hero in PROBES:
        root = OUT/folder/'work'
        before,after = root/'source.png',root/'BaseColor.png'
        if not after.exists():
            print('Pending',folder)
            continue
        with Image.open(after) as image:
            w,h = image.size
            resolution = f'{w} × {h}'
        linked = [a for a in rows if key in a['textures']]
        linked.sort(key=lambda a:Path(a['key']).stem!=hero)
        cards = []
        print(folder,w,h,len(linked))
        for row in linked:
            name = Path(row['key']).stem
            model = list(parts(db[row['key']].read_bytes()))
            assert all(t==key for t,*_ in model)
            pictures = []
            for label,path in [('CoC',before),('Проба',after)]:
                frame,_ = renderer.draw(model,{key:path},False)
                src = name+('-before.png' if path==before else '-after.png')
                frame.save(dest/src)
                pictures.append(f'<figure><img src="{src}" alt="{name}"><figcaption>{label}</figcaption></figure>')
            cards.append(f'<article><h3>{html.escape(name)}</h3><div>{"".join(pictures)}</div></article>')
        tile = ''
        if folder=='01-wood':
            print('Seam X/Y',seam(before),seam(after))
            tile = f'<details><summary>Посмотреть повтор 3 × 3</summary><aside style="background-image:url(../{folder}/work/BaseColor.png)"></aside></details>'
        more = (f'<details><summary>Остальные модели ({len(cards)-1})</summary>{"".join(cards[1:])}</details>'
                if len(cards)>1 else '')
        sections.append(f'<section id="{folder}"><h2>{title} · {resolution}</h2>'
                        f'<a href="../{folder}/work/source.png">Исходная карта</a> · '
                        f'<a href="../{folder}/work/BaseColor.png">Проба в полном размере</a>{tile}'
                        f'{cards[0]}{more}</section>')
    page = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cold Blood · Сравнение материалов</title>
<style>body{background:#161a1b;color:#e8e7df;font:16px/1.5 system-ui;margin:4vw auto;max-width:1000px;padding:0 12px}
a,summary,figcaption{color:#d9bd87}summary{cursor:pointer;padding:12px 0}
div{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}img{width:100%;display:block}
h3{font:16px Consolas,monospace;color:#c0caca}section{border-top:1px solid #444;margin-top:30px}
aside{aspect-ratio:1;background-size:33.333333%}figcaption{text-align:center;padding:6px}p{color:#afbfbb}</style>
<h1>Кордон · Пробы базового цвета</h1>
<p>Слева исходный материал, справа проба. Оригинальные модели и UV, одинаковые камера и свет.
Предварительный рендер OpenGL без карт рельефа и шероховатости. В превью длинная сторона текстуры ограничена 1024 пикселями. Для оценки мелких деталей откройте исходные файлы.</p>
<a href="#01-wood">Доски</a> · <a href="#02-kitchen">Посуда</a> · <a href="#03-mattress">Матрас</a>"""
    if sections:
        (dest/'index.html').write_text(page+''.join(sections)+'</html>','utf8')


if __name__ == '__main__':
    main()
