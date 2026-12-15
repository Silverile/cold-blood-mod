"""Дворы Кордона. Точки опоры берутся с исходной визуальной поверхности в метрах UE."""
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from cordon_pilot import load_glb, read_array
from hearth_models import Model
from hearth_materials import unit
from yard_materials import OUT, clip
from house_materials import HOUSES


class Ground:
    def __init__(self):
        scene = load_glb(OUT.parents[2]/'Pilot/CBCordon/CBCordon.glb')
        parts = []
        for mesh in scene.doc['meshes']:
            for prim in mesh['primitives']:
                if '_268_terrain_terrain_escape' not in scene.doc['materials'][prim['material']]['name']:
                    continue
                p = read_array(scene,prim['attributes']['POSITION'])[:,[0,2,1]]
                f = read_array(scene,prim['indices']).reshape(-1,3)
                t = p[f]
                parts.append(t[((t[:,:,:2].max(1)>[-42,-18])&(t[:,:,:2].min(1)<[56,38])).all(1)])
        self.tri = np.vstack(parts).astype(float)
        self.field = np.array(Image.open(OUT/'Yard_ORM.png'))/255
        self.rng = np.random.default_rng(815)

    def z(self,xy):
        xy = np.atleast_2d(xy)
        height = np.full(len(xy),np.nan)
        tree = cKDTree(xy)
        a,b,c = self.tri.transpose(1,0,2)
        radius = np.linalg.norm(self.tri[:,:,:2]-a[:,None,:2],axis=2).max(1)
        for i,ix in enumerate(tree.query_ball_point(a[:,:2],radius+.0001)):
            if not ix:
                continue
            d = np.array([b[i]-a[i],c[i]-a[i]])
            uv = (xy[ix]-a[i,:2])@np.linalg.inv(d[:,:2])
            hit = (uv.min(1)>-1e-6)&(uv.sum(1)<1.000001)
            height[np.array(ix)[hit]] = a[i,2]+uv[hit]@d[:,2]
        return height

    def scatter(self,count):
        xy = self.rng.uniform([-37,-16],[52,36],(count,2))
        x,y = xy.T
        ok = np.ones(count,bool)
        for l,r,b,t in HOUSES:
            ok &= ~((x>l+.15)&(x<r-.15)&(y>b+.15)&(y<t-.15))
        # Прямые выходы, подвальные лестницы, места сидящих и навесы.
        for l,r,b,t in [(-2.33,-.25,-8,.85),(6.62,8.85,-10,.2),(-.4,6.45,-1.45,4.76),
                        (-19.6,-16.6,13,14.95),(39.8,41.25,22.7,24.78),(43.8,49,21.8,26.8),
                        (1.95,4.2,4.4,7.61),(-20.4,-18,14.8,18)]:
            ok &= ~((x>l)&(x<r)&(y>b)&(y<t))
        xy = xy[ok]
        z = self.z(xy)
        x,y = xy.T
        finite = np.isfinite(z)
        ij = ((xy+[44,19])*[2048/104,1024/56]).astype(int)
        field = self.field[ij[:,1],ij[:,0]]
        return np.column_stack([xy,z,field])[finite]


class Yard(Model):
    two_sided = ('Sedge','Wormwood','Dry','Russet','Thorn','Litter')
    def __init__(self,name):
        super().__init__(name,OUT)

    def ribbons(self,key,base,bend,up,width,tip=.018,leaf=False):
        if not len(base):
            return
        # Полоски с изгибом и зауженными концами. Нормали сглажены вдоль стебля.
        p = np.stack([base,base+.33*bend+.64*up,base+bend+up],axis=1)
        if leaf:
            p[:,1] = base+.5*bend+up
            p[:,2] = base+bend
        w = width[:,None]*np.array([.14 if leaf else 1,1 if leaf else .66,tip])[None,:,None]
        v = (p[:,:,None]+w[:,:,None]*np.array([-.5,.5])[None,None,:,None]).reshape(-1,6,3)
        f = np.array([[0,1,2],[1,3,2],[2,3,4],[3,5,4]])
        n = unit(np.cross(width[:,None],np.gradient(p,axis=1)))
        n = n.repeat(2,axis=1)
        tg = unit(width)[:,None].repeat(6,axis=1)
        uv = np.broadcast_to(np.array([[0,0],[1,0],[0,.58],[1,.58],[0,1],[1,1]]),(len(v),6,2))
        values = np.concatenate([v[:,:,[0,2,1]],n[:,:,[0,2,1]],uv,tg[:,:,[0,2,1]],-np.ones((len(v),6,1))],axis=2)
        faces = f[None,:,::-1]+(np.arange(len(v))*6)[:,None,None]
        self.data[key].append((values.reshape(-1,12),faces.reshape(-1,3)))


def sideways(angle):
    return np.stack([-np.sin(angle),np.cos(angle),np.zeros_like(angle)],1)


def weeds(g):
    m = Yard('Weeds')
    rng = g.rng
    candidates = g.scatter(102000)
    x,y,z,path,wet,patch = candidates.T
    margins = np.minimum(abs(y-4),abs(y-15.25))
    fence = clip(1-margins/2.5)*((x>11)|(x<-2))
    lush = clip(.17+.85*patch+.46*fence+.13*np.sin(1.7*x)*np.sin(.68*y))
    density = clip((.12+.55*lush**2)*(1-clip(path*1.6))*(1-clip((wet-.69)*4)))
    density *= np.where((y>5)&(y<13.2),.73,1)
    idx = np.where(rng.random(len(path))<density)[0]
    base = candidates[idx,:3].copy()
    base[:,2] -= .022
    h = rng.uniform(.14,.66,len(idx))*(.45+.84*lush[idx])*(1-.83*path[idx])
    kind = rng.choice(3,len(idx),p=[.44,.36,.2])
    for k,key in enumerate(('Sedge','Wormwood','Dry')):
        pick = kind==k
        b = base[pick].repeat(6,0)
        height = np.repeat(h[pick],6)*rng.uniform(.43,1.14,len(b))
        theta = rng.uniform(0,6.283,len(b))
        drift = sideways(theta)
        b += drift*rng.uniform(0,.105,(len(b),1))
        bend = drift*rng.uniform(.35,1.17,(len(b),1))*height[:,None]
        bend[:,0] += .35*height
        up = np.zeros_like(b)
        up[:,2] = height
        width = sideways(theta+np.pi/2)*rng.uniform(.006,.016,(len(b),1))
        m.ribbons(key,b,bend,up,width)
    # Сухие зонтики на длинных стеблях.
    pick = (h>.37)&(rng.random(len(h))<.12)
    b = base[pick]
    up = np.zeros_like(b)
    up[:,2] = h[pick]*1.48
    theta = rng.uniform(0,6.28,len(b))
    bend = sideways(theta)*.14
    m.ribbons('Thorn',b,bend,up,sideways(theta+1.57)*.012,.38)
    end = (b+bend+up).repeat(5,axis=0)
    a = rng.uniform(0,6.28,len(end))
    d = sideways(a)*rng.uniform(.035,.1,(len(end),1))
    u = np.zeros_like(end)
    u[:,2] = rng.uniform(.025,.079,len(end))
    m.ribbons('Dry',end,d,u,sideways(a+1.57)*.011,.38)
    # Мелкий ярус на обочинах. Отдельная последовательность сохраняет расположение мусора.
    low = np.random.default_rng(501)
    mask = (path<.44)&(wet<.73)&(low.random(len(x))<.24+.72*lush)
    floor = candidates[mask,:3].copy()
    floor[:,2] -= .012
    for k,key in enumerate(('Wormwood','Sedge','Dry')):
        tuft = floor[k::3].repeat(4,0)
        a = low.uniform(0,6.28,len(tuft))
        drift = sideways(a)
        tuft += drift*low.uniform(0,.071,(len(tuft),1))
        up = np.zeros_like(tuft)
        up[:,2] = low.uniform(.056,.198,len(tuft))
        lean = drift*low.uniform(.047,.19,(len(tuft),1))
        lean[:,0] += .048
        m.ribbons(key,tuft,lean,up,sideways(a+1.57)*low.uniform(.006,.014,(len(tuft),1)))
    print('low',len(floor))
    m.save()
    print('tufts',len(idx),'umbels',len(b))


def shrubs(g):
    m = Yard('Thicket')
    rng = g.rng
    pts = g.scatter(5400)
    x,y,z,path,wet,patch = pts.T
    ok = (path<.08)&(patch>.49)&(wet<.69)&((y<5.4)|(y>13.6))&((x<-.65)|(x>10.9))
    ok &= ~((x>34)&(x<46)&(y>1)&(y<9))
    ok &= ~((x<-16)&(x>-23)&(y>9)&(y<18))
    b = pts[ok,:3].copy()
    b[:,2] -= .055
    h = rng.uniform(.4,1.28,len(b))
    n = 5
    b = b.repeat(n,0)
    theta = rng.uniform(0,2*np.pi,len(b))
    w = sideways(theta+1.57)
    up = np.zeros_like(b)
    up[:,2] = np.repeat(h,n)*rng.uniform(.44,1.02,len(b))
    bend = sideways(theta)*rng.uniform(.1,.55,(len(b),1))
    for twist in (0,1.57):
        m.ribbons('Thorn',b,bend,up,sideways(theta+1.57+twist)*.022,.18)
    for sign in (-1,1):
        twig = b+bend*.33+up*.64
        d = (w*sign+.3*sideways(theta))*rng.uniform(.1,.29,(len(b),1))
        rise = up*.25
        m.ribbons('Thorn',twig,d,rise,sideways(theta)*.011,.14)
        # На части веток остались побуревшие листья.
        j = rng.random(len(b))<.32
        start = (twig[j]+d[j]+rise[j]).repeat(4,0)
        a = rng.uniform(0,6.28,len(start))
        leaf = sideways(a)*rng.uniform(.056,.146,(len(start),1))
        curl = np.zeros_like(start)
        curl[:,2] = rng.uniform(-.041,.032,len(start))
        m.ribbons('Wormwood' if sign==1 else 'Russet',start,leaf,curl,sideways(a+1.57)*.052,leaf=True)
    m.save()
    print('shrubs',len(b)//n)


def fallen(g):
    rng = g.rng
    m = Yard('Windfall')
    pts = g.scatter(105000)
    x,y,z,path,wet,patch = pts.T
    banks = np.minimum(abs(y-4),abs(y-15.31))
    density = clip(.08+.27*patch+.39*clip(1-banks)+.19*np.sin(1.37*x+.8*y))*(1-.88*path)
    b = pts[rng.random(len(pts))<density,:3].copy()
    b[:,2] += .007
    kind = rng.choice(4,len(b),p=[.42,.34,.23,.01])
    for i,mat in enumerate(('Russet','Dry','Sedge','Litter')):
        start = b[kind==i]
        a = rng.uniform(0,6.28,len(start))
        scale = rng.uniform(.049,.139,(len(start),1))*(1.55 if i==3 else 1)
        along = sideways(a)*scale
        across = sideways(a+1.57)*scale*rng.uniform(.36,.8,(len(start),1))
        curl = np.zeros_like(start)
        curl[:,2] = .12*scale[:,0]
        m.ribbons(mat,start,along,curl,across,tip=.67 if i==3 else .06,leaf=True)
    # Камни, крошка кирпича и шлак. Меньшие фрагменты встречаются и в колее.
    pts = g.scatter(45000)
    x,y,z,path,wet,patch = pts.T
    q = pts[(rng.random(len(x))<.32)&(wet<.85)]
    for j,key in enumerate(('Shale','Flint','Brick')):
        anchors = q[j::3]
        count = len(anchors)
        size = rng.uniform(.014,.089,(count,1,1))**1.05*(1-.6*anchors[:,3:4,None])
        a = rng.uniform(0,6.28,(count,1))+np.arange(5)*np.pi*.4
        ring = np.stack([np.cos(a),np.sin(a),rng.uniform(-.24,.3,(count,5))],2)
        ring *= rng.uniform(.72,1.15,(count,5,1))
        cap = np.array([.08,.12,.87])*np.ones((count,5,3))
        p = np.stack([ring,np.roll(ring,-1,axis=1),cap],2)
        p = (p*np.array([1,.73,.6])*size[:,None]+anchors[:,None,None,:3]).reshape(-1,3,3)
        n = unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        tg = unit(p[:,1]-p[:,0])
        v = np.concatenate([p[:,:,[0,2,1]],n[:,None,[0,2,1]].repeat(3,1),
                            rng.random((len(p),1,2))+np.array([[0,0],[.35,0],[.21,.4]]),
                            tg[:,None,[0,2,1]].repeat(3,1),-np.ones((len(p),3,1))],axis=2)
        m.data[key].append((v.reshape(-1,12),np.arange(len(v)*3).reshape(-1,3)[:,::-1]))
    m.save()
    print('leaves and paper',len(b),'chips',len(q))


def rotate(m,key,start,origin,yaw,pitch=0):
    c,s = np.cos(yaw),np.sin(yaw)
    a,b = np.cos(pitch),np.sin(pitch)
    r = np.array([[a,b,0],[-b,a,0],[0,0,1]])@np.array([[c,0,s],[0,1,0],[-s,0,c]])
    for v,_ in m.data[key][start:]:
        for j in (0,3,8):
            v[:,j:j+3] = v[:,j:j+3]@r
        v[:,:3] += np.array(origin)[[0,2,1]]


def timber(m,key,origin,size,yaw=0,pitch=0,bevel=.46):
    first = len(m.data[key])
    m.box(key,(0,0,0),size,bevel)
    rotate(m,key,first,origin,yaw,pitch)
    if key in ('Trim','Pine'):
        for rows,_ in m.data[key][first:]:
            rows[:,[6,7]] = rows[:,[7,6]]
            rows[:,8:11] = np.cross(rows[:,3:6],rows[:,8:11])*rows[:,11:]
            rows[:,11] *= -1


def repairs(g):
    m = Yard('Repairs')
    rng = g.rng
    # Горизонтальные участки ограды и поперечные стенки дворов. Не достраивать калитки.
    spans = [(12.88,22,4.03,1.84),(24.68,29.3,4.03,1.85),
             (19.29,23.87,15.22,1.56),(26.53,38,15.22,1.56),(43,45.21,15.22,1.54)]
    for left,right,y,top in spans:
        count = round((right-left)/.184)
        for i in range(count):
            if rng.random()<.54:
                continue
            x = left+(i+.5)*(right-left)/count
            z = top+rng.uniform(-.075,.18)
            pitch = rng.uniform(-.049,.049)
            side = 1 if y<10 else -1
            mat = 'Trim' if rng.random()<.18 else 'Pine'
            timber(m,mat,(x,y+.056*side,z-.95),(190,3.8,rng.uniform(14,18)),0,np.pi/2+pitch)
            for h in (.29,1.33):
                timber(m,'Iron',(x+(z-.95-h)*pitch,y+.079*side,h),(1.6,1.15,1.65),bevel=.25)
        for x in np.linspace(left+.03,right-.04,max(2,round((right-left)/2.3)+1)):
            timber(m,'Pine',(x,y,top-.99),(12,16,220),bevel=.98)
        for sign in (-1,1):
            timber(m,'Pine',((left+right)*.5,y+sign*.095,top-.51),((right-left)*100,4,10),0,.012)
    for x,y,z,w,angle in [(14.3,4.17,1.07,223,-.48),(20.8,4.17,.82,209,.53),
                          (27.7,15.05,.72,202,-.41),(36.62,15.05,.7,227,.46),
                          (43.98,15.07,.58,171,-.6),(-4.37,4.17,.84,210,.43),
                          (-12.7,4.17,.87,198,-.34),(36.37,4.17,1,224,.31),
                          (42.37,4.17,.87,225,-.42)]:
        timber(m,'Pine',(x,y,z),(w,4,15),0,angle)
        for end in (-1,1):
            timber(m,'Iron',(x+end*(w/200-.16)*np.cos(angle),y+.025,z+end*(w/200-.16)*np.sin(angle)),(2,1.4,2),bevel=.31)
    # Сваленные доски и остатки кладки остаются сбоку от основных маршрутов.
    piles = [(-3.23,4.94),(11.81,1.4),(16.31,4.79),(27.01,4.84),(32.64,14.61),
             (44.62,16.3),(41.1,26.8),(-22.2,12.19),(-16.65,14.55),(-11.98,5.25),
             (36.53,2.52),(8.03,13.93),(21.72,16.22),(-20.32,1.89)]
    for i,(x,y) in enumerate(piles):
        xy = [x,y]+rng.normal(0,[.48,.29],(23,2))
        for (u,v),z in zip(xy,g.z(xy)):
            if np.isfinite(z):
                mat = 'Brick' if rng.random()>.43 else 'Flint'
                timber(m,mat,(u,v,z+.013),rng.uniform([9,7,5],[25,13,10]),rng.uniform(-2,2),rng.uniform(-.3,.3),1.3)
        for j in range(3 if i%3 else 1):
            rot = rng.uniform(-.44,.44)
            length = rng.uniform(.72,1.82)
            u,v = x+rng.uniform(-.3,.3),y+rng.uniform(-.28,.28)
            delta = np.array([np.cos(rot),np.sin(rot)])*length*.5
            z1,z2 = g.z([[u,v]-delta,[u,v]+delta])
            if np.isfinite(z1+z2):
                timber(m,'Pine' if j!=1 else 'Trim',(u,v,(z1+z2)/2+.05+j*.029),
                       (length*100,12.5,3.9),rot,np.arctan2(z2-z1,length))
    # Пустые банки у старых мест отдыха.
    cans = [(1.3,1.61),(1.05,1.76),(5.89,.54),(5.55,.37),(-17.05,13.64),
            (40.68,23.83),(17.12,4.64),(-3.6,5),(21.18,4.75),(35.36,2.21)]
    for i,((x,y),z) in enumerate(zip(cans,g.z(cans))):
        if not np.isfinite(z):
            continue
        key = ('Iron','RedPaint','Drab')[i%3]
        start = len(m.data[key])
        m.lathe(key,[(0,0),(4.5,0),(4.6,.38),(4.42,.55),(4.42,10.5),(4.6,10.68),
                     (4.6,11.1),(4.1,11.1),(4.08,.5),(0,.5)],seg=20)
        rotate(m,key,start,(x,y,z+(.041 if i%2 else -.005)),rng.uniform(0,6.28),i%2*np.pi/2)
    m.save()


if __name__=='__main__':
    ground = Ground()
    weeds(ground)
    shrubs(ground)
    fallen(ground)
    repairs(ground)
