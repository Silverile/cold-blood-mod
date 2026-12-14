"""Бесшовные материалы для архитектуры и деревьев Cold Blood."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(r'F:\ColdBlood\Assets\Pilot\VillageDetail')
N = 2048


def build(ash=False):
    dest = OUT.with_name('Ash') if ash else OUT
    dest.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(814)
    y,x = np.indices((N,N), dtype=np.float32)/N

    def noise(w,h):
        field = rng.normal(size=(h,w)).astype(np.float32)
        def axis(t,size):
            f = t*size
            i = f.astype(np.int32)
            t = f-i.astype(np.float32)
            return i, (i+1)%size, t*t*(3-2*t)
        a,b,v = axis(y,h)
        c,d,u = axis(x,w)
        return (field[a,c]*(1-u)+field[a,d]*u)*(1-v)+(field[b,c]*(1-u)+field[b,d]*u)*v

    def save(name, color, height, roughness, strength):
        def write(suffix, data):
            Image.fromarray(np.clip(data,0,255).astype('uint8')).save(
                dest/(name+suffix+'.png'),compress_level=2)
        write('_C',color)
        write('_R',roughness*255)
        slope = [(np.roll(height,1,k)-np.roll(height,-1,k))*strength for k in (1,0)]
        n = np.stack(slope+[np.ones_like(height)],axis=-1)
        n /= np.linalg.norm(n,axis=2,keepdims=True)
        write('_N',127.5*(1+n))
        print(name,flush=True)

    def rgb(value, tint):
        return value[:,:,None]*np.array(tint,dtype=np.float32)

    cloud = noise(6,7)*.5+noise(17,21)*.25+noise(80,100)*.18
    grain = noise(640,512)*.14+rng.normal(0,.085,(N,N)).astype(np.float32)
    rings = np.sin(2*np.pi*(x*67+noise(7,4)*2+noise(36,8)*.37))
    wood = .84+.11*rings+.16*noise(224,10)+.09*noise(400,60)+grain*.5
    split = np.maximum(0,noise(220,6)-1.38)
    wood -= .3*split
    if ash:
        # Серый выветренный слой, вымытые волокна, потёки и мокрые пятна.
        rot = np.clip(.38+cloud*.31+noise(44,7)*.23+grain*.72,0,1)
        aged = np.maximum(.09,wood*(1-.69*rot)-split*.22)
        save('Oak',rgb(aged,[106,101,88]),aged-rot*.33,.78-.38*rot,1.35)
        remnant = np.clip(8*(noise(28,5)*.24+cloud+grain-.65),0,1)
        save('Sill',rgb(aged*(1-remnant),[118,107,91])+rgb(aged*remnant,[88,102,93]),
             aged+remnant*.23,.73-.21*rot,1.2)
        rust = np.clip((cloud+.28*noise(48,6)+grain)*2+.22,0,1)
        save('Oxide',rgb((1-rust)*(.85+grain),[67,68,64])+rgb(rust*(1+grain),[92,56,37]),
             grain+rust*.42,.36+.37*rust,.89)
        weave = np.sin(2*np.pi*x*440)*np.sin(2*np.pi*y*420)
        save('Canvas',rgb(.83+cloud*.23+grain*.32+weave*.04,[77,79,63]),
             grain+.1*weave+rot*.42,.68-.3*rot,.52)
        save('Slate',rgb(.78+cloud*.29+grain,[83,85,81]),grain+cloud,.48+.16*cloud,.65)
        save('Mud',rgb(.74+cloud*.34+grain,[60,52,43]),grain+cloud,.39+.26*cloud,.75)
        sky = sum(noise(6*2**i,9*2**i)*.56**i for i in range(7))
        value = np.clip(153+sky*21+32*y,63,218)
        Image.fromarray(rgb(value,[.92,.97,1]).astype('uint8')).save(dest/'Stratus.png')
        return
    paint = np.clip((cloud+.3*wood+.14*noise(80,54)+grain*.6)*9,0,1)
    save('Sill',rgb(wood*paint,[71,113,113])+rgb(wood*(1-paint),[140,114,82]),
         wood+paint*.24,.86-.24*paint+.04*grain,1.05)
    save('Oak',rgb(wood+.12*cloud,[146,116,82]),wood-split*.37,.8+.11*cloud,1.1)
    patina = np.clip(6*(cloud+.15*noise(25,4)+grain-.12),0,1)
    save('Oxide',rgb((1-patina)*(.88+grain),[81,86,87])+rgb(patina*(1+grain),[133,68,34]),
         grain+.3*patina,.52+.34*patina+.12*grain,.62)
    save('Slate',rgb(.85+cloud*.27+grain,[110,119,124]),grain+cloud,.77+cloud*.08,.55)
    bark = noise(50,9)*.35+noise(105,17)*.23+noise(220,80)*.14+grain
    grooves = np.clip((bark-.2)*2.8,0,1)
    save('Bark',rgb(.83+cloud*.18-.57*grooves+.17*rings+grain,[114,97,77]),
         -grooves+grain+.1*rings,.85+grain*.08,1.8)
    fleck = np.clip((noise(7,130)+grain-1.25)*3,0,1)
    save('Birch',rgb(1+grain*.5-fleck*.8+cloud*.17,[177,172,151]),
         grain-.4*fleck,.79+grain*.08,.89)


if __name__ == '__main__':
    import sys
    build('--ash' in sys.argv)
