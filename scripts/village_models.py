"""Детали двух фасадов и берёзы. Координаты в метрах относительно старта CBCordon."""
from collections import defaultdict
import numpy as np
from coc_maps import Scene
from village_pbr import OUT

rng = np.random.default_rng(413)
uniform = rng.uniform
scene = Scene()
faces = defaultdict(list)
materials = {}
vec = lambda *args: np.array(args, dtype=float)
up = vec(0,1,0)


def quad(key,a,b,c,d,uv=(0,0,1,1)):
    x,y,u,v = uv
    faces[key].extend([(*a,x,y),(*b,u,y),(*c,u,v),(*a,x,y),(*c,u,v),(*d,x,v)])


def unit(d):
    return d/np.linalg.norm(d)


def beam(key,a,b,w,h=None,sides=4,end=None):
    a,b = np.array(a),np.array(b)
    length = np.linalg.norm(b-a)
    n = (b-a)/length
    t = unit(np.cross(n, up if abs(n[1])<.98 else vec(0,0,1)))
    s = np.cross(n,t)
    if sides == 4:
        rim = [t*i*w*.5+s*j*(h or w)*.5 for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    else:
        rim = [(t*np.cos(r)+s*np.sin(r))*w*.5 for r in np.arange(sides)*2*np.pi/sides]
    ratio = 1 if end is None else end/w
    offset = uniform(0,1)
    for k,j in enumerate(rim):
        l = rim[(k+1)%sides]
        u = np.linalg.norm(l-j)
        quad(key,a+j,a+l,b+l*ratio,b+j*ratio,(offset,0,offset+u,length*.62))
        offset+=u
    for j in range(1,sides-1):
        for p,scale,order in [(a,1,[0,j+1,j]),(b,ratio,[0,j,j+1])]:
            for k in order:
                r = rim[k]*scale
                faces[key].append((*(p+r),r@t,r@s))


def write_mesh(name):
    parts = []
    colors = dict(Amber=[.29,.135,.034],Ochre=[.21,.102,.033],Olive=[.115,.11,.041],
                  Dark=[.014,.011,.009])
    for key,data in faces.items():
        if key not in materials:
            pbr = dict(baseColorFactor=colors.get(key,[.25,.25,.25])+[1],metallicFactor=0,roughnessFactor=.8)
            materials[key] = scene.add('materials',dict(name='VDetail'+key,doubleSided=True,pbrMetallicRoughness=pbr))
        vertices = np.asarray(data)
        assert np.isfinite(vertices).all() and len(vertices)%3 == 0
        parts.append(dict(attributes=dict(POSITION=scene.attr(vertices[:,:3],True),
                                          TEXCOORD_0=scene.attr(vertices[:,3:])),
                          indices=scene.attr(np.arange(len(vertices))),material=materials[key]))
    print(name,sum(len(data)//3 for data in faces.values()))
    scene.node(scene.add('meshes',dict(name=name,primitives=parts)),name)
    faces.clear()


def frame(x,z,w,bottom,top,sections,shutters=False):
    a,b=x-w/2,x+w/2
    for y in [bottom,top]:
        beam('Sill',(a-.095,y,z),(b+.095,y,z),.14,.085)
    beam('Oak',(a-.15,bottom-.07,z-.04),(b+.15,bottom-.07,z-.04),.26,.075)
    beam('Oxide',(a-.15,top+.085,z-.04),(b+.15,top+.085,z-.04),.26,.033)
    for u in np.linspace(a,b,sections+1):
        beam('Sill',(u,bottom,z),(u,top,z),.075,.095)
    y=top-(top-bottom)*.29
    beam('Sill',(a,y,z),(b,y,z),.085,.045)
    if shutters:
        for edge, sign in ((a,-1),(b,1)):
            for k in range(4):
                u=edge+sign*(.134+k*.148)
                beam('Sill' if k!=2 else 'Oak',(u,bottom,z+.02),(u,top+uniform(-.04,.02),z+.02),.142,.05)
            for y in [bottom+.17,top-.17]:
                beam('Oxide',(edge,y,z-.03),(edge+.64*sign,y,z-.03),.025,.052)


def brick_house():
    frame(-10.4,18.31,3.10,.96,2.32,5)
    frame(-7.05,18.3,.96,1.71,2.27,2,True)
    # Объёмный фронтон и планки по нижнему краю шифера.
    for i in range(-19,20):
        x=-9.11+i*.173
        h=5.72-abs(i*.173)*.836
        beam('Oak',(x,2.88,18.59),(x,h,18.59),.168,.082)
    for side in (-1,1):
        beam('Oak',(-9.11,5.84,18.43),(-9.11+side*3.86,2.69,18.43),.22,.16)
        beam('Oxide',(-9.11,5.95,18.38),(-9.11+side*3.88,2.78,18.38),.24,.043)
        for k in range(51):
            # Волнистый лист с профилем, параллельным направлению стока.
            def point(q, distance):
                return (-9.11+side*distance,5.98-distance*.821+.029*np.cos(q*np.pi*.5),18.44+q*.044)
            for t in range(4):
                r=4*k+t
                quad('Slate',point(r,0),point(r+1,0),point(r+1,3.85),point(r,3.85),
                     (r*.032,0,(r+1)*.032,2.8))
    beam('Oxide',(-9.11,5.995,18.36),(-9.11,5.995,27.44),.17,sides=12)
    # Чердачная решётка.
    beam('Dark',(-9.11,3.76,18.52),(-9.11,4.52,18.52),.92,.055)
    for i in range(8):
        y=3.79+i*.097
        beam('Sill',(-9.59,y,18.45),(-8.63,y,18.45),.09,.049)
    for x in (-9.6,-8.62):
        beam('Oak',(x,3.73,18.43),(x,4.56,18.43),.075)
    # Водостоки вдоль карнизов.
    for x in (-12.99,-5.24):
        beam('Oxide',(x,2.68,18.42),(x,2.67,27.45),.155,sides=12)
        d=x+(.38 if x<-9 else -.38)
        beam('Oxide',(x,2.68,18.45),(d,2.39,18.27),.11,sides=12)
        beam('Oxide',(d,2.39,18.27),(d,-.14,18.27),.11,sides=12)
        for y in (.22,1.37,2.25):
            beam('Oxide',(d,y,18.27),(d,y+.055,18.27),.14,sides=12)
    write_mesh('CBGable')


def ruin():
    frame(6.854,17.64,1.69,.86,2.39,3,True)
    # Частично уцелевшие доски и рваная кромка покрытия.
    for x in (4.28,5.32,11.21,12.37):
        beam('Oak',(x,3.38,18.16),(x,6.98,22.30),.165,.18)
        beam('Oak',(x,6.98,22.30),(x,3.26,26.50),.15,.16)
        beam('Oak',(x,3.12,18.20),(x,3.42,18.20),.19)
    beam('Oak',(4.16,6.94,22.30),(12.47,6.94,22.30),.17,.16)
    beam('Oak',(3.92,3.32,18.2),(13.1,3.32,18.2),.2,.22)
    for j in range(11):
        z=18.23+j*.369
        y=3.52+(z-18.23)*.873
        for start,end in [(3.92,uniform(5.43,6.12)),(uniform(9.8,11.05),12.8)]:
            beam('Oak',(start,y,z),(end,y+uniform(-.08,.04),z),.19,.06)
    for x in [4.08,4.86,10.96,11.74]:
        length=uniform(1.3,3.72)
        for t in range(20):
            def sheet(i,h):
                return x+.039*i,3.64+.87*h+.026*np.cos(i*1.57),18.17+h
            quad('Oxide',sheet(t,0),sheet(t+1,0),sheet(t+1,length+.06*((t+1)%2)),
                 sheet(t,length+.06*(t%2)),(t*.03,0,(t+1)*.03,1.7))
    beam('Oak',(4.8,2.96,17.74),(10.46,2.96,17.74),.17,.12)
    for x in (4.94,5.46,8.35,8.98,9.52):
        beam('Oak',(x,3,17.72),(x,3.54,18.25),.11)
    beam('Oxide',(8.35,2.88,17.54),(10.42,2.83,17.54),.12,sides=10)
    beam('Oxide',(10.42,2.83,17.54),(10.34,.41,17.54),.103,sides=10)
    write_mesh('CBRuin')


def foliage(start, direction, length, radius, depth):
    end=start+direction*length
    beam('Bark' if depth<2 else 'Birch',start,end,radius,sides=5,end=radius*.48)
    if depth:
        for i in range(3):
            phi=2.094*i+uniform(-.65,.65)
            axis = vec(np.cos(phi),uniform(-.55,.6),np.sin(phi))
            v=unit(direction+axis*.92+up*(.21 if depth>1 else -.56))
            foliage(start+direction*length*uniform(.49,.99),v,length*uniform(.45,.81),radius*.54,depth-1)
    else:
        color=rng.choice(['Ochre','Olive','Amber'])
        for i in range(10):
            phi=i*2.39
            a=start+direction*length*uniform(.12,1.)
            axis=vec(np.cos(phi),uniform(-1.3,.15),np.sin(phi))
            d=axis*uniform(.065,.124)
            w=vec(-axis[2],uniform(-.65,.65),axis[0])*uniform(.018,.039)
            base=a+d*.18
            mid=a+d*.48
            tip=a+d-up*.019
            center=mid+up*.004
            quad(color,a,base+w*.73,mid+w,center)
            quad(color,a,center,mid-w,base-w*.73)
            quad(color,center,mid+w,tip,mid-w)


def birch(index,x,y,z,height,tilt):
    p=vec(x,y-.22,z)
    for k in range(11):
        q=p+vec(tilt+uniform(-.085,.085),height/11,uniform(-.09,.09))
        width=height*.033*(1-k/11)
        beam('Birch',p,q,width,sides=10,end=width*(10.3-k)/(11-k))
        if k>=3:
            for j in range(2):
                theta=2.4*k+j*3.1+uniform(-.5,.5)
                d=unit(vec(np.cos(theta),.44+.093*k,np.sin(theta)))
                foliage(p+(q-p)*(.21+.53*j),d,height*.152*(1-k/19),width*.35,3)
        p=q
    write_mesh('CBTree'+str(index))


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    brick_house()
    ruin()
    for i,base in enumerate([(2.63,-.57,16.91,8.35,.055),(-4.3,-.64,17.1,9.3,-.086),
                             (-3.3,-.46,23.5,6.1,.089),(1.2,-.55,32.4,11.3,.1),
                             (-2.2,-.45,33.5,9.55,-.03)]):
        birch(i,*base)
    scene.save(OUT/'CBDetails.glb')
