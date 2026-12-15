"""Ведомость по зонам из плана, каталога и исходной расстановки UE."""
import ast
from collections import Counter
import csv
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PLAN = HERE.parent/'docs/design/rookie-dressing.md'
CAT = Path(r'F:\ColdBlood\Assets\Catalog')


def main():
    source = ast.parse((HERE/'ue_base_cordon.py').read_text('utf8'))
    placement, = [ast.literal_eval(n.value) for n in source.body if isinstance(n,ast.Assign)
                  and getattr(n.targets[0],'id',None)=='PLACEMENT']
    records = json.loads((CAT/'records.json').read_text('utf8'))
    old = {'01':Counter(), '02':Counter()}
    for key,x,y,*_ in placement:
        if abs(x-318)<350 and abs(y-243)<350:
            old['01'][key] += 1
        elif abs(x+2522)<350 and abs(y-1851)<350:
            old['02'][key] += 1
        else:
            raise ValueError((key,x,y))
    sections,links,rows = [],[],[]
    models,added = Counter(),Counter()
    for chunk in PLAN.read_text('utf8').split('\n### ')[1:]:
        title,body = chunk.split('\n',1)
        zone = title[:2]
        before,items,after = re.split(r'\nДобавить \| (.*)\n',body.split('\n## ')[0])
        extra = Counter()
        if items!='—':
            for spec in items.split(', '):
                key,n = spec.split()
                extra[key] += int(n)
        added.update(extra)
        existing = old.get(zone,Counter())
        cards = []
        for key in existing+extra:
            a, = [r for r in records if r['source']!='GLB' and Path(r['key']).stem==key]
            if a['missing'] or not (CAT/a['pic']).is_file():
                raise ValueError(key)
            models[key] += existing[key]+extra[key]
            rows.append([title,a['key'],existing[key],extra[key],a['size'],', '.join(a['textures'])])
            src = a['pic']
            if key=='kitchen_krujka':
                src = '../Remaster/Cordon/Cup/PBR/CupCordon_Cup1.png'
            assert (CAT/src).is_file()
            cards.append(f'<article><a href="{src}"><img loading="lazy" src="{src}" alt="{key}"></a>'
                         f'<b>{key}</b><small>{a["size"]} см</small>'
                         f'<span>Есть {existing[key]} · добавить до {extra[key]}</span></article>')
        links.append(f'<a href="#z{zone}">{escape(title)}</a>')
        sections.append(f'<section id="z{zone}"><h2>{escape(title)}</h2>'
                        f'<p>{escape(before.strip())}</p><div>{"".join(cards)}</div>'
                        f'<p>{escape(after.strip())}</p><a href="#top">↑ К списку мест</a></section>')
    total = sum(models.values())
    stats = (f'{len(sections)} зон · {len(placement)} предметов уже стоят · до {sum(added.values())} добавлений'
             f' · до {total} экземпляров · {len(models)} моделей')
    print(stats)
    header = """<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Кордон · Обустройство деревни</title>
<style>body{background:#141819;color:#ece9df;max-width:1220px;margin:4vw auto;padding:0 20px;font:16px/1.55 system-ui}
a,span{color:#dfc397}h1,h2{line-height:1.15}section{border-top:1px solid #49504c;margin-top:30px}
nav,div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(224px,100%),1fr));gap:12px}
article,nav a{background:#272b2e;padding:12px;border-radius:6px;overflow-wrap:anywhere}
img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain}small,span,b{display:block}
p,small{color:#bbc6c3}p{max-width:90ch}b{font:16px Consolas,monospace;margin:8px 0}
</style><main id="top"><h1>Деревня новичков · план обустройства</h1>"""
    intro = ('<p>Показаны переносные предметы из каталога. Встроенная обстановка карты считается отдельно. '
             'Зачтём найденные на месте аналоги и уменьшим количество новых предметов. Размеры в исходной позе, высота последняя. '
             'Для кружки показан кадр из CupCordon, в таблице указан исходный ассет.</p>'
             '<p><a href="village.csv">Таблица по зонам</a> · <a href="index.html">Каталог моделей</a></p>')
    page = header+f'<strong>{stats}</strong>'+intro+'<nav>'+''.join(links)+'</nav>'+''.join(sections)
    (CAT/'village.html').write_text(page+'</main></html>','utf8')
    with (CAT/'village.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.writer(stream,delimiter=';')
        writer.writerow(['Зона','Модель CoC','Уже стоит','Добавить максимум','Размеры, см','Исходные текстуры CoC'])
        writer.writerows(rows)


if __name__ == '__main__':
    main()
