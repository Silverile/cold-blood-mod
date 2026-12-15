"""Процедурные PBR поверхности переносных вещей и оригинальная графика этикеток."""
from shutil import copyfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
from hearth_materials import OUT as HEARTH, unit

OUT = HEARTH.parent/'Kit'
COLORS = dict(Canvas=(102,97,68),Web=(61,61,44),Leather=(91,56,37),
              Wool=(78,85,72),Spruce=(179,119,63),Rose=(76,40,26),
              BluePaint=(46,84,86),RedPaint=(126,49,32),Drab=(84,91,67),
              Loaf=(165,88,36),Flour=(213,176,112),Casing=(140,62,43),
              Salami=(155,79,71),Brass=(187,139,70),Beef=(201,178,132),Fizz=(43,60,74))


def label(name):
    beef = name=='Beef'
    paper = Image.new('RGB',(1024,1024),COLORS[name])
    draw = ImageDraw.Draw(paper)
    red,cream,ink = '#9b3024','#e9d8a6','#362b22'
    def title(x,y,size,text,color):
        font = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',size)
        draw.text((x,y),text,fill=color,font=font,anchor='mm')
    for x in (256,768):
        if beef:
            for y in (22,926):
                draw.rectangle((0,y,1024,y+73),red)
            title(x,180,69,'ГОСТ',ink)
            badge = Image.new('RGB',(512,108),red)
            font = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',81)
            ImageDraw.Draw(badge).text((256,54),'ГОВЯДИНА',fill=cream,font=font,anchor='mm')
            paper.paste(badge.resize((512,530)),(x-256,223))
            title(x,829,68,'ТУШЁНАЯ',ink)
        else:
            draw.polygon([(x-217,749),(x-22,176),(x+186,176),(x+34,434),
                          (x+216,434),(x-112,879),(x-17,561)],'#c07a29')
            draw.rectangle((x-252,371,x+252,547),'#22282b')
            title(x,455,112,'ИМПУЛЬС',cream)
            title(x,926,44,'ЭНЕРГИЯ    0,5 Л',cream)
    return np.asarray(paper,dtype='f')[::-1,::-1]


def bake(name):
    rng = np.random.default_rng(814+sum(map(ord,name)))
    size = 1024 if name in ('Canvas','Spruce','Loaf','BluePaint','Beef','Fizz','RedPaint') else 512
    y,x = np.indices((size,size),dtype='f')/size
    def noise(w,h=None,u=x):
        h = h or w
        return map_coordinates(rng.standard_normal((h,w),dtype='f'),[y*h,u*w],mode='grid-wrap')
    fine = rng.standard_normal(x.shape,dtype='f')
    dust = noise(6)*.57+noise(17)*.41+noise(45)*.24+noise(123)*.15+fine*.12
    metal = x*0
    ao = .96+np.minimum(dust,0)*.09
    color = np.array(COLORS[name],dtype='f')
    rough = .7+dust*.07
    height = .13*fine+.21*dust
    value = 18*dust+fine*4
    if name in ('Canvas','Web','Wool','Leather'):
        weave = np.sin(2*np.pi*x*(size//3))*np.cos(2*np.pi*y*(size//4))
        if name=='Leather':
            weave = abs(noise(100))
            rough -= .23
        else:
            rough += .16
        value += weave*15+noise(197,5)*5
        height += weave*.33
        ao -= np.clip(-dust-.65,0,1)*.25
    elif name in ('Spruce','Rose'):
        u = x+noise(3)*.002+noise(9)*.0004
        grain = noise(333,7,u)*.34+noise(73,4,u)*.42+noise(190,23,u)*.24
        scratch = np.clip(-noise(410,13,u)-1.9,0,1)
        value = grain*22+fine*4+dust*12+scratch*35
        height = grain*.22-scratch*.61+.035*fine
        rough = .41+grain*.08+dust*.08+scratch*.24
        if name=='Spruce':
            # Лак темнеет по краям деки, под рукой он стёрт до древесины.
            px,py = x*44-22,y*50-25
            edge = np.hypot(px/18,py/24)
            patina = np.clip((edge-.65)*1.95-dust*.1,0,.68)
            color = color+(np.array([60,24,10])-color)*patina[...,None]
            rub = np.clip(1.38-np.hypot((px+6)/3.2,(py-4)/6)+dust*.32,0,1)
            scar = np.clip(noise(24,480,x+.17*y)-1.4,0,1)*rub
            value += 58*scar-44*rub+8*dust
            height -= scar*.83
            rough += .26*rub+.12*patina
    elif name in ('BluePaint','RedPaint','Drab','Brass'):
        chips = np.clip((noise(14)+noise(90)*.46+fine*.24-1.42)*3,0,1)
        rust = np.clip((noise(8)*.9+noise(30)*.4+fine*.13-.35)*1.5,0,1)
        color = color+(np.array([117,73,43])-color)*(rust*chips)[...,None]
        metal = .85*chips*(1-rust)
        rough = .51+.24*rust+.08*dust
        height += .17*noise(193)-chips*.7
        value += (1-rust)*chips*74
        if name=='Brass':
            metal = .87-.32*rust
            rough -= .17
    elif name in ('Beef','Fizz'):
        color = label(name)
        wear = np.clip((-dust+noise(126)*.36-1.35)*5,0,1)
        color += (np.array([145,133,109])-color)*wear[...,None]
        metal = .65*wear if name=='Beef' else .52+wear*.32
        height = fine*.053-wear*.55
        rough -= .29 if name=='Fizz' else .04
    elif name=='Salami':
        fat = np.clip((noise(27)+noise(77)*.42-.86)*5,0,1)
        color = color+(np.array([231,199,164])-color)*fat[...,None]
        height += fat*.37
        rough -= .23
    elif name=='Casing':
        value += noise(117,9)*8
        height += noise(137,15)*.27
        rough += .035
    elif name in ('Loaf','Flour'):
        holes = np.clip((-noise(149)+fine*.37-1.18)*1.8,0,1)
        height += .43*noise(67)-holes*.9
        value += noise(50)*10-holes*50+dust*11
        if name=='Loaf':
            t,a = (y-.5)*np.pi,x*2*np.pi
            px = 5*np.sign(np.cos(a))*abs(np.cos(a))**.74*np.maximum(0,np.cos(t))**.63
            py = 8.86*np.sign(np.sin(t))*abs(np.sin(t))**.74
            scores = sum(np.exp(-((py+.53*px-k+dust*.086)/.57)**2) for k in (-5.3,-1.7,1.9,5.5))
            value += scores*105*np.maximum(0,np.sin(a))
        ao -= holes*.32
        rough += .11
    dx,dy = [(np.roll(height,1,k)-np.roll(height,-1,k))*.58 for k in (1,0)]
    n = unit(np.stack([dx,-dy,np.ones_like(x)],axis=2))
    for label_name,a in [('BC',color+value[...,None]),('ORM',255*np.stack([ao,rough,metal],2)),('N',127.5*(1+n))]:
        im = Image.fromarray(np.clip(a,0,255).astype('uint8'))
        if name=='Beef':
            im = im.resize((1024,128),Image.Resampling.LANCZOS)
        im.save(OUT/f'{name}_{label_name}.png',compress_level=2)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    for name in ('Iron','Tin','Steel','Coal','Cream','Maroon'):
        for suffix in ('BC','ORM','N'):
            file = f'{name}_{suffix}.png'
            copyfile(HEARTH/file,OUT/file)
    for name in COLORS:
        bake(name)
        print(name,flush=True)
