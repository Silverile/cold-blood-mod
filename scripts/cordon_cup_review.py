"""Одинаковая камера, освещение и материал для трёх состояний кружки."""
import moderngl as gl
import numpy as np
from PIL import Image
from cordon_cup import original, refine, unit, DEST, ROOT, save

VERT = """#version 330
in vec3 pos, normal;
in vec2 uv;
out vec3 N,P;
out vec2 st;
uniform mat3 axes;
void main(){
    vec3 q=axes*(pos-vec3(.001,.075,.001));
    gl_Position=vec4(q*vec3(8.7,8.7,-5.),1.);
    N=normal; P=pos; st=uv;
}"""

FRAG = """#version 330
in vec3 N,P;
in vec2 st;
uniform vec3 eye;
uniform sampler2D diffuse;
out vec4 outColor;
void main(){
    vec3 n=normalize(N);
    vec3 r=reflect(-eye,n);
    vec3 albedo=pow(texture(diffuse,st).rgb,vec3(2.2));
    vec3 l=normalize(vec3(-.6,.9,-.45));
    float inner=step(dot(n.xz,P.xz-vec2(.01958,.01644)),-.02)
        *(1.-smoothstep(.057,.061,length(P.xz-vec2(.01958,.01644))));
    float shade=1.-inner*.74*(1.-smoothstep(.025,.16,P.y));
    vec3 lit=albedo*(.48+.65*max(dot(l,n),0.)+.12*n.y);
    float sky=smoothstep(-.4,.65,r.y);
    float spec=pow(max(0.,dot(r,normalize(vec3(-.9,.26,-.35)))),12.);
    float edge=pow(1.-clamp(dot(n,eye),0.,1.),4.);
    vec3 env=(.048*sky+.14*spec+.09*edge)*vec3(.9,.96,1.);
    outColor=vec4(pow((lit+env)*shade,vec3(1./2.2)),1.);
}"""


def main():
    source = original()
    trial = refine(source)
    DEST.mkdir(exist_ok=True)
    save(trial,DEST/'CupTrial.glb')
    ctx = gl.create_standalone_context(require=330)
    ctx.enable(gl.DEPTH_TEST)
    shader = ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    eye = unit(np.array([.48,.46,-.84]))
    right = unit(np.cross(eye,[0,1,0]))
    shader['axes'].write(np.array([right,np.cross(right,eye),eye]).T.astype('f4').tobytes())
    shader['eye'].value = tuple(eye)
    w = 960
    fb = ctx.simple_framebuffer((w,w))
    aa = ctx.simple_framebuffer((w,w),samples=4)
    for name,data,texture in [('original',source,'source'),('color',source,'BaseColor'),
                              ('profile',trial,'BaseColor')]:
        with Image.open(ROOT/(texture+'.png')) as im:
            tex = ctx.texture(im.size,3,im.convert('RGB').tobytes(),alignment=1)
        tex.build_mipmaps()
        tex.use()
        _,p,n,uv,f = data
        vertices = np.column_stack((p,n,uv))[f.ravel()]
        buf = ctx.buffer(vertices.astype('f4').tobytes())
        vao = ctx.vertex_array(shader,[(buf,'3f 3f 2f','pos','normal','uv')])
        aa.use()
        aa.clear(.153,.169,.18)
        vao.render()
        ctx.copy_framebuffer(fb,aa)
        frame = Image.frombytes('RGB',fb.size,fb.read(),'raw','RGB',0,-1)
        frame.save(DEST/(name+'.png'))
        for resource in (vao,buf,tex):
            resource.release()
        print(name,len(f),np.ptp(p,axis=0)*1000)
    (DEST/'index.html').write_text("""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cold Blood · Кружка</title>
<style>body{background:#171b1c;color:#ebe6d9;font:16px system-ui;margin:2vw auto;width:min(94vw,960px)}
button{padding:10px;font:inherit;border:0;border-radius:4px;cursor:pointer;background:#32393b;color:inherit}
button.active{background:#d6bb84;color:#16191a}img{width:100%;display:block;cursor:pointer}p{color:#b7c1bc}
nav{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}</style>
<h2>Кружка · сравнение</h2><nav><button>1 · Исходник</button><button>2 · Новая текстура</button>
<button>3 · Текстура и форма</button></nav>
<img src="profile.png" alt="Кружка в одном ракурсе">
<p>Щелчок по кадру переключает варианты. Клавиши 1–3 выбирают кадр.
Камера, свет и шейдер OpenGL одинаковые. Первые две модели содержат 144 треугольника, третья — 5 328.</p>
<script>
const frames=['original.png','color.png','profile.png'], img=document.querySelector('img'),
buttons=[...document.querySelectorAll('button')];let current=2;
function show(i){current=i;img.src=frames[i];buttons.forEach((b,j)=>b.classList.toggle('active',i===j))}
buttons.forEach((b,i)=>b.onclick=()=>show(i));img.onclick=()=>show((current+1)%3);
document.onkeydown=e=>{if(/^[123]$/.test(e.key))show(+e.key-1)};show(2)
</script></html>""",'utf8')


if __name__ == '__main__':
    main()
