"""Локальное покрытие дворов с плавным переходом к исходному грунту Кордона."""
import unreal as u
from ue_house_surfaces import ED, ML, TOOLS, save, texture

TERRAIN = 'CB_M_l01_escape_268_terrain_terrain_escape'


def ground(root,src):
    name = 'M_YardGround'
    path = root+'/Shaders/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,root+'/Shaders',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    base = ED.load_asset('/Game/LocalOnly/CBArtCordon/Shaders/'+TERRAIN)
    def node(kind,x,y,**props):
        expr = ML.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in props.items():
            expr.set_editor_property(k,v)
        return expr
    def connect(a,b,pin):
        if not ML.connect_material_expressions(a,'',b,pin):
            raise RuntimeError(pin)
    def custom(code,pins,x,y,count=3):
        inputs = []
        for k in pins:
            param = u.CustomInput()
            param.set_editor_property('input_name',k)
            inputs.append(param)
        result = node('Custom',x,y,inputs=inputs,code=code,
                      output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
        for k,expr in pins.items():
            connect(expr,result,k)
        return result
    def output(expr,pin):
        if not ML.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+pin)):
            raise RuntimeError(pin)
    def sample(tex,y,uv=None,fmt='COLOR'):
        expr = node('TextureSample',-1000,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+fmt))
        if uv:
            connect(uv,expr,'UVs')
        return expr
    # Воспроизводим Field из ArtCordon для остальной части исходного сектора.
    tile = node('TextureCoordinate',-1450,300,u_tiling=500.,v_tiling=500.)
    old = {}
    for j,key in enumerate(('Base','RoadMask','Field','Track','FieldN','TrackN')):
        tex = ML.get_material_instance_texture_parameter_value(base,key)
        if not tex:
            raise RuntimeError(key)
        old[key] = sample(tex,j*220,tile if j>1 else None,'NORMAL' if key.endswith('N') else 'COLOR')
    pos = node('WorldPosition',-1860,-710)
    coords = custom('return (Pos.xy*.01+float2(44,19))/float2(104,56);',dict(Pos=pos),-1560,-830,2)
    uv = custom('return Pos.xy/257.;',dict(Pos=pos),-1520,-410,2)
    turf = custom('return Pos.xy/391.;',dict(Pos=pos),-1520,-120,2)
    blend = custom('float2 a = min(UV,1-UV)*float2(104,56); return smoothstep(.7,5.0,min(a.x,a.y));',
                   dict(UV=coords),-740,-1100,1)
    mask = sample(texture(src,root,'Yard_ORM'),-1270,coords,'MASKS')
    soil = sample(texture(src,root,'Soil_BC'),-1040,uv)
    soil_n = sample(texture(src,root,'Soil_N'),-810,uv,'NORMAL')
    soil_orm = sample(texture(src,root,'Soil_ORM'),-580,uv,'MASKS')
    sod = sample(texture(src,root,'Turf_BC'),-350,turf)
    sod_n = sample(texture(src,root,'Turf_N'),-120,turf,'NORMAL')
    common = dict(Zone=blend,Atlas=mask,Surface=soil_orm)
    state = custom("""
float track=saturate(Atlas.r*1.35+.08-.48*Atlas.b+(Surface.r-.94)*2.4);
float damp=saturate(Atlas.g*1.53+.07);
float water=smoothstep(.87,.98,Atlas.g+(Surface.r-.97)*.46+(Surface.g-.86)*.38);
return float3(track,damp,water);
""",dict(Atlas=mask,Surface=soil_orm),-670,-770)
    output(custom("""
float3 prior=Albedo*lerp(Grass,Road,RoadMask.b)*3.;
float3 earth=lerp(Sod,Mud,State.x);
earth*=lerp(.72,1.35,Atlas.b)*lerp(1.,.51,State.y)*Surface.r;
earth=lerp(earth,float3(.029,.023,.016),State.z*.84);
return lerp(prior,earth,Zone);
""",dict(**common,State=state,Mud=soil,Sod=sod,Albedo=old['Base'],Grass=old['Field'],
         Road=old['Track'],RoadMask=old['RoadMask']),-350,-550),'BASE_COLOR')
    output(custom("""
float3 prior=lerp(Grass,Road,RoadMask.b);
float3 detail=normalize(lerp(Sod,Mud,State.x));
detail.xy*=lerp(1.34,.04,State.z);
return normalize(lerp(prior,detail,Zone));
""",dict(Zone=blend,State=state,Sod=sod_n,Mud=soil_n,Grass=old['FieldN'],
         Road=old['TrackN'],RoadMask=old['RoadMask']),-350,180),'NORMAL')
    output(custom('return lerp(.91,lerp(saturate(Surface.g-State.y*.31),.105,State.z),Zone);',
                  dict(Zone=blend,State=state,Surface=soil_orm),-340,690,1),'ROUGHNESS')
    ML.recompile_material(m)
    save(m)
    return m


def foliage(root,src,key):
    name = 'M_Yard_'+key
    path = root+'/Shaders/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,root+'/Shaders',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property('tangent_space_normal',False)
    # Мягкое освещение всего пучка вместо тёмной изнанки узких полосок.
    rgb = ML.create_material_expression(m,u.MaterialExpressionTextureSample,-600,-200)
    rgb.set_editor_property('texture',texture(src,root,key+'_BC'))
    normal = ML.create_material_expression(m,u.MaterialExpressionConstant3Vector,-600,160)
    normal.set_editor_property('constant',u.LinearColor(0,0,1,1))
    rough = ML.create_material_expression(m,u.MaterialExpressionConstant,-600,320)
    rough.set_editor_property('r',.88)
    for expr,prop in [(rgb,'BASE_COLOR'),(rgb,'SUBSURFACE_COLOR'),(normal,'NORMAL'),(rough,'ROUGHNESS')]:
        if not ML.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+prop)):
            raise RuntimeError(prop)
    ML.recompile_material(m)
    save(m)
    return m


def apply(root,src,meshes,actors):
    shader = ground(root,src)
    changed = []
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        if label.startswith('YardDetail_'):
            if not actors.destroy_actor(actor):
                raise RuntimeError(label)
            continue
        if not label.startswith('Visual_CBCordon_'):
            continue
        c = actor.get_component_by_class(u.StaticMeshComponent)
        loc,ext = actor.get_actor_bounds(False)
        if abs(loc.x)>ext.x+6000 or abs(loc.y)>ext.y+3800:
            continue
        for i,mat in enumerate(c.get_materials()):
            if mat.get_name() in (TERRAIN,shader.get_name()):
                c.set_material(i,shader)
                changed.append(label)
    expected = {'Visual_CBCordon_'+k for k in ('10','20','25','30')}
    if not expected.issubset(changed):
        raise RuntimeError(str(changed))
    leaves = {k:foliage(root,src,k) for k in ('Sedge','Wormwood','Dry','Russet')}
    for key,mesh in meshes.items():
        actor = actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
        actor.set_actor_label('YardDetail_'+key)
        comp = actor.get_component_by_class(u.StaticMeshComponent)
        comp.set_collision_profile_name('NoCollision')
        if key in ('Weeds','Thicket'):
            for i,mat in enumerate(comp.get_materials()):
                species = mat.get_name().removeprefix('M_')
                if species in leaves:
                    comp.set_material(i,leaves[species])
    u.log(f'CB_YARD_MESH {sorted(meshes)} {changed}')
    return changed
