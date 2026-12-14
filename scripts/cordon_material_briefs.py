"""Подготовить локальные задания для отдельных сессий без изменения ресурсов CoC."""
import ast
import json
from pathlib import Path
from PIL import Image
from coc_props import parts, inventory, index_files

ROOT = Path(r'F:\ColdBlood')
SOURCE = ROOT/'References/TextureSources'
CAT = ROOT/'Assets/Catalog'
OUT = ROOT/'Assets/Remaster/Cordon'
PLAN = Path(__file__).resolve().parents[1]/'docs/design/cordon-remaster.md'
BATCHES = {
    '01-wood': ['box_wood_02'],
    '02-kitchen': ['kitchen_krujka','kitchen_miska','kitchen_kastrula'],
    '03-mattress': ['mattress02'],
    '04-furniture': ['taburet_village','taburet_wood_01','stul_wood_01'],
    '05-fabric': ['dev_rukzak','item_sleepbag'],
    '06-guitar': ['dev_guitar'],
    '07-food': ['dev_bred','dev_conserv'],
}


def main():
    code = Path(__file__).with_name('ue_base_cordon.py').read_text('utf8')
    placement = next(ast.literal_eval(n.value) for n in ast.parse(code).body
                     if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='PLACEMENT')
    assert set(sum(BATCHES.values(),[])) == {a[0] for a in placement} | {'mattress02'}
    rows = json.loads((CAT/'records.json').read_text('utf8'))
    files = index_files(SOURCE)
    models = list(inventory(SOURCE))
    for batch,names in BATCHES.items():
        dest = OUT/batch
        (dest/'work').mkdir(parents=True,exist_ok=True)
        lines = [f'# {batch}', '', f'Прочитай [план]({PLAN.as_uri()}). Выполни только очередь {batch[:2]}.',
                 'Подготовь пробу базового цвета и отчёт о соответствии исходным UV. '
                 'Результаты сохраняй в work этой папки. При отсутствии точной привязки пометь образец как материал для проекции. '
                 'Не изменяй исходники и уровень. Не используй платные кредиты без согласия автора.', '']
        textures = {}
        for name in names:
            [(key,path)] = [(k,p) for k,p in models if Path(k).stem==name]
            for tex,_,_,uv,f in parts(path.read_bytes()):
                used = uv[f.ravel()]
                lo,hi = used.min(0),used.max(0)
                textures.setdefault(tex,[]).append(
                    f'- {key} · U {lo[0]:.3f}…{hi[0]:.3f} · V {lo[1]:.3f}…{hi[1]:.3f}')
        for tex,uses in textures.items():
            source = files[tex]
            with Image.open(source) as image:
                w,h = image.size
            linked = [a for a in rows if tex in a['textures']]
            lines += [f'## {tex}', '', f'Исходный DDS {w} × {h} — {source}', '', *uses,
                      '', f'Связанные карточки для проверки — {len(linked)}', '']
            for row in linked:
                lines.append(f"- [{row['key']}]({(CAT/row['pic']).as_uri()})")
            lines.append('')
        (dest/'brief.md').write_text('\n'.join(lines),'utf8')
        print(batch,len(textures))


if __name__ == '__main__':
    main()
