#version 330
// Развёртка в метрах. Покрытие, окисел и металл используют общую маску износа.
uniform sampler2D ivory;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 orm;
layout(location=2) out vec4 relief;
const float texel=1./2048.;
float hash(vec2 p){
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    a+=dot(a,a.yzx+19.19);
    return fract((a.x+a.y)*a.z);
}
float noise2(vec2 p){
    vec2 i=floor(p),t=fract(p);
    t=t*t*(3.-2.*t);
    return mix(mix(hash(i),hash(i+vec2(1,0)),t.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),t.x),t.y);
}
float fb(vec2 p){
    return .46*noise2(p)+.28*noise2(p*2.13)+.17*noise2(p*4.38)+.09*noise2(p*9.15);
}
struct Surface {vec3 color;vec3 masks;float h;};
Surface sampleSurface(vec2 uv){
    bool wall=uv.y<.8;
    bool outer=uv.y<.402;
    bool grip=!wall && uv.x>.42;
    vec2 q=uv;
    float down=0.;
    if(wall){
        float u=(uv.x-.02)/.96;
        down=(uv.y-(outer?.02:.42))/.36;
        // Шов спрятан под ручкой. Координаты фактуры непрерывны на переходе.
        q=vec2(fract(u+.5)-.5,down*.39);
    }
    vec2 g=q*vec2(1.63,1.64)+vec2(.57,.13);
    vec3 raw=textureLod(ivory,g,0.).rgb;
    float fine=noise2(q*1300.);
    float speck=fb(q*440.);
    float clouds=fb(q*11.);
    float stains=fb(q*54.+clouds*2.);
    float rim=wall?abs(down):1.;
    float foot=wall?abs(1.-down):1.;
    float edge=max(1.-smoothstep(.004,.045,rim),1.-smoothstep(.007,.07,foot));
    if(grip)edge=.62*pow(abs(sin((uv.y-.824)*41.)),10.);
    float damage=.44*fb(q*80.)+.24*speck+.18*fine+.14*stains+.30*edge;
    // Удары о кромку и потёртости у основания затрагивают все карты.
    float flakes = .68*fb(q*vec2(35.,48.))+.18*stains+.14*speck;
    float lower = 1.-smoothstep(.0,.18,foot);
    float upper = 1.-smoothstep(.0,.12,rim);
    damage=max(damage,flakes+.255*upper+.219*lower+.03*fine);
    float etch=max(damage,.98-raw.g*.9);
    float chip=smoothstep(.807,.867,etch);
    float rust=smoothstep(.72,.825,etch)*(1.-chip*.88);
    float dirt=clamp(.36*clouds+.24*stains+.28*edge+.17*(1.-fine),0.,1.);
    float soot=lower*smoothstep(.22,.74,.5*stains+.5*clouds);
    float tea=wall&&!outer?smoothstep(.06,.17,down)*(.16+.27*stains)+
        .23*exp(-abs(down-.165-.013*clouds)*320.):0.;
    if(!wall&&!grip)tea=.36;
    float wave=.002*(stains-.5)+.003*sin(q.x*18.85);
    float blue=wall?1.-smoothstep(.044,.047,down+wave):0.;
    if(wall&&outer){
        blue=max(blue,.86*(1.-smoothstep(.004,.0055,abs(down+.6*wave-.106))));
        blue=max(blue,.86*(1.-smoothstep(.0012,.0023,abs(down+.6*wave-.121))));
    }
    vec3 cream=raw*vec3(.923,.94,.96)*(.93+.1*clouds+.045*fine);
    vec3 cobalt=vec3(.095,.185,.238)*(.65+.55*stains+.24*fine)*raw;
    vec3 color=mix(cream,cobalt,blue);
    color*=1.-vec3(.17,.21,.23)*dirt-vec3(.22,.44,.6)*tea;
    color*=1.-soot*vec3(.68,.77,.82);
    color=mix(color,vec3(.37,.185,.079)*(.6+speck),rust);
    color=mix(color,vec3(.29,.284,.27)*(.62+.62*speck),chip);
    float rough=.153+.21*dirt+.105*stains+.09*(fine-.5)+.22*tea-.046*blue+.24*soot;
    rough=mix(rough,.82,rust);
    rough=mix(rough,.42+.23*stains,chip);
    float occlusion=1.-.19*chip-.11*rust;
    if(wall&&!outer)occlusion*=1.-.42*pow(clamp(down,0.,1.),2.);
    float height=.085*fine+.12*speck+.65*(raw.g-.8)+.22*stains-.89*chip-.19*rust;
    return Surface(color,vec3(occlusion,rough,chip),height);
}
void main(){
    vec2 uv=gl_FragCoord.xy*texel;
    Surface m=sampleSurface(uv);
    vec2 d=vec2(texel,0.);
    float x=sampleSurface(uv-d).h-sampleSurface(uv+d).h;
    float y=sampleSurface(uv-d.yx).h-sampleSurface(uv+d.yx).h;
    paint=vec4(m.color,1.);
    orm=vec4(m.masks,1.);
    relief=vec4(normalize(vec3(x,y,1.7))*.5+.5,1.);
}
