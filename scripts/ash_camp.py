from cordon_pilot import load_glb, read_array
from village_models import vec, up, unit, scene, write_mesh, beam, faces, quad, uniform, rng
from village_pbr import OUT
import numpy as np

def surface():
    source = load_glb(OUT.parent/'CBCordon/CBCordon.glb')
    patch = []
    for m in source.doc['meshes']:
        for p in m['primitives']:
            if 'terrain_escape' not in source.doc['materials'][p['material']]['name']:
                continue
            v = read_array(source,p['attributes']['POSITION'])
            i = read_array(source,p['indices']).reshape(-1,3)
            tri = v[i]
            patch.extend(tri[(np.abs(tri[:,:,0]).min(1)<26)&(np.abs(tri[:,:,2]).min(1)<35)])
    return np.asarray(patch)

terrain = surface()
def ground(x,z):
    r = terrain[:,:,[0,2]]-[x,z]
    d = r[:,:,0]*np.roll(r[:,:,1],1,1)-r[:,:,1]*np.roll(r[:,:,0],1,1)
    ok = (d.min(1)>0)|(d.max(1)<0)
    if not ok.any():
        raise ValueError((x,z))
    return (terrain[ok, :,1]*np.roll(d[ok],1,1)).sum()/d[ok].sum()

def tube(key,a,b,d,n=9,end=None):
    beam(key,a,b,d,sides=n,end=end)


def line(key,a,b,slack,d=.012,n=18):
    a,b=np.array(a),np.array(b)
    def pt(t):
        return a*(1-t)+b*t-up*slack*4*t*(1-t)
    for i in range(n):
        tube(key,pt(i/n),pt((i+1)/n),d,5)
    return pt


def tarp():
    # Конёк держат две стойки. Вода стекает к разновысоким краям.
    def cloth(u,v):
        x=-6.93+4.57*u
        z=12.71+2.55*v+.055*np.sin(10*u+v)
        h=1.83-abs(u-.55)*(2.2-.3*v)-.21*np.sin(np.pi*v)
        h-=.13*np.abs(np.sin(u*np.pi/.55))+.075*v
        h+=.038*np.sin(33*u+3*v)+.023*np.cos(v*16+u*7)
        return vec(x,h,z)
    for i in range(60):
        for j in range(25):
            u,v=i/60,j/25
            quad('Canvas',cloth(u,v),cloth(u+1/60,v),cloth(u+1/60,v+.04),cloth(u,v+.04),
                 (u*2,v,(u+1/60)*2,v+.04))
        tube('Dark',cloth(i/60,0),cloth((i+1)/60,0),.026,5)
    for u in [0,.55,1]:
        for v in [0,1]:
            q=cloth(u,v)
            foot=vec(q[0]+uniform(-.085,.085),-.78,q[2])
            tube('Oak',foot,q+up*.09,.085,8)
            for i in range(3):
                tube('Dark',q-up*i*.024,q-up*i*.024+up*.02,.097)
            if u!=.55:
                line('Dark',q,(q[0]+(u-.5)*1.45,-.75,q[2]-.31),.044,.015)
    line('Dark',cloth(.55,0),cloth(.55,1),.23,.052)
    # Боковая ветрозащита.
    for j in range(25):
        a,b=cloth(0,j/25),cloth(0,(j+1)/25)
        quad('Canvas',a,b,vec(-6.85,-.54,b[2]),vec(-6.85,-.54,a[2]),(j/25,0,(j+1)/25,1))
    # Сушилка с разной длиной полотнищ.
    rope=line('Dark',(-6.92,.59,12.76),(-4.42,1.27,12.72),.21)
    for start,length,key in [(.09,.68,'Canvas'),(.32,.43,'Mud'),(.45,.44,'Mud')]:
        for i in range(12):
            def point(k,t):
                p=rope(start+k*.013)
                return p+vec(-.09*t,-length*t,.047*np.sin(k*1.7+t))
            quad(key,point(i,0),point(i+1,0),point(i+1,1),point(i,1),(i/12,0,(i+1)/12,1))
    # Скамья, спальное место и свёрнутое одеяло.
    for x,z,w in [(-4.56,14.53,2.25),(-3.52,12.25,1.52)]:
        for i in range(3):
            beam('Oak',(x-w/2,-.134,z+i*.145),(x+w/2,-.13,z+i*.145),.14,.074)
        for side in (-1,1):
            t=x+side*w*.36
            beam('Oak',(t,-.75,z+.12),(t,-.156,z+.12),.132)
            beam('Oak',(t,-.202,z-.07),(t,-.202,z+.37),.091)
    for i in range(8):
        tube('Canvas',(-5.4,-.052,14.45+i*.07),(-3.75,-.052,14.45+i*.07),.13)
    for x in (-5.26,-5.09):
        tube('Canvas',(x,.032,14.43),(x,.032,14.98),.22,12)
        for z in (14.53,14.87):
            tube('Dark',(x,.032,z),(x,.032,z+.044),.228)
    for k in range(5):
        for i in range(6-k):
            x=-6.43+.146*(i+.5*k)
            h=-.45+.127*k
            tube('Bark',(x,h,13.12+uniform(-.11,.11)),(x,h,13.86),.14,8)
    # Масляный фонарь.
    x,z=-3.95,12.84
    line('Dark',(-4.4,1.66,12.75),(x,1.37,z),.07,.022)
    tube('Oxide',(x,1.37,z),(x,1.03,z),.015)
    tube('Lamp',(x,.85,z),(x,1.02,z),.102,12)
    for y in (.8,1.02):
        tube('Oxide',(x,y,z),(x,y+.055,z),.18,12,.127)
    for sign in (-1,1):
        tube('Dark',(x+sign*.076,.84,z),(x+sign*.076,1.04,z),.012)
    # Координаты навеса относительно оси старой бочки. Передняя кромка обращена к огню.
    for tris in faces.values():
        for i,(x,y,z,u,v) in enumerate(tris):
            tris[i]=(x+7.61,y+.49,12.0-z,u,v)
    write_mesh('LeanTo')



def hearth():
    # Существующие барабан, кладка и головни остаются на месте.
    x,z=3.186,2.43
    for i in range(90):
        phi=uniform(0,6.28)
        a,b=x+uniform(.01,.298)*np.cos(phi),z+uniform(.01,.298)*np.sin(phi)
        tube('Ember' if i%4 else 'Dark',(a,.243,b),(a+.021,uniform(.28,.341),b+.017),uniform(.022,.06),6)
    for i in range(3):
        a=i*2.094+.3
        tube('Oxide',(x+.62*np.sin(a),-.25,z+.62*np.cos(a)),(x-.064*np.sin(a),1.48,z-.064*np.cos(a)),.028)
    for j in range(5):
        tube('Dark',(x,1.30-j*.018,z),(x,1.315-j*.018,z),.12)
    tube('Dark',(x,.99,z),(x,1.29,z),.012)
    tube('Oxide',(x,.699,z),(x,.9,z),.28,16,.339)
    tube('Dark',(x,.9,z),(x,.915,z),.35,16)
    tube('Dark',(x,.915,z),(x,.95,z),.055,10)
    for sign in (-1,1):
        tube('Dark',(x+sign*.161,.89,z),(x,1.074,z),.013)
    # Две разные лавки, кружки и ящик у места наставника.
    for a,b in [(1.52,2.14)]:
        for zz in (b-.54,b+.54):
            tube('Bark',(a-.27,-.036,zz),(a+.27,-.036,zz),.28)
        for dx in [-.09,.09]:
            beam('Oak',(a+dx,.154,b-.83),(a+dx,.158,b+.83),.17,.105)
        tube('Slate',(a,.21,b-.52),(a,.32,b-.52),.093,12)
        tube('Dark',(a,.32,b-.52),(a,.322,b-.52),.082,12)
        for h in (.24,.3):
            tube('Slate',(a,h,b-.52),(a+.074,h,b-.52),.012)
        tube('Slate',(a+.074,.24,b-.52),(a+.074,.3,b-.52),.012)
    tube('Bark',(5.02,.005,1.52),(4.61,.045,3.54),.46,12,.427)
    for i in range(7):
        tube('Oak',(4.84+i*.004,.195,2.39+i*.06),(4.76,.21,2.47+i*.06),.05)
    # Брошенный на бревно плащ и ремень.
    for i in range(18):
        def fold(k,j):
            a=.21+j*.153
            return vec(4.79-.19*k*.031+(.248+.018*np.sin(k*1.6))*np.cos(a),
                       .04+.249*np.sin(a)+.012*np.cos(k*1.6),2.37+k*.031+.018*np.sin(a*3))
        for j in range(20):
            quad('Canvas',fold(i,j),fold(i+1,j),fold(i+1,j+1),fold(i,j+1),
                 (i/18,j/20,(i+1)/18,(j+1)/20))
    for i in range(9):
        a=uniform(-.27,.27)
        p=vec(4.22+a,-.117+(i//4)*.078,1.27+uniform(-.1,.1))
        tube('Oak',p,p+vec(uniform(-.125,.125),.02,.42),.095,7)
    # Тёмное ведро с ободом и проволочной ручкой.
    tube('Oxide',(1.18,-.21,3.13),(1.18,.106,3.13),.245,14,.32)
    tube('Dark',(1.18,.105,3.13),(1.18,.11,3.13),.305,14)
    for k in range(12):
        def handle(i):
            return vec(1.18+.16*np.cos(i*np.pi/12),.065+.18*np.sin(i*np.pi/12),3.13)
        tube('Oxide',handle(k),handle(k+1),.01,5)
    for k in range(5):
        for v in (.22,.62):
            beam('Oak',(1.16,-.04+k*.089,v),(1.88,-.04+k*.089,v),.06,.08)
        for u in (1.19,1.85):
            beam('Oak',(u,-.04+k*.089,.24),(u,-.04+k*.089,.61),.065,.08)
    for i in range(4):
        beam('Oak',(1.13,.377,.245+i*.117),(1.89,.377,.245+i*.117),.105,.046)
    for a in (1.26,1.73):
        beam('Oxide',(a,-.06,.666),(a,.37,.666),.042,.016)
    tube('Slate',(1.5,.4,.51),(1.5,.525,.51),.112,12)
    tube('Dark',(1.5,.524,.51),(1.5,.528,.51),.099,12)
    # Щепа и обугленные сучья среди исходных кирпичей.
    for i in range(170):
        a,r=uniform(0,6.28),uniform(.58,1.98)
        p=vec(x+r*np.cos(a),0,z+r*np.sin(a))
        p[1]=ground(p[0],p[2])+.007
        tube('Dark' if i%4 else 'Oak',p,p+vec(uniform(-.14,.14),.003,uniform(-.1,.1)),uniform(.012,.036),5,.005)
    write_mesh('Hearth')

    # Отдельная сетка для огня, без коллизий и тени.
    for i in range(3):
        a=i*np.pi/3+.12
        w=vec(np.cos(a),0,np.sin(a))*.39
        p=vec(x,.29,z)
        q=p+up*.96
        quad('Flame',p-w,p+w,q+w,q-w,(i*2,0,i*2+1,1))
    write_mesh('Heat')


def weather():
    # Доски на выбитых окнах, наклонённая антенна, провисший кабель.
    for a,b in [((5.94,1.52,17.51),(7.81,2.25,17.51)),((6.,1.24,17.48),(7.78,1.57,17.48)),
                ((-11.98,2.14,18.19),(-10.34,1.64,18.19)),((-10.58,1.41,18.18),(-11.98,1.56,18.18)),
                ((-7.66,1.77,18.14),(-6.48,2.16,18.14))]:
        beam('Oak',a,b,.055,.17)
    tube('Oxide',(-6.1,3.54,19.5),(-6.72,7.23,19.5),.041)
    for h in (6.75,7.05):
        beam('Oxide',(-7.33,h,19.48),(-5.96,h+.17,19.5),.019)
    line('Dark',(-6.62,6.73,19.5),(-5.36,2.65,18.28),.87,.018)
    # Опора у края проезда, один оборванный провод.
    tube('Oak',(6.83,-.79,14.61),(6.37,5.56,14.02),.192,9,.142)
    beam('Oak',(5.6,5.4,14.01),(7.16,5.18,14.01),.132)
    for x in (5.78,6.94):
        tube('Slate',(x,5.25,14.01),(x,5.62,14.01),.085)
        line('Dark',(x,5.57,14.01),(-6.1,3.62,19.5),1.14+(x-5.7)*.38,.021,30)
    line('Dark',(6.94,5.59,14.01),(6.82,1.33,13.61),.28,.018)
    # Лужи в колее ниже уровня её краёв.
    for x,z,h,r,w in [(-2.2,11,-.779,3.51,.94),(4.7,11,-.741,1.84,.85),(1.2,10.96,-.814,1.1,.64)]:
        for i in range(24):
            def edge(j):
                a=j*np.pi/24
                return vec(x+r*np.cos(a),h,z+w*(np.sin(a)+.045*np.sin(17*a)))
            if i==0 or i==23:
                continue
            quad('Water',edge(i),edge(i+1),edge(-i-1),edge(-i))
    for k in range(320):
        x,z=uniform(-6.8,8.2),uniform(3.9,14.94)
        h=ground(x,z)
        if abs(x)<1.9 or z<6 and x<5.4:
            continue
        a=uniform(0,6.28)
        tube('Mud', (x,h-.021,z),(x+uniform(-.08,.08),h+uniform(.008,.045),z+.033),uniform(.054,.14),6,.038)
    write_mesh('Weather')


def snag(x,y,z,height,lean):
    # Обломанный ствол, обугленные сучья и расщеплённая вершина.
    def branch(a,d,length,width,depth):
        b=a+unit(d)*length
        tube('Bark' if depth>=2 else 'Dark',a,b,width,7,width*.51)
        if depth:
            for i in range(3):
                phi=uniform(0,np.pi*2)
                branch(a+(b-a)*uniform(.51,1),unit(d)+vec(np.cos(phi),uniform(-.7,.45),np.sin(phi)),
                       length*uniform(.42,.86),width*.49,depth-1)
    p=vec(x,y-.23,z)
    for k in range(9):
        q=p+vec(lean+uniform(-.073,.073),height/9,uniform(-.08,.08))
        tube('Bark',p,q,.32-.023*k,10,.297-.023*k)
        if k>=2:
            phi=2.4*k
            branch(q,vec(np.cos(phi),uniform(.21,.98),np.sin(phi)),uniform(.89,1.63),.081,3)
        p=q
    for i in range(6):
        tube('Dark',p,p+vec(uniform(-.15,.15),uniform(.14,.68),uniform(-.14,.14)),.055,6,.007)


def sky():
    def p(i,j):
        a,h=i*np.pi/40,j*np.pi/48-.31
        return vec(np.cos(a)*np.cos(h),np.sin(h),np.sin(a)*np.cos(h))*1350
    for i in range(80):
        for j in range(29):
            quad('Sky',p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1),(i/80,1-j/29,(i+1)/80,1-(j+1)/29))
    write_mesh('Stratus')


if __name__ == '__main__':
    tarp()
    hearth()
    weather()
    for base in [(2.63,-.57,16.91,5.3,.14),(-4.3,-.64,17.1,7.1,-.122),(-3.3,-.46,23.5,4.7,-.15)]:
        snag(*base)
    write_mesh('Snags')
    sky()
    dest=OUT.with_name('Ash')
    dest.mkdir(exist_ok=True,parents=True)
    scene.save(dest/'Camp.glb')
