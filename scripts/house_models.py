"""Профили шифера, переплёты и открытые двери по обмерам l01_escape."""
import json
from shutil import copyfile
import numpy as np
from cordon_pilot import load_glb, read_array
from hearth_models import Model
from hearth_materials import unit
from house_materials import OUT, GROUPS, HOUSES

# Ось вдоль стены, границы проёма, наружная и внутренняя плоскости стены, низ и верх.
WINDOWS = [
    (0,-25.24,-24.13,13.48,13.93,.93,2.27),
    (1,15.07,16.19,-22.29,-22.73,.93,2.27),
    (1,24.02,25.54,-15.15,-14.75,.74,2.11),
    (1,24.02,25.54,-5.48,-5.88,.74,2.11),
    (1,20.13,21.55,14.95,14.61,.87,2.37),
    (0,30.19,31.52,19.44,19.85,.75,2.1),
    (0,36.49,37.89,19.44,19.85,.75,2.1),
    (1,25.45,26.59,39.72,39.61,.75,2.1),
    (1,-5.32,-4.12,-15.91,-15.4,1.41,2.85),
    (0,13.91,15.19,-8.61,-8.21,1.18,2.55),
    (0,13.83,15.19,1.06,.66,1.18,2.55),
    (0,18.47,19.99,1.06,.66,1.18,2.55),
    (0,33.74,34.94,-10.01,-9.63,.61,2.21),
    (0,35.74,36.94,-10.01,-9.63,.61,2.21),
    (0,42.84,44.04,-1.91,-2.29,.61,2.21),
]
# Ось, границы, стена, пол, верх, направление полотна вдоль стены и сторона петель.
DOORS = [(1,15.45,16.56,-27.48,-.20,2.09,-1,1),
         (1,23.18,24.27,-8.44,-.10,2.10,1,-1),
         (0,13.49,14.52,-4.59,.34,2.58,-1,-1),
         (0,35.18,36.21,23.82,-.10,1.94,1,1),
         (0,39.34,40.46,1.06,-.12,2.03,1,1)]


def fittings():
    m = Model('Joinery',OUT)
    def piece(mat,u,v,z,w,d,h,r=.45):
        c = (u,v,z) if axis==0 else (v,u,z)
        dims = (w,d,h) if axis==0 else (d,w,h)
        m.box(mat,np.array(c)*100,np.array(dims)*100,r)
    for i,(axis,left,right,outside,inside,bottom,top) in enumerate(WINDOWS):
        mid = (left+right)*.5
        width = right-left
        sign = np.sign(outside-inside)
        # На выбитых окнах оставлена только коробка.
        mat = 'Trim' if i%3 else 'Pine'
        for face,s in [(outside,sign),(inside,-sign)]:
            for u in (left,right):
                piece(mat,u,face,(bottom+top)/2,.087,.071,top-bottom+.03)
            piece(mat,mid,face,top,.16+width,.084,.093)
            piece('Pine',mid,face+s*.038,bottom,width+.21,.196,.074)
            if face==outside:
                piece(mat,mid,face+s*.016,top+.066,width+.242,.12,.046)
                for u in (left,right):
                    for z in [bottom+.22,top-.24]:
                        piece('Iron',u,face+s*.037,z,.032,.009,.101,.21)
        if i not in (0,2,7,8,12,13,14):
            plane = outside-sign*.097
            piece(mat,mid,plane,top-.39,width+.02,.057,.043)
            piece(mat,mid,plane,(top+bottom)/2,.049,.079,top-bottom)
            for u in (left+.036,right-.036):
                piece(mat,u,plane,(top+bottom)/2,.061,.084,top-bottom)
    for i,(axis,left,right,face,bottom,top,way,s) in enumerate(DOORS):
        for u in (left,right):
            piece('Trim',u,face,(bottom+top)/2,.092,.094,top-bottom)
        piece('Trim',(left+right)/2,face,top,right-left+.19,.094,.1)
        hinge = left if way<0 else right
        width = right-left-.102
        h = top-bottom-.122
        # Полотно распахнуто вдоль стены. Существующий проём остаётся свободным.
        for k in range(7):
            piece('Trim' if k!=5 or i%2 else 'Pine',hinge+way*(k+.5)*width/7,
                  face+s*.086,bottom+.045+h/2,width/7-.003,.052,h,.28)
        for z in (bottom+.32,top-.4):
            piece('Pine',hinge+way*width/2,face+s*.126,z,width-.045,.044,.126)
            piece('Iron',hinge+way*.156,face+s*.154,z,.355,.016,.047,.24)
            for u in (.04,.28):
                piece('Tin',hinge+way*u,face+s*.166,z,.015,.013,.016,.27)
        latch = hinge+way*(width-.102)
        piece('Iron',latch,face+s*.12,bottom+1,.065,.028,.21)
        piece('Tin',latch,face+s*.16,bottom+1.04,.034,.075,.035)
        piece('Iron',latch-way*.055,face+s*.205,bottom+1.04,.15,.029,.03)
    # В развёртке коробок длинная ось идёт по U, в материале древесины по V.
    for mat in ('Pine','Trim'):
        for rows,_ in m.data[mat]:
            rows[:,[6,7]] = rows[:,[7,6]]
            rows[:,8:11] = np.cross(rows[:,3:6],rows[:,8:11])*rows[:,11:]
            rows[:,11] *= -1
    m.save()


def clip(poly,pos,sign):
    result = []
    a = poly[-1]
    for b in poly:
        if (a[3]<pos)!=(b[3]<pos):
            result.append(a+(b-a)*((pos-a[3])/(b[3]-a[3])))
        if (b[3]-pos)*sign>=0:
            result.append(b)
        a = b
    return result


def sheet(m,p,uv):
    # Режем треугольник по линиям волны. Координаты UV общие на обоих концах стыка.
    freq = 16
    step = freq*6
    poly = np.column_stack([p,uv]).astype(float)
    pieces = []
    for k in range(int(np.floor(min(uv[:,0])*step)),int(np.ceil(max(uv[:,0])*step))):
        q = clip(poly,k/step,1)
        if q:
            q = clip(q,(k+1)/step,-1)
        for j in range(2,len(q)):
            pieces.append([q[0],q[j-1],q[j]])
    if not pieces:
        return
    a = np.array(pieces).reshape(-1,5)
    phase = a[:,3]*2*np.pi*freq
    a[:,2] += .026+.020*np.cos(phase)
    du,dv = np.linalg.solve(uv[1:]-uv[0],p[1:]-p[0]).astype(float)
    tangent = np.broadcast_to(du,(len(a),3)).copy()
    tangent[:,2] -= .02*freq*2*np.pi*np.sin(phase)
    normal = unit(np.cross(tangent,dv))
    normal *= np.sign(normal[:,2:3])
    tangent = unit(tangent)
    sign = np.sign(np.cross(normal,tangent)@dv)
    rows = np.column_stack([a[:,[0,2,1]],normal[:,[0,2,1]],a[:,3:],tangent[:,[0,2,1]],-sign])
    f = np.arange(len(rows)).reshape(-1,3)
    x,y,z = rows[f,:3].transpose(1,0,2)
    good = (np.cross(y-x,z-x)*rows[f,3:6].mean(1)).sum(1)>1.e-9
    if good.any():
        m.data['Slate'].append((rows,f[good]))


def roofs():
    scene = load_glb(OUT.parents[2]/'Pilot/CBCordon/CBCordon.glb')
    names = {scene.doc['materials'][i]['name']:key for key,ids in GROUPS.items() for i in ids}
    m = Model('RoofSheets',OUT)
    for mesh in scene.doc['meshes']:
        for b in mesh['primitives']:
            if b['material']!=130:
                continue
            p = read_array(scene,b['attributes']['POSITION'])[:,[0,2,1]]
            uv = read_array(scene,b['attributes']['TEXCOORD_0'])
            f = read_array(scene,b['indices']).reshape(-1,3)
            for tri in f:
                a = p[tri]
                n = np.cross(a[1]-a[0],a[2]-a[0])
                x,y,z = a.mean(0)
                if z<2.35 or n[2]>-.001 or n[2]>-.48*np.linalg.norm(n):
                    continue
                if any(l<x<r and btm<y<top for l,r,btm,top in HOUSES):
                    v = uv[tri]
                    if abs(np.linalg.det(v[1:]-v[0]))>1e-6:
                        sheet(m,a,v)
    m.save()
    (OUT/'houses.json').write_text(json.dumps(dict(bounds=HOUSES,names=names),indent=2))


if __name__=='__main__':
    for mat in ('Iron','Tin'):
        for suffix in ('BC','ORM','N'):
            file = mat+'_'+suffix+'.png'
            copyfile(OUT.parent/'Hearth'/file,OUT/file)
    fittings()
    roofs()
