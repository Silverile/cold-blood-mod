"""Бесшовные материалы домов. Линейные ORM и касательные нормали glTF."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from hearth_materials import unit

OUT = Path(r'F:\ColdBlood\Assets\Remaster\Cordon\House')
HOUSES = [(-34.2,-21.6,8.8,22.2),(-16.4,-4.7,17,33),(3,16,16,29),
          (27.7,41,18.7,30),(-17,-2.8,-12,1.7),(10.7,26.8,-11.5,2.1),(31.6,48.5,-12,2.3)]
# Привязка к исходным слотам. Все указанные материалы имеют нормали в ArtCordon.
GROUPS = {
    'Lime': [77,141,143,148,200],
    'Paper': [119,142,184],
    'Boards': [59,60,221],
    'Pine': [20,21,61,149,201],
    'Trim': [67,90,134,147],
    'Slate': [130],
    'Masonry': [127,128,129,135]
}


def bake(key):
    rng = np.random.default_rng(sum(map(ord,key))+114)
    size = 1024
    y,x = np.indices((size,size),dtype='f')/size
    def noise(w,h=None,u=x,v=y):
        h = h or w
        return map_coordinates(rng.standard_normal((h,w),dtype='f'),[v*h,u*w],mode='grid-wrap')
    def clamp(v):
        return np.clip(v,0,1)
    def mix(a,b,w):
        return a+(np.array(b)-a)*clamp(w)[...,None]
    fine = rng.standard_normal(x.shape,dtype='f')
    dust = noise(6)*.52+noise(17)*.32+noise(44)*.19+noise(113)*.14+fine*.084
    rough = .82+dust*.07
    ao = .98+np.minimum(dust,0)*.09
    strength = .52
    def brick():
        v = (y+.0013*noise(32))*26
        u = (x+.0012*noise(33))*14+.5*(np.floor(v)%2)
        gr = np.minimum(np.abs(u-np.round(u))*2,np.abs(v-np.round(v)))
        joint = clamp((.085-gr+dust*.018)*26)
        colors = rng.normal(0,20,(26,14))[np.int32(v%26),np.int32(u%14)]
        c = np.array([139,85,62])+(colors+dust*24+fine*8)[...,None]
        return mix(c,[108,103,88],joint*.86),joint
    if key in ('Lime','Paper','Masonry'):
        stone,joint = brick()
        scar = noise(4)*.64+noise(9)*.39+noise(28)*.27+noise(87)*.14+noise(231)*.074+fine*.039
        stains = noise(44,4)*.32+noise(131,9)*.17+noise(8)*.55
        hair = abs(noise(6)+.14*noise(25)+.025*noise(92)+.009*fine)
        cracks = clamp((.028-hair)*51)*clamp((dust+.47)*1.75)
        plaster = np.array([176,169,149])+(dust*22+stains*14+fine*9)[...,None]
        plaster = mix(plaster,[106,91,74],clamp((scar-.44)*9)*.78)
        raw = clamp((scar-1.11)*14)
        if key=='Masonry':
            rgb = stone
            height = -joint*1.6+noise(93)*.27+fine*.16
            ao -= joint*.32
        else:
            rgb = mix(plaster,stone,raw)
            height = -clamp((scar-.44)*8)*1.4-raw*(1.9+joint*1.42)+noise(145)*.16+fine*.12
            ao -= clamp(1-abs(scar-1.12)*11)*.4
            if key=='Paper':
                # R хранит маску утраченного слоя в отдельной карте.
                height = .6*height+clamp((scar-.64)*11)*.82
            rgb -= (cracks*83)[...,None]
            height -= cracks*1.3
            ao -= cracks*.38
        mildew = clamp((-dust-stains*.55-.49)*1.24)
        rgb = mix(rgb,[53,61,45],mildew*.49)
        mask = clamp((scar-.62)*9) if key=='Paper' else mildew
    elif key=='Slate':
        # Разбивка на старые листы, разводы по скату и лишайник.
        u,v = x*4,y*3
        joint = clamp((.022-np.minimum(u%1,1-u%1))*65)+clamp((.033-v%1)*44)
        moss = clamp((dust+noise(14)*.38-.63)*2)
        salt = clamp((noise(74)+dust-1.57)*4)
        rgb = np.array([92,94,91])+(dust*18+noise(91,5)*11+fine*7-joint*46)[...,None]
        rgb = mix(rgb,[69,73,43],moss*.71)+salt[...,None]*21
        height = -joint*1.8+moss*.51+salt*.23+fine*.14
        ao -= joint*.35
        mask = moss
    else:
        floor = key=='Boards'
        count = 6 if floor else 8
        u = x+.0014*noise(9,4)+.00031*noise(52)
        index = np.floor(u*count).astype(int)%count
        v = y+rng.random(count)[index]
        local = (u*count)%1
        groove = np.minimum(local,1-local)
        warp = u+.004*noise(7,3)+.001*noise(33,8)
        knots = x*0
        for i in range(count):
            dx = local-rng.uniform(.25,.75)
            dy = (y-rng.random()+.5)%1-.5
            r = np.hypot(dx,dy*4)
            weight = np.exp(-r**2*9)*(index==i)
            warp += .019*weight*np.sin(dx*9)
            knots += weight*clamp((.22-r)*8)
        grain = noise(123,5,warp)*.49+noise(316,15,warp)*.33+noise(700,73,warp)*.24
        grain += .23*np.sin(2*np.pi*(warp*90+.3*noise(28,3)))
        cracks = clamp((-noise(338,10,warp)+dust*.45-1.55)*1.8)
        gap = clamp((.019-groove)*70) if floor else 0
        bevel = clamp((.064-groove)*21) if floor else 0
        base = [113,85,65] if floor else [103,84,66]
        rgb = np.array(base)+(grain*27+dust*14+fine*4-cracks*46-knots*39+
                             rng.normal(0,9,count)[index])[...,None]
        paint = clamp((dust*.66+grain*.36+noise(24)*.27+(.29 if key=='Trim' else -.54))*5)
        if floor:
            paint *= .43
        rgb = mix(rgb,[98,123,111] if key=='Trim' else [144,137,118],paint*.87)
        rgb += (fine*5+dust*11)[...,None]
        height = grain*.36-cracks*.89+paint*.66+fine*.09-gap*2.7-bevel*.7
        rough -= paint*.16
        ao -= cracks*.23+gap*.68+bevel*.14
        if floor:
            nail = np.hypot(abs(local-.5)-.285,((y+.25)% .5-.25)*6)
            dot = clamp((.038-nail)*65)
            rgb = mix(rgb,[65,45,33],clamp((.09-nail)*16))
            rgb = mix(rgb,[39,37,35],dot)
            height -= dot*.76
            rgb *= (1-.73*gap-.14*bevel)[...,None]
        mask = paint
    height = gaussian_filter(height,.5,mode='wrap')
    dx,dy = [(np.roll(height,1,k)-np.roll(height,-1,k))*strength for k in (1,0)]
    normal = unit(np.stack([dx,-dy,np.ones_like(x)],2))
    for label,a in [('BC',rgb),('ORM',255*np.stack([ao,rough,x*0],2)),('N',127.5*(1+normal))]:
        Image.fromarray(np.clip(a,0,255).astype('uint8')).save(OUT/f'{key}_{label}.png',compress_level=2)
    if key=='Paper':
        Image.fromarray((mask*255).astype('uint8')).save(OUT/'Paper_loss.png')


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    for k in GROUPS:
        bake(k)
        print(k,flush=True)
