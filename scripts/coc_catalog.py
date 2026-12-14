"""Локальная витрина предметов CoC. Требуется ModernGL 3.3+."""
from pathlib import Path
import sys
import html
from functools import lru_cache
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from coc_props import parts, inventory, index_files

GROUPS = {
    'Мебель': 'taburet_village taburet_wood_01 stul_wood_01 stul_school_01 stol_4 child_bench stul_child_01 stul_school_01_br',
    'Лагерь': 'dev_guitar dev_harmonica item_sleepbag equipment_rucksack_01_case dev_rukzak dev_fmradio dev_aptechka_low dev_bandage',
    'Запасы': 'dev_bred dev_conserv dev_kolbasa dev_drink_stalker bottle_3l bottle_bar_stakan butil_2 dev_vodka',
    'Кухня': 'kitchen_krujka kitchen_miska kitchen_kastrula teapot_1 gaz_plita gaz_plita_small kitchen_tarelka1 kitchen_tarelka2 kitchen_bludo kitchen_kastrula_up kitchen_lojka bidon',
    'Хранение': 'box_wood_01 box_wood_02 box_metall_01 box_paper box_1a box_1b box_1c box_bottle_1 bochka_close_1 bochka_close_2 bochka_close_3 bochka_close_4',
    'Техника': 'radiola priemnik_gorizont tv_1 table_lamp_01 transiver rupor speakerphone notebook ventilator_01 ventilator_02 ventilator_03 ventilator_04',
    'Хозяйство': 'vedro_01 banka_kraski_1 tiski kanistra_02 wood_doska1 wood_board_br_03 wood_stolb1 kanistra',
    'Транспорт': 'veh_kavz_u_01 veh_zil_131_u_01 veh_laz_u_01 veh_moskvitch_u_01 veh_niva_u_01 veh_uaz_buhanka_u_01 veh_zaz_968_u_01 veh_zaz_u_01 veh_gaz_u_01 veh_zil_u_01 veh_kamaz_u_01 veh_kamaz_fura_u_01',
    'Ограды и доски': 'wood_fence_1 wood_fence_2 wood_fence_3 wood_fence_4 wood_fence_5 wooden_board_01 wooden_board_01_2m wooden_board_02 wooden_board_03 wooden_board_04 debris_01 hatch_01',
    'Свет': 'light_abajour_1 light_abajour_2_hirez light_abajour_3_hirez light_sharnir_1 light_circle_1 light_signal light_switch_1_green light_switch_1_red',
    'Двери': 'door_wood_100x190_01 door_wood_120x240_01 door_wood_130x245_01 door_wood_130x250_01 door_wood_200x250_01_l door_wood_200x250_01_r door_bar_rostok_02 door_darkvaley_lest_01',
    'Тайники': 'equipment_box_01_case equipment_box_02_case equipment_box_03_case equipment_instrument_case_01_case equipment_electric_box_01_case equipment_electric_box_02_case equipment_hatch_01_case equipment_hatch_02_case',
}
PICKS = '''taburet_village stul_wood_01 box_wood_02 dev_guitar
item_sleepbag dev_rukzak dev_conserv kitchen_krujka
gaz_plita teapot_1 radiola priemnik_gorizont'''.split()


@lru_cache(maxsize=32)
def pixels(path):
    if path is None:
        return (1,1), bytes((160,160,160,255))
    with Image.open(path) as im:
        im.thumbnail((1024,1024))
        return im.size, im.convert('RGBA').tobytes()


class Renderer:
    def __init__(self):
        self.ctx = gl.create_standalone_context(require=330)
        self.ctx.enable(gl.DEPTH_TEST)
        self.fb = self.ctx.simple_framebuffer((480, 360))
        self.fb.use()
        self.program = self.ctx.program(vertex_shader="""#version 330
            in vec3 pos, normal;
            in vec2 uv;
            out vec2 tex;
            out vec3 n;
            void main(){gl_Position=vec4(pos,1); tex=uv; n=normal;}
        """, fragment_shader="""#version 330
            uniform sampler2D diffuse;
            uniform bool cutout;
            in vec2 tex;
            in vec3 n;
            out vec4 color;
            void main(){
                vec4 albedo=texture(diffuse,tex);
                if(cutout && albedo.a < .4) discard;
                vec3 rgb=albedo.rgb;
                float key=max(0.,dot(normalize(n),normalize(vec3(-.6,.9,-.45))));
                color=vec4(rgb*(.76+.55*key),1.);
            }
        """)

    def draw(self, data, files, reverse):
        self.fb.clear(.153,.169,.18)
        # Ортографическая камера. Масштаб подбирается для каждого предмета.
        view = np.array([.48,.46,-.84])
        if reverse:
            view[2] *= -1
        view /= np.linalg.norm(view)
        right = np.cross(view, [0,1,0])
        right /= np.linalg.norm(right)
        axes = np.stack([right,np.cross(right,view),-view], axis=1)
        xyz = np.vstack([p[f.ravel()] for _,p,_,_,f in data])
        bounds = xyz @ axes
        center = (bounds.max(0)+bounds.min(0))/2
        scale = np.array([.75,1,.32])
        scale *= 1.77/max(1e-6,max(np.ptp(bounds,axis=0)*scale))
        for tex,p,n,uv,f in data:
            size,raw = pixels(files.get(tex))
            self.program['cutout'].value = tex.startswith('trees')
            texture = self.ctx.texture(size,4,raw)
            texture.build_mipmaps()
            texture.use()
            vertices = np.column_stack(((p @ axes-center)*scale,n,uv))[f.ravel()]
            buffer = self.ctx.buffer(vertices.astype('f4').tobytes())
            vao = self.ctx.vertex_array(self.program,[(buffer,'3f 3f 2f','pos','normal','uv')])
            vao.render()
            for resource in (vao,buffer,texture):
                resource.release()
        frame = Image.frombytes('RGB', self.fb.size, self.fb.read(), 'raw','RGB',0,-1)
        return frame, ' × '.join(str(round(v*100)) for v in np.ptp(xyz,axis=0)[[0,2,1]])


def main(root, out):
    out.mkdir(parents=True,exist_ok=True)
    renderer = Renderer()
    files = index_files(root)
    models = list(inventory(root))
    sheet = Image.new('RGB',(1120,750),'#181b1c')
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('consola.ttf',17)
    overview = Image.new('RGB',(1400,6000),'#181b1c')
    labels = ImageDraw.Draw(overview)
    small = ImageFont.truetype('consola.ttf',15)
    sections = []
    count = 0
    for group,names in GROUPS.items():
        cards = []
        for name in names.split():
            [(key,path)] = [(k,p) for k,p in models if Path(k).stem==name
                            and (name != 'notebook' or 'el_tehnika' in k)]
            data = [part for part in parts(path.read_bytes()) if 'lights_cone' not in part[0]]
            frame,size = renderer.draw(data,files,name == "radiola")
            row,col = divmod(count,5)
            x,y = col*280,row*250
            overview.paste(frame.resize((272,204)),(x+4,y+4))
            labels.text((x+140,y+226),name,font=small,fill='#e3daca',anchor='mm')
            frame.save(out/(name+'.jpg'),quality=94)
            if name in PICKS:
                row,col = divmod(PICKS.index(name),4)
                x,y = col*280,row*250
                sheet.paste(frame.resize((272,204)),(x+4,y+4))
                pen.text((x+140,y+226),name,font=font,fill='#e3daca',anchor='mm')
            count += 1
            cards.append(f'<article title="{html.escape(key)}"><img src="{name}.jpg" alt="{name}">'
                         f'<b>{name}</b><small>{size} см</small></article>')
        sections.append(f'<section><h2>{group}</h2><div>{"".join(cards)}</div></section>')
    overview.save(out/'all.jpg',quality=92)
    sheet.save(out/'camp.jpg',quality=95)
    header = """<!doctype html><meta charset=utf-8><title>Cold Blood · Предметы CoC</title>
<style>body{background:#16191a;color:#eee8dc;font:16px system-ui;margin:4vw}
div{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
article{background:#272b2e;padding:10px 12px;border-radius:6px;overflow-wrap:anywhere}
img{width:100%}small{display:block;color:#b5bcaf;margin-top:6px}
input{padding:12px;width:50%;font:inherit}h2{color:#d2b88e;margin-top:36px}</style>
<h1>Cold Blood · Обустройство деревни</h1>
<p>Модели CoC из Textures.7z · Габариты по осям в исходной позе, высота последняя.
Масштаб превью разный. Наведите курсор для просмотра пути в архиве.</p>
<input placeholder="Поиск по названию или разделу" oninput="filterCards(this.value)">
<script>function filterCards(q){for(let s of document.querySelectorAll('section')){
let found=false;for(let a of s.querySelectorAll('article')){
a.hidden=!(s.querySelector('h2').textContent+' '+a.title).toLowerCase().includes(q.trim().toLowerCase());
found ||= !a.hidden} s.hidden=!found}}</script>"""
    (out/'selection.html').write_text(header+f' &nbsp; Всего в подборке — {count}'+''.join(sections),'utf8')
    print(count)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
