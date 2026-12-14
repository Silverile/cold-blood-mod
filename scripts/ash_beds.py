"""Ночлег в западном доме и гитара у центрального костра."""
from village_models import vec, up, scene, write_mesh, beam, quad, faces, uniform
from village_pbr import OUT
import numpy as np


def mattress(x,y,z,angle,blanket):
    a=np.deg2rad(angle)
    w=vec(np.cos(a),0,np.sin(a))
    d=vec(-np.sin(a),0,np.cos(a))
    def p(i,j,top=True):
        u,v=i/14,j/32
        border=min(u,1-u,v*2,2-2*v)
        tuck=.024*np.cos(u*6*np.pi)**14*np.cos(v*14*np.pi)**14
        height=.007
        if top:
            height=.088+.061*np.tanh(21*border)+.012*np.sin(21*v+4*u)-tuck
        return vec(x,y,z)+w*(u-.5)*.705+d*(v-.5)*1.84+up*height
    for i in range(14):
        for j in range(32):
            quad('Canvas',p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1),(i/14,j/20,(i+1)/14,(j+1)/20))
    for k,n in [(0,14),(1,32)]:
        for side in (0,1):
            for i in range(n):
                def edge(q,t):
                    return p(side*14,q,t) if k else p(q,side*32,t)
                quad('Canvas',edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1),(i/n,0,(i+1)/n,.14))
    if blanket:
        for i in range(21):
            for j in range(15):
                def rug(u,v):
                    h=.18+.024*np.sin(1.7*u+.28*v)+.019*np.cos(v*.91)-.05*max(0,abs(u-10)-8)
                    return vec(x,y+h,z)+w*((u-10)*.042)+d*(v*.06-.91+.008*u)
                quad('Mud',rug(i,j),rug(i+1,j),rug(i+1,j+1),rug(i,j+1),(i/21,j/15,(i+1)/21,(j+1)/15))
        beam('Sill',p(2,27)+up*.05,p(12,27)+up*.05,.205,sides=10)


def refuge():
    mattress(-23.43,-.2,18.64,4,True)
    mattress(-24.4,-.2,15.77,83,True)
    mattress(-26.69,-.2,15.82,-7,False)
    for i in range(13):
        x,z=uniform(-24.16,-23.93),uniform(19.65,19.92)
        beam('Oak',(x,-.185,z),(x+.18,-.16+i*.023,z+.29),.086,sides=7)
    for i in range(3):
        x=-25.68+.112*i
        beam('Oxide',(x,-.21,16.28),(x,-.055,16.28),.103,sides=12)
    write_mesh('Refuge')


def guitar():
    # Корпус опирается на землю перед ящиком. Гриф наклонён к его краю.
    def point(x,y,z):
        return vec(1.44+x+.17*y,ground_y+y-.17*x,.84+z-.23*y)
    ground_y=-.045
    for i in range(52):
        def rim(j,z):
            a=2*np.pi*j/52
            x=np.sin(a)*(.195+.061*np.cos(a)-.058*np.cos(4*a))
            return point(x,.27-.255*np.cos(a),z)
        quad('Oak',rim(i,-.06),rim(i+1,-.06),rim(i+1,.06),rim(i,.06))
        for z in (-.06,.06):
            for v in [rim(i,z),rim(i+1,z),point(0,.27,z)]:
                faces['Oak'].append((*v,v[0],v[1]))
    beam('Dark',point(0,.46,.025),point(0,.945,.025),.058,.061)
    beam('Oak',point(0,.91,.018),point(0,1.065,.01),.088,.04)
    beam('Dark',point(0,.314,.058),point(0,.314,.065),.103,sides=20)
    beam('Dark',point(-.081,.146,.069),point(.081,.146,.069),.018,.032)
    for i in range(12):
        h=.49+i*.035
        beam('Slate',point(-.032,h,.064),point(.032,h,.064),.004)
    for i in range(6):
        x=(i-2.5)*.008
        beam('Slate',point(x,.149,.081),point(x,.949,.072),.0014)
    for i in range(3):
        h=.94+i*.046
        beam('Slate',point(-.061,h,.025),point(.061,h,.025),.015,sides=6)
    # Жестяная банка на ящике.
    beam('Slate',(1.32,.401,.39),(1.32,.559,.39),.069,sides=16)
    beam('Oxide',(1.32,.437,.39),(1.32,.533,.39),.071,sides=16)
    write_mesh('Guitar')


if __name__=='__main__':
    refuge()
    guitar()
    scene.save(OUT.with_name('Ash')/'Lodging.glb')
