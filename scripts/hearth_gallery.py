"""Парные кадры двух прогонов Unreal. Не меняет пиксели и исходную галерею."""
from pathlib import Path
import re
from shutil import copyfile
from PIL import Image
from rookie_gallery import SAVED, OUT as BEFORE, SHOTS
from hearth_materials import OUT

ORDER = [10,11,16,2,3,7,6,9,8,1,15,0,17,4,12,13,14,5]


def gallery():
    assert sorted(ORDER)==sorted(i for i,*_ in SHOTS)
    log = (SAVED/'HearthTour.log').read_text('utf8', errors='replace')
    if re.findall(r'CB_TOUR frames=(\d+)',log)!=[str(len(ORDER))]:
        raise ValueError('Нужно дождаться всех камер')
    dest = OUT/'Review'
    dest.mkdir(exist_ok=True,parents=True)
    titles = {i:title for i,title,_ in SHOTS}
    nav = []
    for i in ORDER:
        for folder,prefix in [(BEFORE,'Rookie'),(SAVED,'Hearth')]:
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
#view{position:relative;max-width:min(100%,112vh);margin:auto;--x:38%}
img{display:block;width:100%;height:auto}#old{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--x)) 0 0)}
input{position:absolute;inset:0;width:100%;height:100%;margin:0;cursor:ew-resize;opacity:0}
#view:focus-within{outline:2px solid #d6b77d}
#bar{position:absolute;top:0;bottom:0;left:var(--x);border-left:2px solid #eee8dd;pointer-events:none}
#bar:after{content:"↔";position:absolute;top:48%;transform:translateX(-50%);background:#eee8dd;color:#111412;border-radius:50%;padding:5px 9px}
footer,.row{margin:12px auto;max-width:min(100%,112vh)}p{color:#b4b8ac}
</style><header><small>COLD BLOOD　/　КОРДОН　/　UE 5.9</small><span id="counter"></span></header>
<h1>Деревня новичков</h1><nav>BUTTONS</nav>
<div class="row"><a id="left">Исходная сцена ↗</a><strong id="title"></strong><a id="right">После переработки ↗</a></div>
<div id="view"><img id="new" width="1440" height="900" alt="Новые модели"><img id="old" width="1440" height="900" alt="Исходные модели">
<div id="bar"></div><input type="range" min="0" max="100" value="38" aria-label="Доля исходного кадра"></div>
<footer><button id="prev">← Назад</button><div><button data-x="100">До</button> <button data-x="50">Сравнить</button> <button data-x="0">После</button></div><button id="next">Дальше →</button></footer>
<p>Перетаскивайте границу на снимке. Ссылки над ним открывают исходные PNG.
Камеры и свет совпадают. Огонь, тени и автоэкспозиция могут немного отличаться между запусками.
Подвал связи и дальние планы оставлены для контроля.</p>
<script>
const $=s=>document.querySelector(s),buttons=[...document.querySelectorAll('nav button')],slider=$('input');
let index=0;
function select(n){
 index=(n+buttons.length)%buttons.length;
 const b=buttons[index],id=b.dataset.num;
 $('#old').src=$('#left').href='Rookie'+id+'.png';
 $('#new').src=$('#right').href='Hearth'+id+'.png';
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
    (dest/'index.html').write_text(page.replace('BUTTONS',''.join(nav)),'utf8')
    print(dest/'index.html')


if __name__ == '__main__':
    gallery()
