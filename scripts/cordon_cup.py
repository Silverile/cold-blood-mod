"""Проба профиля кружки CoC. Все координаты из kitchen_krujka, в метрах."""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from coc_props import parts, inventory
from coc_maps import Scene
from cordon_material_briefs import OUT, SOURCE

ROOT = OUT/'02-kitchen'/'work'
DEST = OUT/'Cup'


def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)


def grid(x,n,uv):
    # Сетка с раздельными вершинами вдоль шва текстуры.
    h,w = x.shape[:2]
    base = np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    f = (base[:,None,None]+np.array([[0,1,w],[1,w+1,w]])).reshape(-1,3)
    p,n = x.reshape(-1,3),n.reshape(-1,3)
    a,b,c = p[f].transpose(1,0,2)
    cross = np.cross(b-a,c-a)
    f = f[np.linalg.norm(cross,axis=1)>1e-12]
    if (cross*n[base.repeat(2)]).sum()<0:
        f = f[:,::-1]
    return p,n,uv.reshape(-1,2),f


def body(p,uv):
    center = (p[0]+p[12])*.5
    center[1] = 0
    bottom,top,inside = p[68,1],p[74,1],p[76,1]
    radius = np.linalg.norm((p[0]-center)[::2])
    inner = np.linalg.norm((p[74]-center)[::2])
    lip = (radius-inner)*.5
    profile = [(0,bottom,0,-1)]
    def arc(x,y,r,start,end,sign=1,steps=6):
        for a in np.linspace(start,end,steps+1):
            c,s = np.cos(a),np.sin(a)
            profile.append((x+r*c,y+r*s,c*sign,s*sign))
    arc(radius-.004,bottom+.004,.004,-np.pi/2,0)
    arc(radius-lip,top-lip,lip,0,np.pi,steps=12)
    arc(inner-.006,inside+.006,.006,0,-np.pi/2,-1)
    profile.append((0,inside,0,1))
    r,y,nr,ny = np.array(profile).T[:,:,None]
    d = p[70]-center
    u = np.linspace(0,1,73)[None,:]
    angle = np.arctan2(d[2],d[0])-2*np.pi*u
    c,s = np.cos(angle),np.sin(angle)
    x = center+np.stack([r*c,y+0*c,r*s],axis=2)
    n = np.stack([nr*c,ny+0*c,nr*s],axis=2)
    start = uv[0,0]-(uv[1,0]-uv[0,0])
    coords = np.stack(np.broadcast_arrays(start+u*(uv[70,0]-start),
                        uv[0,1]+(p[0,1]-y)*(uv[68,1]-uv[0,1])/(p[0,1]-bottom)),axis=2)
    # Отдельные UV для нижней и внутренней плоскостей.
    yield grid(x[1:-1],n[1:-1],coords[1:-1])
    for sl in (slice(0,2),slice(-2,None)):
        yield grid(x[sl],n[sl],np.array([.54,.386])+(x[sl]-center)[:,:,[0,2]]*.66)


def handle(p):
    # Направление полосы и центральная линия взяты по обеим сторонам старой ручки.
    side = unit(p[3]-p[21])
    spine = np.array([p[ids].mean(0) for ids in
                      [[3,21,59,45],[51,48,41,49],[22,50,54,37],
                       [52,23,40,47],[53,28,55,30],[58,20,56,29]]])
    t = np.r_[0,np.cumsum(np.linalg.norm(np.diff(spine,axis=0),axis=1))]
    outward = unit(np.cross(side,[0.,1.,0.]))
    if outward @ (spine[2]-spine[0]) < 0:
        outward *= -1
    up = np.array([0.,1.,0.])
    tangents = np.array([outward,outward,up,up,-outward,-outward])
    curve = CubicHermiteSpline(t,spine,tangents)
    u = np.linspace(0,1,41)
    mid = curve(u*t[-1])
    axis = unit(np.cross(curve(u*t[-1],1),side))
    # Скруглённая кромка полосы.
    depth = .00245
    width = np.linalg.norm(p[3]-p[21])/2
    # По две точки на каждой плоской стороне.
    offsets = []
    normals = []
    for sign,angles in [(1,np.linspace(-np.pi/2,np.pi/2,9)),(-1,np.linspace(np.pi/2,3*np.pi/2,9))]:
        for angle in angles:
            co,si = np.cos(angle),np.sin(angle)
            offsets.append((sign*(width-depth)+depth*co,depth*si))
            normals.append((co,si))
    offsets.append(offsets[0])
    normals.append(normals[0])
    def sweep(values):
        a,b = np.array(values).T
        return side*a[None,:,None]+axis[:,None,:]*b[None,:,None]
    x = mid[:,None,:]+sweep(offsets)
    # Концы ручки должны лежать в толще цилиндрической стенки.
    center = (p[0]+p[12])*.5
    for row in (0,-1):
        x[row,:,::2] = center[::2]+unit(x[row,:,::2]-center[::2])*.0598
    n = sweep(normals)
    coords = np.stack(np.broadcast_arrays(.655+u[:,None]*.136,.494+np.array(offsets)[None,:,0]),axis=2)
    yield grid(x,n,coords)


def refine(data):
    tex,p,_,uv,_ = data
    sections = [*body(p,uv),*handle(p)]
    points,normals,coords,faces = zip(*sections)
    f = np.concatenate([a+offset for a,offset in zip(faces,np.cumsum([0]+list(map(len,points))))])
    v,n,t = map(np.vstack,(points,normals,coords))
    assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n,axis=1),1)
    a,b,c = v[f].transpose(1,0,2)
    assert np.all((np.cross(b-a,c-a)*n[f].mean(axis=1)).sum(axis=1)>0)
    assert np.max(abs(np.ptp(v,axis=0)-np.ptp(p,axis=0))) < .004
    return tex,v,n,t,f


def save(data,path):
    _,p,n,uv,f = data
    scene = Scene()
    im = scene.add('images',dict(mimeType='image/png',bufferView=scene.view((ROOT/'BaseColor.png').read_bytes())))
    tex = scene.add('textures',dict(source=im))
    mat = scene.add('materials',dict(name='CupTrial',doubleSided=True,
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex),roughnessFactor=.55,metallicFactor=.55)))
    attrs = dict(POSITION=scene.attr(p,True),NORMAL=scene.attr(n),TEXCOORD_0=scene.attr(uv))
    prim = dict(attributes=attrs,indices=scene.attr(f.ravel()),material=mat)
    scene.node(scene.add('meshes',dict(name='CupTrial',primitives=[prim])),'CupTrial')
    scene.save(path)


def original():
    [path] = [p for key,p in inventory(SOURCE) if key.endswith('\\kitchen_krujka.ogf')]
    [data] = parts(path.read_bytes())
    return data


if __name__ == '__main__':
    DEST.mkdir(exist_ok=True)
    data = refine(original())
    print(len(data[-1]),np.ptp(data[1],axis=0))
    save(data,DEST/'CupTrial.glb')
