"""Парные кадры двух прогонов Unreal. Не меняет пиксели и исходную галерею."""
from pathlib import Path
import re
import sys
from shutil import copyfile
from PIL import Image
from rookie_gallery import SAVED, OUT as BEFORE, SHOTS
from hearth_materials import OUT

ORDER = [10,11,16,2,3,7,6,9,8,1,15,0,17,4,12,13,14,5]


KIT = '--kit' in sys.argv
HOUSE = '--house' in sys.argv
WIND = '--wind' in sys.argv
YARD = WIND or '--yard' in sys.argv
if YARD:
    ORDER = [14,0,17,13,12,20,1,15,2,18,3,4,5,6,7,8,9,10,11,16,19]
elif HOUSE:
    ORDER = [17,13,14,2,3,16,9,10,11,8,6,7,12,0,1,15,4,5]
elif KIT:
    ORDER = [15,1,7,9,8,2,11,4,0,3,6,10,12,13,14,16,17,5]


def gallery():
    old,new = ('Yard','Wind') if WIND else ('House','Yard') if YARD else ("Kit","House") if HOUSE else ('Hearth','Kit') if KIT else ('Rookie','Hearth')
    assert sorted(ORDER)==(list(range(21)) if YARD else sorted(i for i,*_ in SHOTS))
    log = (SAVED/f'{new}Tour.log').read_text('utf8', errors='replace')
    more = ['Шифер над кухней','Дверь у очага','Дом с улицы'] if HOUSE else []
    if re.findall(r'CB_TOUR frames=(\d+)',log)!=[str(len(ORDER)+len(more))]:
        raise ValueError('Нужно дождаться всех камер')
    dest = (OUT.parent/new if YARD or HOUSE or KIT else OUT)/'Review'
    dest.mkdir(exist_ok=True,parents=True)
    titles = {i:title for i,title,_ in SHOTS}
    if HOUSE or YARD:
        titles.update({17:'Фасад от бочки',13:'Западный дом',14:'Кровля с улицы',
                       2:'Обвал стены',3:'Дверь у печи',16:'Окна ночлега',9:'Рамы мастерской',
                       10:'Пол у лежанки',11:'Комната смены',8:'Окно наставников',
                       6:'Кухня',7:'Стена у стола',12:'Дом у дороги',0:'Перед двором',
                       1:'Вид на сарай',15:'Ящик у огня',4:'Подвал с запасами',5:'Подвал связи'})
    if YARD:
        titles.update({14:'Главная улица',0:'Перед бочкой',17:'Двор у огня',13:'Западная тропа',
                       12:'Двор у дороги',18:'Кровля',19:'Проём у печи',20:'Калитка',15:'Ящик с гитарой'})
    nav = []
    for i in ORDER:
        for folder,prefix in [(OUT.parent/old/'Review' if YARD or HOUSE else OUT/'Review' if KIT else BEFORE,old),(SAVED,new)]:
            src = folder/f'{prefix}{i:02}.png'
            with Image.open(src) as im:
                assert im.size==(1440,900)
                im.verify()
            target = dest/src.name
            copyfile(src,target)
            assert target.read_bytes()==src.read_bytes()
        nav.append(f'<button data-num="{i:02}">{titles[i]}</button>')
    page = """<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Деревня новичков · Сравнение</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#111412;color:#eee8dd;font:16px/1.5 system-ui;max-width:1550px;padding:2vw}
header,footer,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
small,a{color:#d6b77d}h1{font-size:clamp(22px,3vw,38px);margin:0}nav{display:flex;gap:6px;flex-wrap:wrap;margin:15px 0}
button{color:inherit;background:#262b28;border:1px solid #474941;cursor:pointer;padding:7px 12px;border-radius:4px;font:inherit;font-size:14px}
button:hover,button[aria-pressed=true]{color:#111412;background:#d6b77d}
#view{position:relative;max-width:min(100%,112vh);margin:auto;--x:38%;overflow:hidden}
img{display:block;width:100%;height:auto;transform-origin:var(--focus,50% 50%)}
#view.zoom img{transform:scale(2)}
#mask{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--x)) 0 0)}
input{position:absolute;inset:0;width:100%;height:100%;margin:0;cursor:ew-resize;opacity:0}
#view:focus-within{outline:2px solid #d6b77d}
#bar{position:absolute;top:0;bottom:0;left:var(--x);border-left:2px solid #eee8dd;pointer-events:none}
#bar:after{content:"↔";position:absolute;top:48%;transform:translateX(-50%);background:#eee8dd;color:#111412;border-radius:50%;padding:5px 9px}
footer,.row{margin:12px auto;max-width:min(100%,112vh)}p{color:#b4b8ac}
</style><header><small>COLD BLOOD　/　КОРДОН　/　UE 5.9</small><span id="counter"></span></header>
<h1>Деревня новичков</h1><nav>BUTTONS</nav>
<div class="row"><a id="left">Исходная сцена ↗</a><strong id="title"></strong><a id="right">После переработки ↗</a></div>
<div id="view"><img id="new" width="1440" height="900" alt="Новые модели"><div id="mask"><img id="old" width="1440" height="900" alt="Исходные модели"></div>
<div id="bar"></div><input type="range" min="0" max="100" value="38" aria-label="Доля исходного кадра"></div>
<footer><button id="prev">← Назад</button><div><button data-x="100">До</button> <button data-x="50">Сравнить</button> <button data-x="0">После</button></div><button id="zoom" aria-pressed="false">Детали ×2</button><button id="next">Дальше →</button></footer>
<p>Перетаскивайте границу на снимке. Ссылки над ним открывают исходные PNG.
Камеры и свет совпадают. Огонь, тени и автоэкспозиция могут немного отличаться между запусками.
Подвал связи и дальние планы оставлены для контроля.</p>
<script>
const $=s=>document.querySelector(s),buttons=[...document.querySelectorAll('nav button')],slider=$('input');
let index=0;
const focus=['0% 90%','78% 40%','58% 47%','5% 34%','72% 54%','40% 42%','56% 40%','81% 53%','0% 85%','54% 40%','46% 20%','0% 45%','68% 47%','0% 78%','50% 50%','2% 63%','83% 33%','20% 79%'];
$('#zoom').onclick=()=>$('#zoom').setAttribute('aria-pressed',$('#view').classList.toggle('zoom'));
function select(n){
 index=(n+buttons.length)%buttons.length;
 const b=buttons[index],id=b.dataset.num;
 $('#view').style.setProperty('--focus',focus[Number(id)]||'50% 50%');
 $('#old').src=$('#left').href='OLD_PREFIX'+id+'.png';
 $('#new').src=$('#right').href='NEW_PREFIX'+id+'.png';
 $('#title').textContent=b.textContent;
 $('#counter').textContent=(index+1)+' / '+buttons.length;
 buttons.forEach(el=>el.setAttribute('aria-pressed',el===b));
}
function split(x){slider.value=x;$('#view').style.setProperty('--x',x+'%');$('#bar').hidden=x==0||x==100}
buttons.forEach((b,i)=>b.onclick=()=>select(i));
document.querySelectorAll('[data-x]').forEach(b=>b.onclick=()=>split(b.dataset.x));
slider.oninput=()=>split(slider.value);
$('#prev').onclick=()=>select(index-1);$('#next').onclick=()=>select(index+1);
select(0);
</script></html>"""
    page = page.replace('OLD_PREFIX',old).replace('NEW_PREFIX',new)
    if HOUSE:
        extras = []
        for i,caption in enumerate(more,18):
            file = f'House{i}.png'
            with Image.open(SAVED/file) as im:
                assert im.size==(1440,900)
                im.verify()
            copyfile(SAVED/file,dest/file)
            assert (dest/file).read_bytes()==(SAVED/file).read_bytes()
            extras.append(f'<a href="{file}"><img src="{file}" alt="{caption}">{caption}</a>')
        page = page.replace('</html>','<h2>Дополнительные ракурсы</h2>'
                            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px">'
                            +''.join(extras)+'</div></html>')
        page = page.replace('Деревня новичков','Дома деревни новичков').replace(
            'Подвал связи и дальние планы оставлены для контроля.',
            'Слева KitCordon, справа HouseCordon. Оба подвала оставлены для контроля.')
        page = re.sub(r'const focus=.*?;',"""const focus=['72% 5%','88% 12%','37% 29%','12% 35%',
        '50% 50%','50% 50%','25% 80%','41% 14%','81% 10%','40% 14%','68% 80%','76% 10%',
        '83% 32%','45% 21%','91% 5%','50% 50%','70% 22%','30% 0%'];""",page)
    if YARD:
        page = page.replace('Деревня новичков','Дворы деревни новичков').replace(
            'Подвал связи и дальние планы оставлены для контроля.',
            'Слева HouseCordon, справа YardCordon. Интерьеры оставлены для контроля.')
    if WIND:
        page = page.replace('Дворы деревни новичков','Ветер в деревне новичков').replace(
            'Слева HouseCordon, справа YardCordon.', 'Слева YardCordon, справа WindCordon.').replace(
            '<nav>', '<p><a href="Wind.mp4">Ветер в движении · 12 секунд ↗</a></p><nav>')
    (dest/'index.html').write_text(page.replace('BUTTONS',''.join(nav)),'utf8')
    print(dest/'index.html')


if __name__ == '__main__':
    gallery()
