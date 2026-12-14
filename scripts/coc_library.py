"""Локальная библиотека из обеих баз моделей и повторяемых мешей карт."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np
from coc_catalog import Renderer
from coc_props import parts, index_files, check
from cordon_pilot import load_glb, read_array

GROUPS = {
    'Мебель и быт': 'stul stol kitchen_room decor',
    'Электротехника': 'el_tehnika keyboard technica',
    'Освещение': 'light',
    'Транспорт': 'vehicles',
    'Тара и ящики': 'balon box',
    'Ограды и доски': 'fence wood_doski',
    'Двери': 'door',
    'Тайники': 'equipment_cache',
    'Утварь и инструменты': 'workshop_room rope firestation',
    'Предметы и припасы': 'devices zpf',
    'Экипировка': 'outfit equipments tfw_badges',
    'Декорации и обломки': 'large_trash small_trash scene_objects',
    'Медицина': 'medical_object',
    'Аномалии и артефакты': 'anomaly artefacts',
    'Прочее': 'dead_body',
}
LOOKUP = {k:g for g,keys in GROUPS.items() for k in keys.split()}
ALIASES = {
    'mattress':'матрас матрац лежанка', 'sleepbag':'спальник спальный мешок',
    'rukzak':'рюкзак', 'rucksack':'рюкзак', 'kastrula':'кастрюля', 'miska':'миска',
    'guitar':'гитара', 'harmonica':'гармошка', 'teapot':'чайник', 'taburet':'табурет',
    'stul':'стул', 'stol':'стол', 'door':'дверь', 'fence':'забор',
    'plita':'плита', 'radio':'радио', 'priemnik':'приёмник', 'krujka':'кружка',
    'kavz':'автобус кавз', 'zil':'зил', 'bochka':'бочка', 'box':'ящик',
    'conserv':'консервы', 'bred':'хлеб', 'lamp':'лампа', 'bottle':'бутылка',
    'stalker_neutral':'одиночки новички', 'bandit':'бандиты', 'zombied':'зомби',
    'freedom':'свобода', 'dolg':'долг', 'ecologist':'учёные', 'monolith':'монолит',
    'trees':'деревья кусты', 'escape':'кордон', 'vedro':'ведро', 'bench':'скамейка',
}


def dm(raw):
    _, tex, data = raw.split(b'\0',2)
    nv, ni = struct.unpack_from('<II',data,12)
    check(20+nv*20+ni*2 == len(data), 'DM length')
    v = np.frombuffer(data,'<f4',nv*5,20).reshape(-1,5)
    f = np.frombuffer(data,'<u2',ni,20+nv*20).reshape(-1,3)
    yield tex.decode('cp1251'),v[:,:3]*[1,1,-1],np.tile([0.,0.,-1.],(nv,1)),v[:,3:],f


def category(key):
    fields = key.split('\\')
    group = fields[1]
    if 'mattress' in key:
        return 'Мебель и быт'
    if group == 'dynamics':
        return LOOKUP.get(fields[2],'Прочее')
    return {'actors':'Персонажи','monsters':'Существа','equipments':'Экипировка',
            'dm':'Погодные эффекты'}.get(group,'Предметы и припасы')


def archive(root):
    for i in range(2):
        table = root/f'models{i}.txt'
        db = f'meshes.db{i}'
        expected = {}
        for line in (root/(db+'.tsv')).read_text('utf-8-sig').splitlines():
            key,size = line.split('\t')
            if key.endswith(('.ogf','.dm')) and not any(k in key for k in ('weapons','grenadier')):
                expected[key] = int(size)
        for line in table.read_text('utf-8-sig').splitlines():
            key,filename = line.split('\t')
            check(re.fullmatch(r'\d+\.(ogf|dm)',filename),filename)
            path = root/table.stem/filename
            check(expected.pop(key) == path.stat().st_size,key)
            if any(k in key for k in ('armory_room','expl_dinamit','\\mi24\\','\\btr\\')):
                continue
            reader = dm if path.suffix=='.dm' else parts
            yield key,db,category(key),list(reader(path.read_bytes()))
        check(not expected,db)


def maps(folder):
    for path in sorted(folder.glob('*/*.glb')):
        scene = load_glb(path)
        doc = scene.doc
        counts = Counter(n.get('mesh') for n in doc['nodes'])
        for i,m in enumerate(doc['meshes']):
            if '_instance_' not in m['name']:
                continue
            data = []
            for part in m['primitives']:
                mat = doc['materials'][part['material']]
                tex = mat['extras']['xray_shader'].split('/',1)[1].split(',')[0].lower()
                attr = part['attributes']
                points,normals,uv = (read_array(scene,attr[k]) for k in ('POSITION','NORMAL','TEXCOORD_0'))
                data.append((tex,points,normals,uv,read_array(scene,part['indices']).reshape(-1,3)))
            if any(t.startswith('wpn') for t,*_ in data):
                continue
            yield path.stem,m['name'],counts[i],data
        del scene


def signature(data):
    h = sha256()
    for tex,*arrays in data:
        h.update(tex.encode()+b'\0')
        for a in arrays:
            h.update(str(a.shape).encode()+a.tobytes())
    return h.hexdigest()


def build(root,folder,out):
    files = index_files(root)
    renderer = Renderer()
    dest = out/'previews'
    dest.mkdir(parents=True,exist_ok=True)
    records,seen = [],{}
    def card(key,source,group,data):
        visible = [a for a in data if 'lights_cone' not in a[0]] or data
        code = signature(visible)
        if code not in seen:
            frame,size = renderer.draw(visible,files,'radiola' in key)
            pic = f'previews/{code[:24]}.jpg'
            frame.save(out/pic,quality=91)
            seen[code] = pic,size
        pic,size = seen[code]
        textures = sorted({a[0] for a in visible})
        record = dict(key=key,source=source,group=group,pic=pic,size=size,
                      triangles=sum(len(a[4]) for a in visible),textures=textures,
                      missing=[t for t in textures if t not in files],maps=[])
        records.append(record)
        return record

    for key,source,group,data in archive(root):
        card(key,source,group,data)
    print('Archive',len(records),flush=True)
    merged = {}
    for location,name,count,data in maps(folder):
        code = signature(data)
        if code not in merged:
            group = 'Растительность карт' if data[0][0].startswith('trees') else 'Объекты карт'
            merged[code] = card(data[0][0]+' · '+code[:8],'GLB',group,data)
        merged[code]['maps'].append([location,name,count])
    for obj in records:
        text = obj['key']+' '+str(obj['maps'])
        obj['tags'] = ' '.join(v for k,v in ALIASES.items() if k in text)
    (out/'records.json').write_text(json.dumps(records,ensure_ascii=False),'utf8')
    print('Total',len(records),'Maps',len(merged),'Missing',sum(bool(a['missing']) for a in records))


def publish(out):
    raw = (out/'records.json').read_text('utf8')
    rows = json.loads(raw)
    check(all((out/r['pic']).stat().st_size for r in rows),'Missing preview')
    template = Path(__file__).with_name('coc_library.html').read_text('utf8')
    page = template.replace('/*RECORDS*/',raw.replace('<',r'\u003c'))
    with (out/'models.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.writer(stream,delimiter=';')
        writer.writerow(['Раздел','Источник','Путь','Габариты, см','Треугольники','Текстуры','Нет DDS','Карта / меш / экземпляры','Превью'])
        for a in rows:
            writer.writerow([a['group'],a['source'],a['key'],a['size'],a['triangles'],
                ', '.join(a['textures']),', '.join(a['missing']),
                ' | '.join(f'{loc} / {mesh} / {n}' for loc,mesh,n in a['maps']),a['pic']])
    temp = out/'index.tmp'
    temp.write_text(page,'utf8')
    temp.replace(out/'index.html')


if __name__ == '__main__':
    source,levels,target = map(Path,sys.argv[1:4])
    if '--publish' not in sys.argv:
        build(source,levels,target)
    if '--build-only' not in sys.argv:
        publish(target)
