"""Модель эмалированной кружки и запекание её материала в OpenGL."""
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl as gl
from coc_maps import Scene
from cordon_cup import DEST, grid, original, handle, unit

OUT = DEST/'PBR'
N = 96


def vessel(p):
    center = (p[0]+p[12])*.5
    center[1] = 0
    base = p[68,1]
    top = p[74,1]
    r = np.linalg.norm((p[0]-center)[::2])
    u = np.linspace(0,1,N+1)
    theta = np.arctan2(center[2]-p[22,2],center[0]-p[22,0])-2*np.pi*u
    c,s = np.cos(theta),np.sin(theta)
    profile = []
    def arc(x,y,radius,start,end,steps,sign=1):
        for a in np.deg2rad(np.linspace(start,end,steps+1)):
            co,si = np.cos(a),np.sin(a)
            profile.append((x+radius*co,y+radius*si,sign*co,sign*si))
    # Нижний загиб, наружная стенка, завальцовка, внутренняя стенка, галтель.
    arc(r-.005,base+.005,.005,-90,0,6)
    arc(r+.0014,top-.00557,.0014,180,132,4,-1)
    arc(r-.0007,top-.0024,.0024,-56,90,10)
    split = len(profile)-1
    arc(r-.0007,top-.0024,.0024,105,215,8)
    arc(r-.0039,top-.00571,.0022,40,0,3,-1)
    arc(r-.0087,base+.009,.007,0,-90,8,-1)
    rr,y,nr,ny = np.array(profile).T[:,:,None]
    x = center+np.stack([rr*c,y+0*c,rr*s],axis=2)
    normals = np.stack([nr*c,ny+0*c,nr*s],axis=2)
    for indices,start in [(slice(split,None,-1),.02),(slice(split,None),.42)]:
        points = x[indices]
        dist = np.r_[0,np.cumsum(np.linalg.norm(np.diff(points[:,0],axis=0),axis=1))]
        coords = np.stack(np.broadcast_arrays(.02+.96*u,start+.36*dist[:,None]/dist[-1]),axis=2)
        yield grid(points,normals[indices],coords)
    for row,left in [(0,.106),(-1,.308)]:
        middle = np.tile([center[0],x[row,0,1],center[2]],(N+1,1))
        cap = np.array([middle,x[row]])
        coords = [left,.9]+(cap-center)[:,:,[0,2]]*1.48
        yield grid(cap,np.array([normals[row],normals[row]]),coords)


def strap(p):
    # Оставляем форму ручки от пробы профиля, подгоняем крепления под толщину 1,7 мм.
    x,n,_,f = next(handle(p))
    x = x.reshape(41,-1,3)
    center = (p[0]+p[12])*.5
    for row in (0,-1):
        x[row,:,::2] = center[::2]+unit(x[row,:,::2]-center[::2])*.0613
    d = np.r_[0,np.cumsum(np.linalg.norm(np.diff(x[20],axis=0),axis=1))]
    coords = np.stack(np.broadcast_arrays(np.linspace(.45,.98,41)[:,None],.824+.152*d/d[-1]),axis=2)
    yield x.reshape(-1,3),n,coords.reshape(-1,2),f
    for row in (0,-1):
        ring = x[row,:-1]
        normal = unit(x[row].mean(0)-x[1 if row==0 else -2].mean(0))
        v = np.vstack([ring,ring.mean(0)])
        i = np.arange(len(ring))
        faces = np.column_stack([i,(i+1)%len(i),i*0+len(i)])
        a,b,c = v[faces].transpose(1,0,2)
        if (np.cross(b-a,c-a)@normal).sum()<0:
            faces = faces[:,::-1]
        angle = 2*np.pi*i/len(i)
        t = [.427,.85 if row==0 else .94]+.009*np.column_stack([np.cos(angle),np.sin(angle)])
        yield v,np.tile(normal,(len(v),1)),np.vstack([t,t.mean(0)]),faces


def bake():
    ctx = gl.create_standalone_context(require=330)
    frag = Path(__file__).with_name('cup_enamel.frag').read_text('utf8')
    program = ctx.program(vertex_shader="""#version 330
        void main(){gl_Position=vec4((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.,0.,1.);}
        """,fragment_shader=frag)
    with Image.open(DEST/'Ivory.png') as im:
        src = ctx.texture(im.size,3,im.convert('RGB').tobytes(),alignment=1)
    src.use()
    targets = [ctx.texture((2048,2048),4) for _ in range(3)]
    fb = ctx.framebuffer(targets)
    fb.use()
    ctx.vertex_array(program,[]).render(vertices=3)
    for j,key in enumerate(['BC','ORM','N']):
        result = Image.frombytes('RGB',fb.size,fb.read(components=3,attachment=j))
        result.save(OUT/f'T_Cup_{key}.png')


def model():
    scene = Scene()
    _,p,*_ = original()
    pieces = [*vessel(p),*strap(p)]
    points,normals,uv,faces = zip(*pieces)
    f = np.concatenate([a+offset for a,offset in zip(faces,np.cumsum([0]+list(map(len,points))))])
    v,n,t = map(np.vstack,(points,normals,uv))
    used,inverse = np.unique(f.ravel(),return_inverse=True)
    v,n,t = v[used],n[used],t[used]
    f = inverse.reshape(-1,3)
    a,b,c = v[f].transpose(1,0,2)
    dots = (np.cross(b-a,c-a)*n[f].mean(axis=1)).sum(axis=1)
    assert (dots>0).all(),np.where(dots<=0)
    assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n,axis=1),1)
    assert t.min()>0 and t.max()<1
    def texture(key):
        raw = (OUT/f'T_Cup_{key}.png').read_bytes()
        idx = scene.add('images',dict(name='T_Cup_'+key,mimeType='image/png',bufferView=scene.view(raw)))
        return dict(index=scene.add('textures',dict(source=idx)))
    bc,orm,normal = map(texture,['BC','ORM','N'])
    mat = scene.add('materials',dict(name='M_Enamel',doubleSided=False,
        pbrMetallicRoughness=dict(baseColorTexture=bc,metallicRoughnessTexture=orm),
        normalTexture=normal,occlusionTexture=orm))
    du,dv = t[f[:,1]]-t[f[:,0]],t[f[:,2]]-t[f[:,0]]
    det = du[:,0]*dv[:,1]-dv[:,0]*du[:,1]
    assert np.min(np.abs(det))>1.e-12
    def accumulate(values):
        tangent = np.zeros_like(v)
        for i in range(3):
            np.add.at(tangent,f[:,i],unit(values/det[:,None]))
        return tangent
    tangent = accumulate((b-a)*dv[:,1:2]-(c-a)*du[:,1:2])
    bitangent = accumulate((c-a)*du[:,:1]-(b-a)*dv[:,:1])
    tangent = unit(tangent-n*(tangent*n).sum(axis=1,keepdims=True))
    sign = np.sign((np.cross(n,tangent)*bitangent).sum(axis=1))
    assert np.all(abs(sign)==1)
    attrs = dict(POSITION=scene.attr(v,True),NORMAL=scene.attr(n),TEXCOORD_0=scene.attr(t),
                 TANGENT=scene.attr(np.column_stack([tangent,sign])))
    prim = dict(attributes=attrs,indices=scene.attr(f.ravel()),material=mat)
    scene.node(scene.add('meshes',dict(name='CupEnamel',primitives=[prim])),'CupEnamel')
    scene.save(OUT/'CupEnamel.glb')
    print(len(f),'triangles',np.ptp(v,axis=0)*1000,'mm')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    bake()
    model()
