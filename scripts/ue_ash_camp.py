"""Вариант деревни у существующего очага между спусками."""
import sys
from pathlib import Path
import unreal as u

sys.path.insert(0,str(Path(__file__).parent))
from ue_village_detail import ED, ML, TOOLS, ACTORS, LEVEL, inputs, material, save
sys.path.pop(0)
ROOT = '/Game/LocalOnly/CBAshCordon'
MAP = ROOT+'/AshCordon'
SOURCE = Path(r'F:\ColdBlood\Assets\Pilot\Ash')


def surface(key, color, sky=None, wet=False):
    name = 'M_Ash'+key
    path = ROOT+'/PBR/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,ROOT+'/PBR',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    def node(cls,x,y,**kwargs):
        n = ML.create_material_expression(m,getattr(u,'MaterialExpression'+cls),x,y)
        for k,v in kwargs.items():
            n.set_editor_property(k,v)
        return n
    def output(expr,pin):
        if not ML.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+pin)):
            raise RuntimeError(pin)
    def link(a,b,pin):
        if not ML.connect_material_expressions(a,'',b,pin):
            raise RuntimeError(pin)
    rgb = node('Constant3Vector',-770,-200,constant=u.LinearColor(*color,1))
    if key=='Flame':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
        code = """
        float2 p = float2(frac(Coord.x)-.5, Coord.y);
        float t = Seconds + floor(Coord.x)*3.41;
        float2 q = p*float2(7.5,4.2) - float2(t*.28,t*2.7);
        float n=0, amp=.51;
        for(int octave=0;octave<4;octave++) {
            float2 i=floor(q), f=frac(q);
            f=f*f*(3.-2.*f);
            float4 k=dot(i,float2(17.,53.))+float4(0.,17.,53.,70.);
            float4 z=frac(sin(k)*43758.54);
            n+=amp*lerp(lerp(z.x,z.y,f.x),lerp(z.z,z.w,f.x),f.y);
            q=q*2.02+float2(17.2,t*.72);
            amp*=.49;
        }
        float x=p.x+(n-.55)*p.y*.48-.065*p.y;
        float hot=saturate(n*1.35+.25-p.y*1.94-abs(x)*1.46);
        float edge=saturate((.497-abs(p.x))*19.)*saturate(p.y*44.);
        float3 fire=float3(5.2,.43,.018)*hot*hot+float3(4.,2.,.18)*pow(hot,5.);
        float smoke=.075*smoothstep(.35,.76,n)*saturate(1.-abs(x)*2.9)*p.y*(1.-p.y);
        return (fire+smoke)*edge;
        """
        params=[]
        for pin in ('Coord','Seconds'):
            param=u.CustomInput()
            param.set_editor_property('input_name',pin)
            params.append(param)
        fx=node('Custom',-310,0,inputs=params,code=code,
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        link(node('TextureCoordinate',-700,50),fx,'Coord')
        link(node('Time',-700,240),fx,'Seconds')
        output(fx,'EMISSIVE_COLOR')
        output(node('Constant',-280,350,r=.85),'OPACITY')
    elif wet:
        output(rgb,'BASE_COLOR')
        output(node('Constant',-250,200,r=.084),'ROUGHNESS')
    else:
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        mult = node('Multiply',-210,0)
        link(rgb,mult,'A')
        if sky:
            m.set_editor_property('is_sky',True)
            link(node('TextureSample',-650,90,texture=sky),mult,'B')
        else:
            wave=node('Sine',-730,190,period=.31 if key=='Flame' else .79)
            link(node('Time',-1010,190),wave,'Input')
            variation=node('Multiply',-520,120,const_b=.36)
            link(wave,variation,'A')
            bias=node('Add',-370,120,const_b=1.)
            link(variation,bias,'A')
            link(bias,mult,'B')
        output(mult,'EMISSIVE_COLOR')
    ML.recompile_material(m)
    save(m)
    return m


def lamp(label,xyz,color,intensity,radius):
    a=ACTORS.spawn_actor_from_class(u.PointLight,u.Vector(*xyz))
    a.set_actor_label(label)
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_light_color(u.LinearColor(*color,1))
    c.set_intensity(intensity)
    c.set_attenuation_radius(radius)
    c.set_source_radius(9.)
    c.set_cast_shadows(label!='OilLantern')


def weather():
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,u.DirectionalLight):
            sun=a.get_component_by_class(u.DirectionalLightComponent)
            a.set_actor_rotation(u.Rotator(roll=0,pitch=-28,yaw=54),False)
            sun.set_light_color(u.LinearColor(.71,.81,.9,1))
            sun.set_intensity(1.16)
            sun.set_editor_property('light_source_angle',12.)
        if isinstance(a,u.SkyLight):
            sky=a.get_component_by_class(u.SkyLightComponent)
            sky.set_intensity(1.16)
            sky.set_light_color(u.LinearColor(.73,.84,.93,1))
        if isinstance(a,u.ExponentialHeightFog):
            fog=a.get_component_by_class(u.ExponentialHeightFogComponent)
            fog.set_fog_density(.098)
            fog.set_fog_height_falloff(.17)
            fog.set_start_distance(430.)
            fog.set_fog_inscattering_color(u.LinearColor(.24,.28,.29,1))
    pp=ACTORS.spawn_actor_from_class(u.PostProcessVolume,u.Vector(0,0,500))
    pp.set_actor_label('AshWeather')
    pp.set_editor_property('unbound',True)
    settings=pp.get_editor_property('settings')
    for key,value in dict(color_saturation=u.Vector4(1.,1.,1.,.61),
                          color_contrast=u.Vector4(1.,1.,1.,1.065),
                          vignette_intensity=.42,bloom_intensity=.35).items():
        settings.set_editor_property('override_'+key,True)
        settings.set_editor_property(key,value)
    pp.set_editor_property('settings',settings)
    lamp('OldDrum',(318,243,53),(1,.205,.026),10.,328.)
    lamp('OilLantern',(366,-68,142),(1,.383,.082),3.7,310.)
    lamp('CellarLeft',(-135,-139,142),(1,.48,.16),.32,157.)
    lamp('CellarRight',(769,-435,136),(1,.41,.13),.62,182.)


def dress(shaders):
    for a in ACTORS.get_all_level_actors():
        label=a.get_actor_label()
        if label.startswith('Detail_CBTree') or label in ('TrunkCollider3','TrunkCollider4'):
            ACTORS.destroy_actor(a)
        elif isinstance(a,u.StaticMeshActor):
            c=a.get_component_by_class(u.StaticMeshComponent)
            for i,mat in enumerate(c.get_materials()):
                name=mat.get_name()
                key=name.removeprefix('M_CB_')
                if key in shaders and key!='Bark':
                    c.set_material(i,shaders[key])
                if label=='CB_FrontBoards' and 'wood_veranda' in name:
                    c.set_material(i,shaders['Oak'])
    for mesh in meshes:
        key=mesh.get_name()
        solid=key in ('Hearth','LeanTo')
        if solid:
            body=mesh.get_editor_property('body_setup')
            body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            save(mesh)
        a=ACTORS.spawn_actor_from_object(mesh,u.Vector(0,0,0))
        a.set_actor_label('Ash_'+key)
        c=a.get_component_by_class(u.StaticMeshComponent)
        c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
        if key in ('Stratus','Heat'):
            c.set_cast_shadow(False)
            c.set_editor_property('affect_distance_field_lighting',False)
        for i,mat in enumerate(c.get_materials()):
            k=mat.get_name().removeprefix('VDetail')
            if k!='Dark':
                c.set_material(i,shaders[k])


if ED.does_asset_exist(MAP):
    raise RuntimeError('Карта уже существует')
textures,meshes=inputs(ROOT,SOURCE,'Camp',(19,6))
shaders={k:material(k,textures,ROOT) for k in ('Sill','Oak','Oxide','Slate','Canvas','Mud')}
shaders.update(Bark=ED.load_asset('/Game/LocalOnly/CBDetailCordon/PBR/M_CB_Bark'),
               Flame=surface('Flame',(1.,1.,1.)),Ember=surface('Ember',(2.,.155,.005)),
               Lamp=surface('Lamp',(6.,2.1,.34)),Water=surface('Water',(.019,.017,.013),wet=True),
               Sky=surface('Sky',(.93,.99,1.),textures['Stratus']))
if not LEVEL.load_level('/Game/LocalOnly/CBDetailCordon/DetailCordon'):
    raise RuntimeError('DetailCordon')
weather()
dress(shaders)

world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if not u.EditorLoadingAndSavingUtils.save_map(world,MAP):
    raise RuntimeError(MAP)
u.log('CB_ASH_READY')
