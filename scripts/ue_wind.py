"""Ветер и отделка крон. Исходные материалы YardCordon не изменяются."""
import unreal as u
from ue_house_surfaces import ED, ML, TOOLS, save, texture

WAVE = """
float2 p=P.xy*.01;
float2 st=(p+float2(41,16))/float2(96,52);
float zone=1-smoothstep(.42,.50,max(abs(st.x-.5),abs(st.y-.5)));
float h=max(0.,P.z*.01-(Texture2DSampleLevel(Land,LandSampler,clamp(st,.002,.998),0).r*16.-8.));
float along=dot(p,float2(.91,.42));
float across=dot(p,float2(-.42,.91));
float time=T*.97-along*.21+.37*sin(across*.4);
float gust=.46+.44*sin(time)+.19*sin(2.17*time+.27*across);
float wave=sin(time*2.35+.3*across)+.37*sin(4.3*time+across);
float small=sin(7.8*T-dot(p,float2(2.2,1.3)))+.42*sin(T*12.+p.y*4.);
float flutter=sin(T*14.1+dot(P,float3(.08,-.09,.12)));
float2 dir=float2(.91,.42)+float2(-.42,.91)*(.17*wave+.13*sin(time*.8));
float stem=smoothstep(.03,1.4,h);
float canopy=smoothstep(1.7,12.,h);
float force=(.36+gust*.66)*(.66+wave*.54);
float sway=(stem*4.7+canopy*19.)*force;
float tip=0.;
BODY
return zone*float3(dir*sway+float2(.58,-.54)*tip,tip*.52-.017*abs(sway));
"""
MOTION = {
    'wood':'sway*=smoothstep(1.4,6.,h)*.59;',
    'crown':'tip=stem*(small*1.4+flutter*.5)*(.61+gust);',
    'spray':'tip=stem*(small*1.4+flutter*(.5+UV.y*1.3))*(.61+gust);',
    'shrub':'sway=smoothstep(.01,.87,h)*(force*9.+small*1.35); tip=flutter*.56*stem;',
    'grass':'''float w=saturate(UV.y); w*=w;
sway=w*(force*11.+small*2.5)*smoothstep(.0,.32,h);
tip=w*(flutter*.63+small*.72)*smoothstep(.0,.15,h);'''
}


def material(root,src,key,mode,tex,cut=False):
    name = 'M_Gale_'+key
    path = root+'/Shaders/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,root+'/Shaders',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    if cut:
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        m.set_editor_property('opacity_mask_clip_value',.46)
    leaf = mode!='wood' and key!='Twig'
    if leaf:
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    def node(kind,x,y,**attrs):
        e = ML.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in attrs.items():
            e.set_editor_property(k,v)
        return e
    def output(expr,pin,channel=''):
        if not ML.connect_material_property(expr,channel,getattr(u.MaterialProperty,'MP_'+pin)):
            raise RuntimeError(pin)
    def custom(code,pins,y):
        args = []
        for k in pins:
            a = u.CustomInput()
            a.set_editor_property('input_name',k)
            args.append(a)
        result = node('Custom',-410,y,inputs=args,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        for k,expr in pins.items():
            if not ML.connect_material_expressions(expr,'',result,k):
                raise RuntimeError(k)
        return result
    pos = node('WorldPosition',-1300,300)
    uv = node('TextureCoordinate',-1300,500)
    land = node('TextureObject',-1300,700,texture=texture(src,root,'Ground_ORM'),
                sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    clock = node('Time',-1300,900)
    output(custom(WAVE.replace('BODY',MOTION[mode]),dict(P=pos,T=clock,Land=land,UV=uv),450),'WORLD_POSITION_OFFSET')
    rgb = node('TextureSample',-1300,-780,texture=tex)
    if cut:
        output(rgb,'OPACITY_MASK','A')
    color = rgb
    if mode=='wood':
        bark = node('TextureSample',-1060,-420,texture=texture(src,root,'Rind_BC'))
        normal = node('TextureSample',-1060,-175,texture=texture(src,root,'Rind_N'),
                      sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        tile = node('TextureCoordinate',-1560,-320,u_tiling=2.,v_tiling=1.6)
        for e in (bark,normal):
            if not ML.connect_material_expressions(tile,'',e,'UVs'):
                raise RuntimeError(key)
        zone = 'float w=1-smoothstep(39.,53.,length((P.xy*.01-float2(7,10))*float2(1.,1.35)));'
        color = custom(zone+"""
float moss=saturate(.6-P.z*.002+.25*sin(P.x*.037+sin(P.y*.13)));
return lerp(Old,Detail*lerp(float3(1.,1.,1.),float3(.56,.74,.46),moss)*(.64+Old*2.),w);
""",dict(P=pos,Old=rgb,Detail=bark),-690)
        output(custom(zone+'return normalize(lerp(float3(0,0,1),N,w));',dict(P=pos,N=normal),-240),'NORMAL')
    if leaf:
        if cut:
            color = custom("""
float a=.5+.5*sin(P.x*.026+sin(P.z*.051)+P.y*.014);
float3 muted=lerp(Base,dot(Base,float3(.28,.6,.12)).xxx,.38);
return muted*lerp(float3(.84,.9,.72),float3(1.48,1.09,.65),a);
""",dict(Base=rgb,P=pos),-630)
        else:
            m.set_editor_property('tangent_space_normal',False)
            output(node('Constant3Vector',-410,-260,constant=u.LinearColor(0,0,1,1)),'NORMAL')
        output(color,'SUBSURFACE_COLOR')
    output(color,'BASE_COLOR')
    output(node('Constant',-410,50,r=.86),'ROUGHNESS')
    ML.recompile_material(m)
    save(m)
    return m


def apply(root,src,meshes,actors):
    cache = {}
    changed = []
    def shader(key,mode,tex,cut=False):
        if key not in cache:
            cache[key] = material(root,src,key,mode,tex,cut)
        return cache[key]
    def dress_shoots(actor):
        c = actor.get_component_by_class(u.StaticMeshComponent)
        for i,slot in enumerate(c.get_materials()):
            k = slot.get_name().removeprefix('M_')
            c.set_material(i,shader(k,'spray',texture(src,root,k+'_BC')))
            changed.append(k)
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith('WindDetail_'):
            if not actors.destroy_actor(a):
                raise RuntimeError(label)
        elif label in ('YardDetail_Weeds','YardDetail_Thicket'):
            # Трава и кусты используют общие текстуры, но разную привязку к корням.
            c = a.get_component_by_class(u.StaticMeshComponent)
            mode = 'grass' if label.endswith('Weeds') else 'shrub'
            for i,slot in enumerate(c.get_materials()):
                k = slot.get_name().split('_')[-1]
                tex = texture(src.parent/'Yard',root,k+'_BC')
                c.set_material(i,shader(mode+'_'+k,mode,tex))
                changed.append(mode)
        elif label in ('Visual_CBCordon_06','Visual_CBCordon_17','Visual_CBCordon_21','Visual_CBCordon_26'):
            c = a.get_component_by_class(u.StaticMeshComponent)
            for i,slot in enumerate(c.get_materials()):
                k = slot.get_name().removeprefix('M_Gale_')
                if '_trees_trees_vetka' in k:
                    mode = 'crown'
                elif '_trees_trees_bark_a_' in k or '_trees_trees_dub_bark' in k:
                    mode = 'wood'
                else:
                    continue
                orig = ED.load_asset('/Game/LocalOnly/CBCordon/Visual/CBCordon/Materials/'+k)
                tex = ML.get_material_instance_texture_parameter_value(orig,'BaseColorTexture')
                if not tex:
                    raise RuntimeError(k)
                c.set_material(i,shader(k,mode,tex,mode=='crown'))
                changed.append(mode)
    for k,mesh in meshes.items():
        a = actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
        a.set_actor_label('WindDetail_'+k)
        a.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name('NoCollision')
        dress_shoots(a)
    if not {'wood','crown','grass','shrub','Twig'}.issubset(changed):
        raise RuntimeError(str(changed))
    u.log('CB_WIND_ASSIGN '+str({k:changed.count(k) for k in set(changed)}))
    return changed
