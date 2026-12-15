"""Локальная галерея из снимков -RookieTour. Файлы UE копируются без обработки."""
import ast
from collections import Counter
from pathlib import Path
import re
from shutil import copyfile
import sys

ROOT = Path(r'F:\ColdBlood')
SAVED = ROOT/'Project/ColdBlood-UE59/Saved'
OUT = ROOT/'Assets/Village'
HERE = Path(__file__).resolve().parent

SHOTS = [
    (14,'Дорога к лагерю','С улицы огонь виден между деревьями.'),
    (0,'У бочки','Между сиденьями оставлен подход к огню со стороны улицы.'),
    (15,'Гитара','Перевёрнутый ящик держит инструмент над мокрой землёй.'),
    (1,'Ужин у огня','Кружка и еда под рукой у сидящего на стуле.'),
    (2,'Западный дом','У огня можно посидеть, не занимая чужую постель.'),
    (3,'У печи','Кастрюля и кружка стоят у стены, подальше от ног.'),
    (16,'Ночлег','Матрасы вдоль двух стен оставляют середину комнаты свободной.'),
    (4,'Провизия','Еда собрана в одном ящике. Второй оставлен под новые запасы.'),
    (5,'Связь','Лампа рядом со станцией, металлический ящик под столом.'),
    (6,'Кухня','Чайник на старой плите. Стол развёрнут вдоль стены.'),
    (7,'На одного','У края стола оставлена одна порция.'),
    (8,'У окна','Приёмник и швейные принадлежности по краям лавки. По центру можно сесть.'),
    (9,'Мастерская','Тиски у ближней кромки, инструмент под рукой. Тяжёлый ящик внизу.'),
    (10,'Первая смена','Перевёрнутый ящик заменяет тумбочку у матраса.'),
    (11,'Вторая смена','В соседнем доме для вещей оставлен табурет.'),
    (12,'Со стороны дороги','Дежурный может присесть сбоку от проезда.'),
    (13,'Со стороны бункера','Табурет у ограды. В окне виден свет очага.'),
    (17,'Обратный путь','Вид в сторону лагеря с улицы.'),
]


def check_plan():
    tree = ast.parse((HERE/'ue_rookie_dressing.py').read_text('utf8'))
    data = {n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
            if isinstance(n,ast.Assign) and n.targets[0].id in ('ITEMS','VIEWS')}
    plan = (HERE.parent/'docs/design/rookie-dressing.md').read_text('utf8')
    expected = {(z,k):int(count) for z,line in enumerate(re.findall(r'^Добавить \| (.*)$',plan,re.M),1)
                for k,count in re.findall(r'(\w+) (\d+)',line)}
    if Counter((z,k) for z,k,*_ in data['ITEMS']) != expected:
        raise ValueError('Расстановка расходится с ведомостью')
    if sorted(i for i,*_ in SHOTS) != list(range(len(data['VIEWS']))):
        raise ValueError('Проверить нумерацию снимков')
    return sorted({k for _,k,*_ in data['ITEMS']})


def gallery():
    log = (SAVED/'RookieTour.log').read_text('utf8', errors='replace')
    if re.findall(r'CB_TOUR frames=(\d+)',log) != [str(len(SHOTS))]:
        raise ValueError('Повторить -RookieTour')
    OUT.mkdir(exist_ok=True,parents=True)
    page = """<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Кордон · Деревня новичков</title>
<style>body{background:#121514;color:#eeeae1;margin:4vw auto;max-width:1440px;padding:0 4vw;font:17px/1.5 system-ui}
a,small{color:#d7b27c}h1{font-size:clamp(32px,5vw,68px);line-height:1.1;margin:.3em 0}
nav{display:flex;flex-wrap:wrap;gap:8px 20px}figure{margin:4rem 0}img{width:100%;height:auto}
figcaption{color:#c6c7bd}b{display:block;color:white;font-size:1.35em}figcaption a{float:right}</style>
<header id="top"><small>COLD BLOOD　 /　 КОРДОН　 /　 UE 5.9</small><h1>Деревня новичков</h1>
<p>64 предмета · 18 видов из игры · Нажмите на кадр для просмотра оригинала 1440 × 900.
Экспозиция обзорных камер подобрана отдельно.</p></header><nav>"""
    page += ''.join(f'<a href="#v{i}">{title}</a>' for i,title,_ in SHOTS)+'</nav>'
    for number,(i,title,caption) in enumerate(SHOTS,1):
        name = f'Rookie{i:02}.png'
        copyfile(SAVED/name, OUT/name)
        page += f"""<figure id="v{i}"><a href="{name}"><img width="1440" height="900"
loading="lazy" src="{name}" alt="{title}"></a><figcaption><a href="#top">↑ Все виды</a>
<b>{number:02}　{title}</b>{caption}</figcaption></figure>"""
    (OUT/'index.html').write_text(page+'</html>','utf8')
    print(OUT/'index.html')


if __name__ == '__main__':
    models = check_plan()
    if '--models' in sys.argv:
        print(*models,sep='\n')
    else:
        gallery()
