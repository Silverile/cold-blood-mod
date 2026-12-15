"""Карта вытоптанных участков и поверхности дворов. Метры UE по горизонтали."""
from pathlib import Path
from shutil import copyfile
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from hearth_materials import unit

OUT = Path(r'F:\ColdBlood\Assets\Remaster\Cordon\Yard')
# Полуширина следа, узлы от улицы до калитки или порога.
ROUTES = [
    (.94,[(-39,12),(-27,11),(-21,10),(-13,9.3),(-7,9.6),(1,9.1),(8,9.6),(18,9.2),
          (27,9.1),(36,9.6),(43,10.6),(49,13.8),(56,16.3)]),
    (.83,[(3,9.3),(3.2,5.6),(3.3,3.8),(2.3,2.1),(.1,1.3),(-1.3,.3),(-1.36,-4.5)]),
    (.62,[(4,4.7),(6.4,2.8),(7.7,.3),(7.68,-7.2)]),
    (.53,[(-4,9.5),(-1.3,6.1),(-.9,3.5),(-1.36,0)]),
    (.63,[(6,8.9),(8.2,5.6),(8.1,1)]),
    (.75,[(-19,10),(-20,13.8),(-22,16.2),(-24,17.2)]),
    (.54,[(-16.5,10),(-14,13),(-13.6,16),(-12.4,20.7)]),
    (.61,[(-6.3,9),(-9.45,3.9),(-9.3,1.8),(-8.1,.9)]),
    (.51,[(-1,9),(.6,15.4),(1.6,19),(4,21)]),
    (.48,[(23,9),(23.4,4.1),(23.2,2.5),(24.5,.4),(24.4,-1.7)]),
    (.51,[(14.8,9.4),(11.6,4.1),(12,2.4),(14.3,1)]),
    (.54,[(28,9.4),(25.3,14.9),(25.6,19),(28.4,22.4)]),
    (.57,[(37,9.6),(39.5,4.1),(39.9,.45)]),
    (.68,[(40,10),(41.8,15.4),(42.5,20.5),(42.1,24.3),(42.7,30.2),(48,35)]),
    (.38,[(39.9,2.6),(34.5,2.3),(31.6,.5),(31,-5),(31.5,-11)]),
    (.45,[(-13,9.4),(-16,7.2),(-19.1,6.9),(-22.8,7.6)]),
]


def clip(x):
    return np.clip(x,0,1)


def noise(rng,x,y,w,h=None):
    h = h or w
    return map_coordinates(rng.standard_normal((h,w),dtype='f'),[y*h,x*w],mode='grid-wrap')


def save(name,array):
    Image.fromarray(np.uint8(np.clip(array,0,255))).save(OUT/(name+'.png'),compress_level=2)


def route_map():
    rng = np.random.default_rng(974)
    v,u = (np.indices((1024,2048),dtype='f')+.5)/np.array([1024,2048],'f')[:,None,None]
    x,y = u*104-44,v*56-19
    def n(w):
        return noise(rng,u,v,w,w//2)
    broad = n(29)*.56+n(83)*.3+n(245)*.17+n(603)*.09
    edge = n(74)*.42+n(166)*.28+n(435)*.22+n(911)*.16
    X,Y = x+.185*broad,y+.15*n(54)+.08*edge
    wear = np.zeros_like(u)
    for i,(width,points) in enumerate(ROUTES):
        dist = np.full_like(u,100.)
        for (a,b),(c,d) in zip(points,points[1:]):
            # Оцениваем расстояние только в окрестности отрезка.
            region = np.s_[max(0,int((min(b,d)+15)*1024/56)):int((max(b,d)+23)*1024/56),
                           max(0,int((min(a,c)+40)*2048/104)):int((max(a,c)+48)*2048/104)]
            dx,dy = X[region]-a,Y[region]-b
            t = clip((dx*(c-a)+dy*(d-b))/((c-a)**2+(d-b)**2))
            dist[region] = np.minimum(dist[region],np.hypot(dx-t*(c-a),dy-t*(d-b)))
        if not i:
            rut = clip(1.34-np.abs(dist-.84)*3.35+.24*edge)
            wear = clip((1.85-dist)*1.45+.22*edge)*(.54+.46*rut)
        else:
            wear = np.maximum(wear,clip(1.8-dist/width*1.35+edge*.23))
    camp = clip((3.75-np.hypot((X-3.18)*.9,Y-2.43))*1.6+.21*edge)
    wear = np.maximum(wear,camp)
    # Вода собирается отдельными пятнами в колее и у выходов.
    wet = .18+.29*broad+.17*edge+.23*rut+.09*wear
    for px,py,rx,ry in [(1.7,6.2,.84,.38),(5.85,3.94,.37,.77),(17,8.5,2.4,.43),
                       (36,9,1.5,.47),(-18.9,11.4,.56,1.22),(43.2,22.3,.65,1.53),
                       (38.7,5.1,.78,.42),(-6.6,10.1,1.83,.43),(27,10.1,1.6,.32)]:
        wet = np.maximum(wet,1.48-.76*np.hypot((X-px)/rx,(Y-py)/ry)+.15*edge)
    rough = clip(.48+broad*.48+edge*.19)
    save('Yard_ORM',255*np.stack([wear,clip(wet),rough],2))


def bake():
    rng = np.random.default_rng(215)
    for key,color in [('Soil',[101,79,61]),('Turf',[83,79,53]),('Shale',[110,103,91]),
                      ('Brick',[128,70,44]),('Flint',[98,95,88]),('Litter',[167,151,121])]:
        size = 1024 if key in ('Soil','Turf') else 256
        y,x = np.indices((size,size),dtype='f')/size
        n = lambda w: noise(rng,x,y,w)
        fine = rng.standard_normal(x.shape,dtype='f')
        dust = .46*n(8)+.32*n(19)+.2*n(53)+.17*n(137)+.12*fine
        grain = n(230)
        pebbles = clip((n(115)+grain*.23-1.34)*2.8)
        height = dust*.82+grain*.16+fine*.12+pebbles*.7
        col = color+(dust*28+fine*8+grain*7+pebbles*43)[...,None]
        if key=='Turf':
            col += np.stack([dust*8,dust*12,dust*2],2)
        ao = .96+np.minimum(dust,0)*.16
        rough = .82+.09*dust-.08*pebbles
        dx,dy = [(np.roll(height,1,k)-np.roll(height,-1,k))*.63 for k in (1,0)]
        save(key+'_BC',col)
        save(key+'_N',127.5*(1+unit(np.stack([dx,-dy,np.ones_like(x)],2))))
        save(key+'_ORM',255*np.stack([ao,rough,x*0],2))
    for mat,base in [('Sedge',[130,115,70]),('Wormwood',[83,94,58]),('Dry',[165,130,80]),
                     ('Russet',[131,75,37]),('Thorn',[78,60,45])]:
        y,x = np.indices((128,128),dtype='f')/128
        val = (.42+.71*y)*(.78+.36*x)+.07*noise(rng,x,y,43,4)
        val += .19*np.exp(-((x-.5)*24)**2)
        save(mat+'_BC',np.array(base)*val[...,None])
        save(mat+'_N',np.stack([127+36*np.sin(x*6.28),127+x*0,250+x*0],2))
        save(mat+'_ORM',np.stack([175+y*75,231+x*0,x*0],2))
    for group,key in [('House','Pine'),('House','Trim'),('Hearth','Iron'),('Hearth','Tin'),
                      ('Kit','Drab'),('Kit','RedPaint')]:
        for suffix in ('N','BC','ORM'):
            file = key+'_'+suffix+'.png'
            copyfile(OUT.parent/group/file,OUT/file)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    route_map()
    bake()
