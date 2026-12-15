"""Ветви привязаны к коре деревьев исходной сцены. Координаты в метрах UE."""
import numpy as np
from PIL import Image
from yard_models import Ground, Yard, sideways, load_glb, read_array, unit
from yard_materials import OUT as PREVIOUS, noise, clip

OUT = PREVIOUS.parent/'Wind'


def save(key, data):
    Image.fromarray(np.uint8(np.clip(data,0,255))).save(OUT/(key+'.png'))


def maps():
    rng = np.random.default_rng(692)
    y,x = np.indices((1024,1024),dtype='f')/1024
    def n(w,h):
        return noise(rng,x,y,w,h)
    grain = n(360,108)
    x += .017*n(6,5)+.004*n(31,13)
    ridges = n(61,10)+.47*n(127,26)
    fissure = clip((abs(ridges)-.76)*2)
    height = .7*ridges-.74*fissure+.36*grain+.21*n(600,280)
    dx,dy = [np.roll(height,1,k)-np.roll(height,-1,k) for k in (1,0)]
    value = 1+.17*grain-.37*fissure+.13*n(12,6)
    lichen = clip((n(9,8)+.53*n(41,35)+.21*grain-1.18)*1.6)
    save('Rind_BC',value[...,None]*[108,94,83]+lichen[...,None]*[29,42,18])
    save('Rind_N',127.5*(1+unit(np.stack([dx,-dy,np.ones_like(x)],2))))
    y,x = np.indices((128,128),dtype='f')/128
    vein = np.exp(-abs(x-.5)*68)+.6*clip(1-abs(((y-abs(x-.5)*.51)*7)%1-.5)*15)
    for k,color in [('Ash',[138,133,77]),('Umber',[154,100,49]),('Willow',[91,109,66]),('Twig',[92,74,57])]:
        v = .66+.43*y+.08*n(17,21)+.16*vein
        save(k+'_BC',v[...,None]*color)
        save(k+'_N',np.stack([127+62*np.sin(x*6.28),127+9*vein,240+0*x],2))
        save(k+'_ORM',np.stack([188+60*y,216+10*vein,x*0],2))
    # Высота грунта кодируется в диапазоне от -8 до 8 м.
    y,x = np.indices((256,512),dtype='f')
    z = Ground().z(np.stack([(x+.5)/512*96-41,(y+.5)/256*52-16],2).reshape(-1,2))
    plane = np.nan_to_num(z.reshape(256,512))
    save('Ground_ORM',np.repeat(((plane+8)*255/16)[:,:,None],3,2))


def shoots():
    scene = load_glb(OUT.parents[2]/'Pilot/CBCordon/CBCordon.glb')
    rng = np.random.default_rng(483)
    for name,key in [('Crown','279_trees_trees_bark_a_02'),('Briar','282_trees_trees_bark_a_01')]:
        parts = []
        for mesh in scene.doc['meshes']:
            for p in mesh['primitives']:
                if key not in scene.doc['materials'][p['material']]['name']:
                    continue
                xyz = read_array(scene,p['attributes']['POSITION'])[:,[0,2,1]]
                parts.append(xyz[(abs(xyz[:,0]-7)<46)&(abs(xyz[:,1]-10)<24)])
        points = np.unique(np.vstack(parts).round(3),axis=0)
        tree = name=='Crown'
        points = points[points[:,2]>(3.15 if tree else .18)]
        a = points[rng.random(len(points))<(.54 if tree else .85)].astype(float)
        print(name,len(a))
        assert len(a)>100
        m = Yard(name)
        m.out = OUT
        m.two_sided = ('Ash','Willow','Umber','Twig')
        theta = rng.uniform(0,6.283,len(a))
        reach = rng.uniform(.32,.97,(len(a),1))*(1 if tree else .62)
        d = sideways(theta)*reach
        up = np.zeros_like(d)
        up[:,2] = reach[:,0]*rng.uniform(-.55 if tree else .14,1.14,len(a))
        w = sideways(theta+1.57)
        for width in (w,np.tile([0.,0.,1.],(len(a),1))):
            m.ribbons('Twig',a,d,up,width*(.018 if tree else .011),.09)
        # Боковые побеги выходят из узла на изгибе.
        base = np.repeat(a+.33*d+.64*up,2,axis=0)
        side = np.repeat(d*.4,2,axis=0)+np.repeat(w*reach*.33,2,axis=0)*np.tile([[1],[-1]],(len(a),1))
        rise = np.repeat(up*.41,2,axis=0)
        rise[:,2] += .084
        m.ribbons('Twig',base,side,rise,np.repeat(w,2,axis=0)*.009,.12)
        i = np.repeat(np.where(rng.random(len(base))<(.81 if tree else .55))[0],9)
        f = rng.uniform(.04,1,(len(i),1))
        b = base[i]+side[i]*np.interp(f,[0,.5,1],[0,.33,1])+rise[i]*np.interp(f,[0,.5,1],[0,.64,1])
        angle = rng.uniform(0,6.28,len(b))
        length = rng.uniform(.07,.19,(len(b),1))*(1 if tree else .75)
        tip = sideways(angle)*length
        tip[:,2] = rng.uniform(-.89,.32,len(b))*length[:,0]
        curl = tip*.5
        curl[:,2] += length[:,0]*.2
        width = sideways(angle+1.57)*length*.56
        width[:,2] = rng.uniform(-.36,.36,len(b))*length[:,0]
        kind = rng.choice(3,len(b),p=[.44,.15,.41] if tree else [.26,.54,.2])
        for j,k in enumerate(('Ash','Umber','Willow')):
            s = kind==j
            m.ribbons(k,b[s],tip[s],curl[s],width[s],leaf=True)
        m.save()


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    maps()
    shoots()
