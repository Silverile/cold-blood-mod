"""Предметы для HearthCordon. Размеры в сантиметрах, оси уровня UE."""
from collections import defaultdict
import numpy as np
from numpy import pi, sin, cos
from coc_maps import Scene
from hearth_materials import OUT, unit


class Model:
    two_sided = ()
    def __init__(self,key,out=OUT):
        self.out = out
        self.key = key
        self.data = defaultdict(list)
        self.rng = np.random.default_rng(sum(map(ord,key)))

    def patch(self,mat,p,uv,reverse=False,closed=False):
        h,w = p.shape[:2]
        du,dv = np.gradient(p,axis=1),np.gradient(p,axis=0)
        if closed:
            du[:,0] = du[:,-1] = p[:,1]-p[:,-2]
        n = unit(np.cross(du,dv))*(-1 if reverse else 1)
        u,v = np.gradient(uv,axis=1),np.gradient(uv,axis=0)
        det = u[...,0]*v[...,1]-u[...,1]*v[...,0]
        assert abs(det).min()>1e-14
        tangent = unit((du*v[...,1:]-dv*u[...,1:])/det[...,None])
        sign = np.sign(det)*(-1 if reverse else 1)
        base = np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
        faces = (base[:,None,None]+np.array([[0,1,w],[1,w+1,w]])).reshape(-1,3)
        if not reverse:
            faces = faces[:,::-1]
        # При переходе от Z вверх к Y вверх меняется ориентация базиса.
        rows = np.concatenate([p[...,[0,2,1]]*.01,n[...,[0,2,1]],uv,
                               tangent[...,[0,2,1]],-sign[...,None]],axis=2)
        self.data[mat].append((rows.reshape(-1,12),faces))

    def lathe(self,mat,profile,at=(0,0,0),scale=(1,1),seg=64):
        r,z = np.array(profile,dtype=float).T
        a = np.linspace(0,2*pi,seg+1)
        r = np.maximum(.015,r[:,None])
        p = np.stack([r*cos(a)*scale[0],r*sin(a)*scale[1],z[:,None]+a*0],axis=2)
        v = np.r_[0,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
        uv = np.stack(np.meshgrid(a/(2*pi),v/v[-1]),axis=2)
        self.patch(mat,p+at,uv,closed=True)

    def pipe(self,mat,path,r,axis=(0,0,1),seg=12):
        line = np.asarray(path,float)
        d = unit(np.gradient(line,axis=0))
        left = unit(np.cross(d,axis))
        up = np.cross(d,left)
        a = np.linspace(0,2*pi,seg+1)[None,:,None]
        p = line[:,None]+np.broadcast_to(r,len(d))[:,None,None]*(cos(a)*left[:,None]+sin(a)*up[:,None])
        dist = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        uv = np.stack(np.meshgrid(np.linspace(0,1,seg+1),dist/24),axis=2)
        self.patch(mat,p,uv,closed=True)

    def box(self,mat,center,dims,r=.35,shear=(0,0),quilt=False):
        half = np.array(dims)/2
        core = half-r
        assert min(core)>0
        offset = self.rng.random(2)
        def steps(k):
            d = core[k]
            edge = np.linspace(d,half[k],6 if quilt else 3)
            return np.r_[-edge[:0:-1],np.linspace(-d,d,int(2*d)+2 if quilt else 2),edge[1:]]
        for k in range(3):
            i,j = (k+1)%3,(k+2)%3
            a,b = np.meshgrid(steps(i),steps(j))
            for side in (-1,1):
                p = np.empty(a.shape+(3,))
                p[...,i],p[...,j],p[...,k] = a,b,half[k]*side
                q = np.clip(p,-core,core)
                p = q+r*unit(p-q)
                if quilt:
                    x,y,z = p.copy().transpose(2,0,1)
                    top = np.clip((z+core[2])/(2*core[2]),0,1)
                    u = (x+16)%32-16
                    v = (y+15)%30-15
                    dist = np.hypot(u,v)
                    wrinkle = cos(7*np.arctan2(v,u)+.4*dist)*np.exp(-dist/5)
                    loft = 1.05-.33*cos(x*pi/16)-.31*cos(y*pi/15)
                    folds = .22*sin(.68*x+sin(y*.19))*cos(.32*y)+.13*sin(1.7*y+.11*x)
                    edge = np.minimum(half[0]-abs(x),half[1]-abs(y))
                    p[...,2] += top*(loft-2.95*np.exp(-dist**2/24)+.65*wrinkle+folds+
                                     .27*sin(x*.14+y*.12))*np.clip(edge/6,0,1)
                    p[...,1] += .35*cos(x*.17)+.18*sin(x*.53+z)
                    p[...,0] += .25*sin(y*.27)
                    uv = np.stack([a/dims[i],b/dims[j]],axis=2) if k==2 else np.stack(
                        [p[...,0]/204+p[...,1]/93,.32+p[...,2]/93],axis=2)
                else:
                    uv = np.stack(([a,b] if half[i]>=half[j] else [b,a]),axis=2)/[108,41]+offset
                p[...,:2] += p[...,2:]*shear
                self.patch(mat,p+center,uv,side<0)

    def save(self):
        scene = Scene()
        prim = []
        total = 0
        for mat,parts in self.data.items():
            def tex(kind):
                raw = (self.out/f'{mat}_{kind}.png').read_bytes()
                i = scene.add('images',dict(name=f'T_{mat}_{kind}',mimeType='image/png',bufferView=scene.view(raw)))
                return dict(index=scene.add('textures',dict(source=i)))
            bc,orm,n = map(tex,['BC','ORM','N'])
            pbr = dict(baseColorTexture=bc,metallicRoughnessTexture=orm)
            material = dict(name='M_'+mat,pbrMetallicRoughness=pbr,normalTexture=n,occlusionTexture=orm)
            if mat in self.two_sided:
                material['doubleSided'] = True
            if mat=='Glass':
                material.update(alphaMode='BLEND',doubleSided=True)
                pbr.update(baseColorFactor=[.17,.145,.14,.29])
            values = np.vstack([v for v,f in parts])
            assert np.isfinite(values).all() and np.allclose(np.linalg.norm(values[:,3:6],axis=1),1)
            assert np.allclose(np.linalg.norm(values[:,8:11],axis=1),1)
            offsets = np.cumsum([0]+[len(v) for v,f in parts])
            faces = np.vstack([f+k for (_,f),k in zip(parts,offsets)])
            a,b,c = values[faces,:3].transpose(1,0,2)
            dots = (np.cross(b-a,c-a)*values[faces,3:6].mean(axis=1)).sum(axis=1)
            if not (dots>1.e-12).all():
                raise ValueError(f'{self.key} {mat} — проверить ориентацию граней')
            total += len(faces)
            attrs = dict(POSITION=scene.attr(values[:,:3],True),NORMAL=scene.attr(values[:,3:6]),
                         TEXCOORD_0=scene.attr(values[:,6:8]),TANGENT=scene.attr(values[:,8:]))
            prim.append(dict(attributes=attrs,indices=scene.attr(faces.ravel()),material=scene.add('materials',material)))
        scene.node(scene.add('meshes',dict(name=self.key,primitives=prim)),self.key)
        scene.save(self.out/(self.key+'.glb'))
        print(self.key,total,flush=True)


def bedding():
    for key,cloth in [('mattress02','Tick'),('mattress02_blue','Blue')]:
        m = Model(key)
        m.box(cloth,(0,-.8,5.55),(204,93,10.3),4.6,quilt=True)
        for z in (2.1,9.1):
            line = []
            for i,(x,y) in enumerate([(96,40),(-96,40),(-96,-40),(96,-40)]):
                a = np.linspace(i*pi/2,(i+1)*pi/2,16)
                arc = np.stack([x+5*cos(a),y+5*sin(a)],axis=1)
                if line:
                    line.extend(np.linspace(line[-1],arc[0],110)[1:-1])
                line.extend(arc)
            line.extend(np.linspace(line[-1],line[0],110)[1:])
            x,y = np.array(line).T
            m.pipe('Cord',np.stack([x+.25*sin(y*.27),y-.8+.35*cos(x*.17)+.18*sin(x*.53+z-5.55),
                                    z+.09*sin(x*.28+y*.19)],1),.42,seg=8)
        m.save()


def furniture():
    for key,w,d,h,mat,count in [
        ('stol_4',162,97.5,89.94,'Sage',6),('child_bench',244,44,52,'Oak',3),
        ('stul_wood_01',49,48,50,'Chestnut',4),('taburet_village',49,48,52.65,'Oak',4),
        ('taburet_wood_01',44.5,44,53.35,'Sage',3)]:
        m = Model(key)
        chair = key=='stul_wood_01'
        wide = w>100
        x,y = w/2-(14 if w>200 else 8),d/2-6
        size = 6 if wide else 4.65
        top = h-3.6
        for i in range(count):
            cy = d*((i+.5)/count-.5)
            m.box(mat,(0,cy,h-1.8),(w,d/count-.18,3.6),.42)
            for sx in (-x,x):
                m.lathe('Iron',[(.46,0),(.43,.08),(.24,.14),(0,.14)],(sx,cy,h-.03),seg=12)
        for sx in (-x,x):
            for sy in (-y,y):
                m.box(mat,(sx,sy,top/2),(size,size,top),.44)
                if chair and sy<0:
                    m.box(mat,(sx,-y-5.8,76.4),(4.5,4.6,52.9),.48,(0,-.14))
            m.box(mat,(sx,0,top-4.8),(3,2*y,9.6))
            m.box(mat,(sx,0,15),(3,2*y,4))
        for sy in (-y,y):
            m.box(mat,(0,sy,top-4.8),(x*2,3.5,9.6))
            if not wide:
                m.box(mat,(0,sy,19),(x*2,3,4))
        if wide:
            m.box(mat,(0,-30 if key=='stol_4' else 0,16.8),(2*x+3,4.5,6))
        if chair:
            for z in (79,95):
                m.box(mat,(0,-y-5.8-(z-76.4)*.14,z),(2*x,2.5,12),.55,(0,-.14))
        m.save()

    for key,w,d,h in [('box_wood_02',91,64,50.34),('box_wood_01',83.8,87.6,80.64)]:
        m = Model(key)
        lid = key.endswith('01')
        for side in (-1,1):
            for other in (-1,1):
                length = h-4.8 if lid else h-2.4
                m.box('Crate',(side*(w/2-4.5),other*(d/2-4.5),2.4+length/2),(4,4,length))
            count = 6 if lid else 4
            step = (h-2.4*(1+lid))/count
            for i in range(count):
                z = 2.4+step*(i+.5)
                b = step-(.45 if lid else 2.25)
                m.box('Crate',(0,side*(d/2-1.2),z),(w,2.4,b))
                m.box('Crate',(side*(w/2-1.2),0,z),(2.4,d-4.8,b))
                for other in (-1,1):
                    m.box('Iron',(other*(w/2-4.5),side*d/2,z),(.95,.24,.95),.11)
        for z in ([1.2,h-1.2] if lid else [1.2]):
            for i in range(6):
                m.box('Crate',(0,d*((i+.5)/6-.5),z),(w,d/6-.25,2.4),.25)
        m.save()


def ring(m,mat,r,z,t,scale=(1,1)):
    a = np.linspace(-pi/2,1.5*pi,13)
    m.lathe(mat,list(zip(r+t*cos(a),z+t*sin(a))),scale=scale)


def utensils():
    for key,r,h,scale,mat in [('kitchen_miska',14.95,11,(.81,1),'Teal'),
                               ('kitchen_tarelka2',17,9.62,(1,1),'Cream'),
                               ('kitchen_kastrula',22.4,42,(1,1),'Cream'),
                               ('vedro_01',18.9,39,(1,1),'Tin')]:
        m = Model(key)
        pot = key in ('kitchen_kastrula','vedro_01')
        bottom = r*(.92 if key=='kitchen_kastrula' else .68 if pot else .57)
        a = np.linspace(-pi/2,0,12)
        b = r-bottom
        curve = [(bottom+b*cos(t),h*(1+sin(t))) for t in a] if not pot else [
            (bottom-1,0),(bottom,.35),(bottom+.6,1),(bottom+.7,2),(r-.4,h-2),(r,h)]
        m.lathe(mat,[(0,0)]+curve+[(r-.19,h+.14),(r-.37,h)]+
                [(x-.37,z+.38) for x,z in curve[-2::-1]]+[(0,.38)],scale=scale)
        ring(m,'Lip' if mat!='Tin' else 'Iron',r-.12,h,.52,scale)
        if not pot:
            ring(m,'Maroon' if mat=='Cream' else 'Cream',r-.65,h-1.25,.25,scale)
        if key=='kitchen_kastrula':
            for side in (-1,1):
                a = np.linspace(-pi/2,pi/2,42)
                m.pipe('Lip',np.stack([side*(20.7+8.5*cos(a)),8*sin(a),34+2*cos(a)],1),1.1)
            ring(m,'Teal',r-.1,h-4,.44)
        if key=='vedro_01':
            a = np.linspace(0,pi,48)
            m.pipe('Iron',np.stack([19.4*cos(a),a*0,36+29*sin(a)],1),.47,(0,1,0))
            for z in (3,7,32):
                ring(m,'Tin',bottom+.7+(r-bottom-1)*z/h,z,.6)
        m.save()

    m = Model('teapot_1')
    m.lathe('Teal',[(0,0),(10,0),(11,.3),(12,.9),(13.8,3),(14.6,6),(14.7,9),(14.4,11),
                    (13.7,13),(12.3,14.6),(10,16),(8,16.5),(7.7,17.4),(0,17.4)])
    ring(m,'Steel',8,17.3,.42)
    m.lathe('Cream',[(8,17.3),(7.4,18),(6,18.75),(3,19.36),(0,19.5)])
    m.lathe('Coal',[(1.4,19.2),(1.6,20),(2.6,20.8),(2.7,21.6),(2.4,22.2),(0,22.4)])
    a = np.linspace(0,pi,55)
    path = np.stack([a*0,13.2*cos(a),11+15.6*sin(a)],1)
    m.pipe('Steel',path,.72,(1,0,0))
    m.pipe('Coal',path[15:40],1.46,(1,0,0))
    m.pipe('Teal',[(11,0,6),(15,0,7),(17,0,9),(18,0,12),(19,0,15),(20,0,17),(22,0,18.5)],
           [4.5,4,3.4,3,2.55,2.3,2.3],(0,1,0),32)
    m.lathe('Lip',[(2.34,-.5),(2.43,0),(2.33,.16),(2.07,.16),(1.99,0),(1.88,-3),(0,-3.1)])
    lip = m.data['Lip'][-1][0]
    for offset in (0,3,8):
        lip[:,offset:offset+2] = lip[:,offset:offset+2] @ np.array([[.6,-.8],[.8,.6]])
    lip[:,:3] += [.22,.185,0]
    m.save()

    m = Model('kitchen_lojka')
    m.lathe('Steel',[(0,0),(1,.1),(2,.43),(2.8,1.1),(3.3,1.7),(3.31,1.84),(3.2,1.85),
                     (2.7,1.25),(2,.65),(1,.29),(0,.17)],(0,-7.55,0),(1,1.72),48)
    m.pipe('Steel',[(0,-2.5,1.56),(0,-1,1.92),(0,8,2.05),(0,13,2.25),(0,14.5,2.32),(0,15,2.33)],
           [.58,.44,.62,1.1,.78,.04],seg=16)
    # Сплющить круглое сечение черенка.
    v = m.data['Steel'][-1][0]
    v[:,1] = .02+(v[:,1]-.02)*.2
    v[:,3:6] = unit(v[:,3:6]*[1,5,1])
    v[:,8:11] = unit(v[:,8:11]*[1,.2,1])
    m.save()

    m = Model('bidon')
    m.lathe('Tin',[(0,0),(26,0),(27,1),(27,3),(26,4),(26,62),(25,65),(23,68),
                   (17,74),(16,76),(16,83),(17.5,84),(17.5,86),(0,86)])
    for z in (4,58,62):
        ring(m,'Iron' if z==4 else 'Tin',26,z,1)
    ring(m,'Iron',17.2,85,.86)
    for s in (-1,1):
        m.pipe('Iron',[(s*14,0,77),(s*21,0,77),(s*26,0,72),(s*26,0,61)],1.2,(0,1,0))
    m.pipe('Iron',[(-15,0,85),(-10,0,91),(10,0,91),(15,0,85)],1.5,(0,1,0))
    m.save()

    m = Model('bottle_3l')
    m.lathe('Glass',[(0,0),(10,0),(11,.5),(11.5,2),(11.5,26),(11.2,28),(10,30),(7,32),
                     (6.6,33),(6.6,34),(7,34.4),(7,35),(6.3,35),(6.3,33)])
    m.lathe('Maroon',[(7.2,34.2),(7.3,35.35),(7,35.66),(0,35.66)])
    ring(m,'Iron',7.23,34.4,.15)
    m.save()
    m = Model('bottle_bar_stakan')
    m.lathe('Glass',[(0,0),(3.4,0),(3.6,.36),(4.15,10.3),(4.18,11.3),(4,11.4),
                     (3.92,11.2),(3.3,1.3),(3,1),(0,1)],seg=20)
    ring(m,'Glass',4.08,11.1,.12)
    m.save()


if __name__ == '__main__':
    bedding()
    furniture()
    utensils()
