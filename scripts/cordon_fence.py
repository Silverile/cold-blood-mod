"""Облицовка шести пролётов у входа в деревню, координаты из CBCordon.glb."""
import numpy as np
from pathlib import Path
from coc_maps import Scene

OUT = Path(r'F:\ColdBlood\Assets\Pilot\Surfaces')
OUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(411)
out = Scene()
parts = []
nails = []


def part(name, triangles, color):
    data = np.asarray(triangles).reshape(-1,5)
    m = out.add('materials', dict(name=name, doubleSided=True,
        pbrMetallicRoughness=dict(baseColorFactor=color+[1], metallicFactor=0,roughnessFactor=.8)))
    parts.append(dict(attributes=dict(POSITION=out.attr(data[:,:3],True),
                                      TEXCOORD_0=out.attr(data[:,3:])),
                      indices=out.attr(np.arange(len(data))), material=m))


def nail(x,y,z):
    # Небольшая шестигранная шляпка с выпуклым центром.
    ring = [(x+.011*np.cos(a),y+.011*np.sin(a),z-.002,.5,.5)
            for a in np.arange(6)*np.pi/3]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        nails.append([a,(x,y,z-.007,.51,.51),b])


def panel(start, end, top, depth, label):
    faces = []
    step = (end-start)/96
    for j in range(96):
        x = start + step*(j+.5)
        w = step*.5-rng.uniform(.0015,.004)
        edge = rng.uniform(.004,.009)
        shift = rng.uniform(-.008,.008)
        z = depth(x) - rng.uniform(.016,.038)
        h = top(x)+rng.uniform(.005,.12)
        bottom = top(x)-1.68-rng.uniform(.005,.08)
        skew = rng.uniform(-.03,.03)
        u = rng.integers(8)/8
        profile = [(-w,.041),(-w,edge),(-w+edge,0),(w-edge,0),(w,edge),(w,.041)]
        lo = [(x+a,bottom,z+b,u+(a+w)*.64,.995) for a,b in profile]
        hi = [(x+a+shift,h+skew*a/w,z+b,u+(a+w)*.64,.005) for a,b in profile]
        for k in range(6):
            l = (k+1)%6
            faces.extend([[lo[k],hi[k],hi[l]],[lo[k],hi[l],lo[l]]])
        for k in range(1,5):
            faces.extend([[hi[0],hi[k],hi[k+1]],[lo[0],lo[k+1],lo[k]]])
        for dy in (.29,1.44):
            nail(x+rng.uniform(-.012,.012),top(x)-dy+rng.uniform(-.013,.013),z)
    part(label,faces,[.25,.18,.1])


panel(2.021,10.605,lambda x:1.185+.0143*(x-2),lambda x:15.467-.0152*(x-2),'CBTimberRight')
panel(-9.492,-.958,lambda x:1.216,lambda x:15.483,'CBTimberLeft')
part('CBFastener',nails,[.038,.023,.012])
out.node(out.add('meshes',dict(name='CBFront',primitives=parts)), 'CBFront')
out.save(OUT / 'CBFront.glb')
