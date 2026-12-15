"""Бесшовные материалы деревни. glTF, нормали +Y, ORM в линейном пространстве."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

OUT = Path(r'F:\ColdBlood\Assets\Remaster\Cordon\Hearth')
WOOD = ('Oak','Sage','Chestnut','Crate')
CLOTH = ('Tick','Blue','Cord')
METALS = {'Iron':(80,73,65),'Tin':(163,159,148),'Steel':(188,189,176),
          'Lip':(38,59,68),'Cream':(223,208,169),'Teal':(66,119,116),
          'Maroon':(123,53,37),'Coal':(40,34,28),'Glass':(115,155,132)}


def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)


def bake(name):
    size = 1024 if name in WOOD+CLOTH or name in ('Cream','Teal','Tin') else 512
    rng = np.random.default_rng(413+sum(map(ord,name)))
    y,x = np.indices((size,size),dtype='f')/size
    def noise(w,h=None,v=y):
        h = h or w
        return map_coordinates(rng.standard_normal((h,w),dtype='f'),[v*h,x*w],mode='grid-wrap')
    def mix(a,b,t):
        return a+(b-np.asarray(a))*np.clip(t,0,1)[...,None]
    fine = rng.standard_normal(x.shape,dtype='f')
    dust = noise(6)*.53+noise(17)*.32+noise(45)*.19+noise(120)*.14+fine*.09
    metal = x*0
    ao = .98+np.minimum(dust,0)*.09
    if name in WOOD:
        warp = y+.009*noise(4)+.003*noise(12)+.0009*noise(24)
        for cx,cy in ((.37,.61),(.81,.17)):
            r = np.hypot((x-cx)*.6,y-cy)
            warp += .025*np.exp(-r*r*2000)*np.sin((y-cy)*59)
        grain = noise(5,105,warp)*.55+noise(24,375,warp)*.47+noise(68,740,warp)*.25
        grain += .22*np.sin(2*np.pi*(warp*67+.34*noise(6,23,warp)))
        crack = np.clip((-noise(9,345,warp)+dust*.45-1.64)*1.6,0,1)
        col = {'Oak':[142,106,76],'Chestnut':[106,66,46],
               'Sage':[146,114,80],'Crate':[130,110,86]}[name]
        rgb = col+(dust*22+grain*21+fine*5-crack*52)[...,None]
        paint = np.clip((dust*.64+grain*.36+noise(50)*.18+
                         {'Sage':.62,'Oak':-.67,'Chestnut':-1.28,'Crate':-1.46}[name])*6,0,1)
        rgb = mix(rgb,[86,105,94] if name=='Sage' else [171,156,129],paint*.87)
        grime = np.clip(-dust+noise(17,21)*.28-.29,0,1)
        rgb += (fine*5+dust*12-grime*32)[...,None]
        if name in ('Sage','Chestnut'):
            rgb *= .84
        height = grain*.36-crack*.85+paint*.66+fine*.075
        rough = .74-.19*paint+.055*grain+.07*dust
        ao -= crack*.32
    elif name in CLOTH:
        w = y+noise(6)*.002+noise(24)*.0004
        weave = np.sin(2*np.pi*x*350)*np.sin(2*np.pi*y*274)
        bands = np.abs((w*12+.5)%1-.5)
        stripe = (bands<.115)*.86+((bands>.172)&(bands<.212))*.73
        if name=='Cord':
            stripe *= 0
        base = [172,153,119] if name!='Blue' else [149,151,134]
        rgb = mix(base,[78,81,69] if name=='Tick' else [51,69,77],stripe)
        stain = np.clip((-dust-.32)*1.2,0,1)
        rgb = mix(rgb,[87,58,39],stain*.56)
        rgb += (dust*19+fine*7+weave*12+noise(11,410)*4)[...,None]
        height = .24*weave+.18*fine+.23*dust+.12*noise(21,420)
        if name!='Cord':
            # Ткань вытерта в середине, вокруг утяжек осталась грязь.
            px,py = (x-(x>.5))*204,(y-(y>.5))*93
            tuft = np.hypot((px+16)%32-16,(py+15)%30-15)
            rgb -= (np.exp(-tuft**2/13)*48)[...,None]
            sx,sy = (-59,21) if name=='Tick' else (47,-22)
            spill = np.hypot((px+sx)*.68,py+sy)+dust*2.7
            rgb = mix(rgb,[75,49,26],np.clip((17-spill)*.045,0,.4)+.19*np.exp(-((spill-15)/1.3)**2))
            # Заплата с неровным краем, мелкими стежками и встречным плетением.
            a,b = px-sx,py-sy
            u,v = a+.16*b,b-.16*a
            edge = np.maximum(abs(u)-10,abs(v)-6)+.19*noise(76)
            dash = np.where(abs(u)-10>abs(v)-6,v,u)
            stitch = (abs(edge+.93)<.23)&((dash%1.65)<1.02)
            patch = [101,91,67] if name=='Tick' else [76,83,81]
            rgb = mix(rgb,patch+(dust*22+fine*8+weave*15)[...,None],(edge<0).astype(float))
            rgb[stitch] = [197,176,139]
            height += (edge<0)*1.6+stitch*.68
        rough = .91+.04*dust
    else:
        enamel = name in ('Teal','Maroon','Cream','Lip')
        polished = name in ('Steel','Glass','Coal')
        lines = noise(9,402)
        pits = np.clip((noise(51)*.36+fine*.16-dust-1.26)*7,0,1)
        if polished:
            pits *= .05
        patina = np.clip(-dust-.2,0,1)
        rgb = METALS[name]+(dust*(15 if not polished else 7)+lines*3+fine*3)[...,None]
        rgb = mix(rgb,[98,60,37],patina*(.16 if enamel or polished else .44))
        rgb = mix(rgb,[63,44,32],pits)
        rough = (.29 if enamel else .21 if polished else .49)+.095*dust+.05*lines+pits*.4
        metal = (pits*.48 if enamel else metal if name in ('Glass','Coal') else .94-.5*pits-.24*patina)
        height = .075*dust+.04*fine+.055*lines-pits*.7
        ao -= pits*.25
    dx,dy = [(np.roll(height,1,k)-np.roll(height,-1,k))*.55 for k in (1,0)]
    n = unit(np.stack([dx,-dy,np.ones_like(x)],axis=2))
    for label,a in [('BC',rgb),('ORM',255*np.stack([ao,rough,metal],2)),('N',127.5*(1+n))]:
        Image.fromarray(np.clip(a,0,255).astype('uint8')).save(OUT/f'{name}_{label}.png',compress_level=2)


if __name__ == '__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for name in (*WOOD,*CLOTH,*METALS):
        bake(name)
        print(name,flush=True)
