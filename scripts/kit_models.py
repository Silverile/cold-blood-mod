"""KitCordon. Модели в сантиметрах с локальными началами координат из CoC."""
import numpy as np
from numpy import pi,cos,sin
from scipy.interpolate import CubicSpline
from hearth_models import Model, ring
from kit_materials import OUT


class Prop(Model):
    def __init__(self,key):
        super().__init__(key,OUT)

    def pin(self,mat,x,y,z,r=.35):
        self.lathe(mat,[(r,0),(r,.18),(.68*r,.27),(0,.3)],(x,y,z-.05),seg=12)

    def axis(self,mat,profile,at,axis):
        # Вращение тела вместе с нормалями и касательными.
        self.lathe(mat,profile,seg=40)
        rows = self.data[mat][-1][0]
        for j in (0,3,8):
            pair = rows[:,j:j+3]
            k = 0 if axis=='x' else 2
            pair[:,[k,1]] = pair[:,[1,k]]*[1,-1]
        rows[:,:3] += np.array(at)[[0,2,1]]*.01


def guitar():
    m = Prop('dev_guitar')
    edge = [(0,-24.5),(10,-23),(16.6,-18),(18.35,-11),(16.7,-5),(12.1,2.2),
            (12.6,6.6),(14,12),(12.4,17.4),(7,21.3),(0,22.4)]
    contour = edge+[(-x,y) for x,y in edge[-2::-1]]
    a = np.linspace(0,2*pi,161)
    xy = CubicSpline(np.linspace(0,2*pi,len(contour)),contour,bc_type='periodic')(a)
    # Отверстие деки открыто. Внутри видна нижняя дека.
    center = np.array([0,5])
    ray = xy-center
    direction = ray/np.linalg.norm(ray,axis=1,keepdims=True)
    circle = center+4.25*direction
    def sheet(mat,layers,top=False):
        p = np.stack([np.column_stack([row,np.full(len(a),z)]) for row,z in layers])
        if top:
            uv = (p[:,:,:2]+[22,25])/[44,50]
        else:
            uv = np.stack(np.meshgrid(a/pi,np.linspace(0,.35,len(layers))),2)
        m.patch(mat,p,uv,closed=True)
    sheet('Rose',[(xy*.001,0),(xy*.976,0),(xy*.998,.24),(xy,1),(xy,6.96),
                  (xy*.998,7.23),(xy*.977,7.5)])
    sheet('Coal',[(xy*.994,7.1),(xy*.995,7.3),(circle,7.23),(circle,.55)])
    sheet('Spruce',[(xy*.995,7.48),(circle,7.48)],True)
    sheet('Coal',[(xy*.985,.55),(xy*.001,.55)],True)
    for z in (.5,7.33):
        m.pipe('Cream',np.column_stack([xy,np.full(len(a),z)]),.16,seg=8)
    for r,t,mat in [(4.35,.105,'Rose'),(4.79,.16,'Cream'),(5.1,.19,'Rose'),(5.38,.096,'Brass'),(5.56,.075,'Coal')]:
        m.lathe(mat,[(r-t,7.468),(r+t,7.468),(r+t,7.54),(r-t,7.54)],(0,5,0),seg=96)
    m.box('Rose',(0,38.5,6.12),(5.1,37.8,4.12),1.85)
    m.box('Rose',(0,23,4.55),(5.44,6.4,6.2),1.36)
    m.box('Coal',(0,33.6,8.16),(5.24,46.6,1.04),.26)
    m.box('Rose',(0,64.35,7.29),(6.1,15.2,2.12),.86)
    m.box('Rose',(0,-8,7.94),(16.7,3.8,.99),.46)
    m.box('Cream',(0,-7.2,8.68),(7.2,.46,.63),.18)
    m.box('Cream',(0,56.6,8.68),(5.16,.52,.65),.14)
    for i in range(1,21):
        y = 63.8*2**(-i/12)-7.2
        m.box('Tin',(0,y,8.72),(5.19,.15,.13),.06)
        if i in (3,5,7,9,12,15):
            m.pin('Cream',0,y+.87,8.54,.21)
    for side in (-1,1):
        for i in range(3):
            y = 59.65+i*4.68
            m.pin('Tin',side*2.15,y,8.35,.62)
            m.axis('Steel',[(.26,0),(.26,1.3)],(side*3-0.65,y,7.38),'x')
            m.box('Cream',(side*4.17,y,7.38),(1.2,2.1,1.5),.55)
            x = side*(2.5-i)*.98
            m.pin('Cream',x,-8.59,8.44,.27)
            m.pipe('Steel' if side==1 else 'Brass',[(x,-8.59,8.62),(x,-7.2,9.04),
                   (x*.78,56.6,9.04),(side*2.15,y,8.57)],.052 if side==1 else .068,seg=6)
    m.save()


def food():
    m = Prop('dev_bred')
    t,a = np.meshgrid(np.linspace(-.5*pi+.003,.5*pi-.003,115),np.linspace(0,2*pi,121),indexing='ij')
    power = lambda v: np.sign(v)*abs(v)**.74
    x = 5*power(cos(a))*cos(t)**.63
    y = 8.86*power(sin(t))
    z = 2.73+2.67*power(sin(a))*cos(t)**.61
    cuts = sum(np.exp(-((y+.53*x-k)/.49)**2) for k in (-5.3,-1.7,1.9,5.5))
    z += np.maximum(sin(a),0)*cos(t)*(.12*cos(x*2+y)-.6*cuts)
    p = np.stack([x-4.8,y-1.6,z],2)
    uv = np.stack([a/(2*pi),t/pi+.5],2)
    m.patch('Loaf',p,uv,reverse=True,closed=True)
    m.save()
    m = Prop('dev_kolbasa')
    m.axis('Casing',[(.02,-14.65),(.64,-14.6),(.63,-13.6),(1.94,-13.25),
                    (2.91,-12.5),(3.25,-11.3),(3.23,-4),(3.27,5),(3.22,7.22)],
           (0,0,3.28),'y')
    m.axis('Salami',[(3.22,7.22),(3.12,7.41),(0,7.41)],(0,0,3.28),'y')
    m.axis('Flour',[(.74,-14.28),(.74,-13.76)],(0,0,3.28),'y')
    # Срез обращён к краю стола. На срезе плоская развёртка.
    face = m.data['Salami'][0][0]
    face[:,6:8] = face[:,:2]/.117+.28
    face[:,8:11] = np.cross([0,1,0],face[:,3:6])
    face[:,8:11] /= np.linalg.norm(face[:,8:11],axis=1,keepdims=True)
    face[:,11] = 1
    for parts in m.data.values():
        for rows,_ in parts:
            rows[:,[0,2,3,5,8,10]] *= -1
            rows[:,2] -= .07
    m.save()
    for key,r,h,label in [('dev_drink_stalker',3.76,17.89,'Fizz'),('dev_conserv',6.9,6,'Beef')]:
        m = Prop(key)
        drink = label=='Fizz'
        top = r-.52 if drink else r
        low,high = (1.35,h-1.66) if drink else (.48,h-.48)
        m.lathe('Tin',[(0,.25),(r-.76,.25),(r-.54,0),(r-.32,.05),(r,.39),(r,low),
                       (r,high),(top-.08,h-.41),(top-.1,h-.26),(0,h-.26)])
        m.lathe(label,[(r+.018,low),(r+.018,high)])
        ring(m,'Steel',top-.12,h-.15,.15)
        ring(m,'Tin',r-.14,.28,.14)
        if drink:
            m.lathe('Iron',[(1.05,0),(0,0)],(0,-1.38,h-.23),(.86,1))
            ring(m,'Tin',2.62,h-.23,.074)
        else:
            for radius in (2.7,3.2,4.72,5.8):
                ring(m,'Tin',radius,h-.25,.104)
        s = 1 if drink else 1.5
        a = np.linspace(0,2*pi,41)
        m.pipe('Steel',np.stack([.71*s*cos(a),s*(.86+.94*sin(a)),a*0+h-.12],1),.124*s,seg=8)
        m.pin('Tin',0,0,h-.27,.28*s)
        m.save()


def cushion(m,mat,center,radii,compressed=False):
    a,t = np.meshgrid(np.linspace(0,2*pi,81),np.linspace(-pi/2+.004,pi/2-.004,41))
    def soft(v):
        return np.sign(v)*abs(v)**.56
    x = soft(cos(a)*cos(t))
    y = soft(sin(a)*cos(t))
    z = soft(sin(t))
    fold = .026*sin(15*a+4*t)*cos(t)+.018*cos(23*a+7*t)*cos(t)
    pinch = .095*np.exp(-((abs(x)-.54)/.13)**2) if compressed else 0
    q = np.stack([x*(1+fold),y*(1+fold-pinch),z*(1+fold-pinch)],2)
    uv = np.stack([a/(2*pi),t/pi+.5],2)
    m.patch(mat,q*radii+center,uv,closed=True)


def buckle(m,x,y,z,width):
    for s in (-1,1):
        m.box('Tin',(x+s*width/2,y,z),(.32,3.8,.4),.14)
        m.box('Tin',(x,y+1.75*s,z),(width,.35,.4),.14)
    m.box('Iron',(x,y,z+.08),(width,.35,.4),.13)


def packs():
    m = Prop('dev_rukzak')
    cushion(m,'Canvas',(0,0,7.44),(15.4,22,7.44),True)
    cushion(m,'Canvas',(0,12,14.4),(14.6,10.6,4.78),True)
    for s in (-1,1):
        cushion(m,'Canvas',(s*15.3,-4,7),(3.68,12,5))
        cushion(m,'Canvas',(s*15.33,4,8),(3.72,5,5))
        cushion(m,'Canvas',(s*6.86,-8,13.16),(6.1,10.3,4.48))
        cushion(m,'Web',(s*6.86,-3,16.3),(6.18,5,1.63))
        x = s*7.7
        m.box('Web',(x,-10.65,17.74),(2.32,12.4,.51),.21)
        m.box('Leather',(x,-11.3,18.03),(1.6,6,.24),.1)
        buckle(m,x,-8.7,18.16,2.77)
        m.box('Web',(x,11.4,18.66),(2.85,15.2,.56),.25)
        buckle(m,x,7.2,19,3.13)
        m.box('Leather',(x,19,17.4),(2.87,2.9,2.85),.54)
        m.box('Leather',(x,4.45,17.18),(2.8,2,2.7),.38)
        m.box('Web',(x,-16.55,16.3),(2.34,1.3,3.4),.41)
        m.pipe('Web',[(s*10,16,5),(s*16,13,3),(s*17.2,1,1.54),
                      (s*15,-14,1.55),(s*8,-20,4)],1.46)
    m.pipe('Leather',[(-6,18,8),(-5,23,9),(-3,24,9),(3,24,9),(5,23,9),(6,18,8)],.94)
    m.save()

    m = Prop('item_sleepbag')
    a,z = np.meshgrid(np.linspace(0,2*pi,97),np.linspace(0,42.4,85))
    r = 14.43+.38*sin(9*a+.16*z)+.26*sin(5*a-.24*z)+.12*cos(z*.76+4*a)
    r -= 1.1*np.exp(-((abs(z-21.2)-12)/2.8)**2)
    p = np.stack([r*cos(a),r*sin(a),z],2)
    m.patch('Wool',p,np.stack([a/(2*pi),z/43],2),closed=True)
    m.lathe('Web',[(0,0),(14.54,0),(14.66,1.7)])
    m.lathe('Wool',[(14.52,41.4),(14.53,42.4),(14,42.78),(0,42.78)])
    a = np.linspace(0,7*pi,185)
    r = 1.24+.56*a
    m.pipe('Web',np.stack([r*cos(a),r*sin(a),42.65+.05*sin(a*3)],1),.55,seg=9)
    for z in [9.2,33.2]:
        m.lathe('Web',[(13,z-2),(14.42,z-1.83),(14.52,z+1.83),(13,z+2)])
        m.box('Iron',(0,14.55,z),(5,1.2,4.41),.45)
        m.box('Web',(0,15.11,z),(2.8,.37,4.2),.15)
    m.save()


def tools():
    m = Prop('tiski')
    m.lathe('BluePaint',[(0,0),(11,0),(11.3,.57),(11.3,1.93),(10.8,2.42),(8,2.42),
                         (7.5,3.49),(7.5,5.75),(6.8,6),(0,6)],(0,-1.7,0))
    ring(m,'Iron',7.54,3.4,.35)
    for s in (-1,1):
        m.box('BluePaint',(s*10.88,-1,1.12),(6.2,6.6,2.24),.57)
        m.lathe('Steel',[(1.47,0),(1.47,1.06),(1.29,1.3),(0,1.3)],(s*11.7,-1,2.24),seg=6)
    m.box('BluePaint',(0,-3.3,9),(13.8,15.3,9),1.43)
    m.box('BluePaint',(0,-7.3,14),(12.3,7.9,10),1.24)
    m.box('Tin',(0,-8.1,19.1),(12.4,8.35,1.38),.39)
    m.box('Iron',(0,8.7,9.3),(8.4,22.4,6.7),.54)
    for s in (-1,1):
        y = 6.2+s*5.25
        m.box('BluePaint',(0,y,17.15),(11.6,7.48,15.43),1.82)
        m.box('BluePaint',(0,y,24.15),(17.6,8.3,6.4),1.07)
        m.box('Iron',(0,y-s*3.47,27.15),(18,1.68,4.38),.31)
        m.box('Steel',(0,y-s*3.47,29.3),(17.87,1.68,.38),.12)
    m.axis('BluePaint',[(5,0),(5,4.3),(4.5,5.2),(0,5.2)],(0,13.7,9.2),'y')
    m.axis('Steel',[(2.29,0),(2.29,2.1),(3.7,2.4),(3.7,6),(3.13,6.6),(0,6.6)],(0,18.9,9.2),'y')
    m.lathe('Tin',[(0,-14),(1.64,-14),(1.72,-12.7),(.84,-12.1),(.84,18.4),
                   (1.67,18.9),(1.67,20.2),(0,20.2)],(0,23,0),seg=24)
    m.save()

    for key,w,d,h,mat in [('dev_instrument_1',42.8,27.4,20.2,'RedPaint'),
                          ('box_metall_01',47.9,41.8,22.28,'Drab'),
                          ('item_sewingkit',27.3,16,6.18,'BluePaint')]:
        m = Prop(key)
        small = key=='item_sewingkit'
        scale = .42 if small else 1
        z = h*.69
        m.box(mat,(0,0,z/2),(w-.6,d-.6,z),1.06*scale)
        m.box(mat,(0,0,(z+h)/2),(w,d,h-z),1.04*scale)
        m.box('Iron',(0,0,z),(w+.11,d+.1,.63*scale),.22*scale)
        for side in (-1,1):
            x = side*w*.319
            m.box('Iron',(x,d/2+.13,z),(4.6*scale,.69*scale,6.68*scale),.27*scale)
            m.box('Tin',(x,d/2+.54*scale,z-.56*scale),(3.15*scale,.64*scale,3.88*scale),.2*scale)
            m.box('Iron',(x,-d/2,z),(5.4*scale,.68*scale,3.36*scale),.26*scale)
            if not small:
                m.box('Iron',(0,side*(d/2-.03),1),(w-.25,.56,1.35),.24)
                for pos in (-1,1):
                    m.box('Iron',(pos*(w/2-1.38),side*(d/2-.16),z*.49),(2.61,.62,z*.97),.25)
                    m.pin('Tin',pos*(w/2-1.53),side*(d/2-1.5),h)
        if key=='dev_instrument_1':
            for side in (-1,1):
                m.box('Iron',(side*9.3,0,h),(4.3,5.45,.82))
                m.box('Tin',(side*9.3,0,h+2.88),(1.45,2.77,5.9),.43)
                m.box(mat,(0,side*7.64,h),(32,1.5,.9))
            m.box('Coal',(0,0,h+5.64),(19.9,3.43,2.82),1.26)
            m.box('Iron',(0,d/2+.03,z*.54),(9,.5,4.6),.2)
            m.box('Tin',(0,d/2+.31,z*.54),(8,.18,2.45),.07)
        if key=='box_metall_01':
            for side in (-1,1):
                m.box('Iron',(0,side*9,h),(w-3,2.8,.5),.22)
        m.save()
    m = Prop('dev_harmonica')
    m.box('Rose',(8.5,0,0),(16.9,3.76,1.2),.26)
    for s in (-1,1):
        m.box('Tin',(8.5,0,s*.87),(16.97,4,.86),.36)
        for x in (1,16):
            m.pin('Iron',x,0,1.21,.23)
    for i in range(10):
        m.box('Coal',(1.58+i*1.54,1.88,0),(1.12,.15,.86),.065)
    m.save()


if __name__=='__main__':
    guitar()
    food()
    packs()
    tools()
