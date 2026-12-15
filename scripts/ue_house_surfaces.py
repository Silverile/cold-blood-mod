"""Ограничить отделку семью домами, сохранив материалы других участков сектора."""
import hashlib
import json
import unreal as u

ED = u.EditorAssetLibrary
ML = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()


def save(asset):
    if not ED.save_loaded_asset(asset,only_if_is_dirty=False):
        raise RuntimeError(asset.get_name())


def texture(src,root,key):
    file = src/(key+'.png')
    dest = root+'/Maps/V'+hashlib.sha256(file.read_bytes()).hexdigest()[:10]
    path = dest+'/'+key
    if not ED.does_asset_exist(path):
        task = u.AssetImportTask()
        task.filename = str(file)
        task.destination_path = dest
        task.automated = True
        task.save = True
        TOOLS.import_asset_tasks([task])
    tex = ED.load_asset(path)
    if not tex:
        raise RuntimeError(path)
    normal = key.endswith('_N')
    if normal:
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property('flip_green_channel',True)
    elif not key.endswith('_BC'):
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',key.endswith('_BC'))
    save(tex)
    return tex


def shader(root,src,key,bounds):
    name = 'M_House_'+key
    path = root+'/Shaders/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,root+'/Shaders',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    def node(kind,x,y,**props):
        expr = ML.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in props.items():
            expr.set_editor_property(k,v)
        return expr
    def custom(code,pins,y,scalar=False):
        inputs = []
        for k in pins:
            param = u.CustomInput()
            param.set_editor_property('input_name',k)
            inputs.append(param)
        result = node('Custom',-400,y,inputs=inputs,code=code,
                      output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3)
        for k,expr in pins.items():
            if not ML.connect_material_expressions(expr,'',result,k):
                raise RuntimeError(k)
        return result
    def output(expr,pin):
        if not ML.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+pin)):
            raise RuntimeError(pin)
    sampler = u.MaterialSamplerType
    def sample(suffix,y,param=None):
        tex = texture(src,root,key+'_'+suffix)
        fmt = {'N':sampler.SAMPLERTYPE_NORMAL,'BC':sampler.SAMPLERTYPE_COLOR}.get(suffix,sampler.SAMPLERTYPE_MASKS)
        if param:
            return node('TextureSampleParameter2D',-1300,y,parameter_name=param,texture=tex,sampler_type=fmt)
        expr = node('TextureSample',-900,y,texture=tex,sampler_type=fmt)
        if key=='Boards':
            uv = node('TextureCoordinate',-1150,y,u_tiling=1.,v_tiling=.43)
            if not ML.connect_material_expressions(uv,'',expr,'UVs'):
                raise RuntimeError(key)
        return expr
    old = sample('BC',-700,'Base')
    old_n = sample('N',100,'Relief')
    old_r = node('ScalarParameter',-950,1200,parameter_name='Roughness',default_value=.84)
    col = sample('BC',-540)
    norm = sample('N',210)
    orm = sample('ORM',750)
    pos = node('WorldPosition',-1350,-1100)
    mask = ' || '.join(f'(p.x>{x} && p.x<{X} && p.y>{y} && p.y<{Y})' for x,X,y,Y in bounds)
    gate = custom('float3 p=Place*0.01; return (p.z>-.85 && p.z<8.5 && ('+mask+')) ? 1.0 : 0.0;',
                  {'Place':pos},-1150,True)
    pins = dict(Original=old,Detail=col,Place=pos,Zone=gate,Surface=orm)
    color = {
        'Lime':'lerp(Detail,Original,.33)',
        'Boards':'lerp(Detail,Original,.17)',
        'Pine':'lerp(Detail,Original,.35)',
        'Trim':'lerp(Detail,Original,.18)',
        'Slate':'lerp(Detail,Original,.16)',
        'Masonry':'lerp(Detail,Original,.61)',
        'Paper':'lerp(Original*float3(.88,.93,.91),Detail,Loss.r*.94)'
    }[key]
    if key=='Paper':
        pins['Loss'] = sample('loss',-160)
    damp = '.49' if key in ('Lime','Paper','Masonry','Trim') else '.12'
    code = """
float3 p = Place*.01;
float w = p.x+p.y*.83;
float run = .07*sin(w*12.7)+.09*sin(w*3.47)+.035*sin(w*43.1);
float dark = saturate((.79+run-p.z)*1.6);
float grime = .94+.062*sin(w*2.7+.17*p.z)+.037*cos(w*5.38-p.z*.7);
float3 pigment = COLORFORM;
pigment *= grime*(1-DAMP*dark)*Surface.r;
pigment *= lerp(float3(1,1,1),float3(.79,.88,.78),dark);
return lerp(Original,pigment,Zone);
""".replace('COLORFORM',color).replace('DAMP',damp)
    output(custom(code,pins,-490),'BASE_COLOR')
    weight = '.44' if key in ('Paper','Masonry') else '.82'
    output(custom('return normalize(lerp(Previous,Fresh,Zone*'+weight+'));',
                  dict(Previous=old_n,Fresh=norm,Zone=gate),145),'NORMAL')
    output(custom('return lerp(Previous,saturate(Surface.g),Zone);',
                  dict(Previous=old_r,Surface=orm,Zone=gate),720,True),'ROUGHNESS')
    output(custom('return lerp(1.0,Surface.r,Zone);',dict(Surface=orm,Zone=gate),955,True),'AMBIENT_OCCLUSION')
    ML.recompile_material(m)
    save(m)
    return m


def apply(root,src,meshes,actors):
    data = json.loads((src/'houses.json').read_text())
    names = data['names']
    parents = {k:shader(root,src,k,data['bounds']) for k in sorted(set(names.values()))}
    instances = {}
    changed = []
    # Ящик у стены вместо середины дверного проёма. У перевёрнутого ящика
    # локальное начало вверху, посуда остаётся на поверхности досок.
    move = {
        'CoC_13_box_wood_02':(-2690,1475,30.30,90,180),
        'CoC_14_kitchen_kastrula':(-2690,1460,30.29,98,0),
        'CoC_15_kitchen_krujka':(-2694,1506,30.29,182,0),
        'RookieProp_02_05_vedro_01':(-2696,1684,-19.95,18,0),
    }
    for actor in actors.get_all_level_actors():
        label = actor.get_actor_label()
        if label in move:
            x,y,z,yaw,roll = move.pop(label)
            actor.set_actor_location_and_rotation(u.Vector(x,y,z),u.Rotator(yaw=yaw,roll=roll),False,True)
            if (actor.get_actor_location()-u.Vector(x,y,z)).length()>.01:
                raise RuntimeError(label)
            continue
        if label.startswith(('HouseDetail_','HouseView_')):
            if not actors.destroy_actor(actor):
                raise RuntimeError(label)
            continue
        if not label.startswith('Visual_CBCordon_'):
            continue
        c = actor.get_component_by_class(u.StaticMeshComponent)
        loc,ext = actor.get_actor_bounds(False)
        if abs(loc.x)>ext.x+5000 or abs(loc.y)>ext.y+3500:
            continue
        for i,mat in enumerate(c.get_materials()):
            name = mat.get_name().removeprefix('House_').removeprefix('CB_')
            if name not in names:
                continue
            if name not in instances:
                original = ED.load_asset('/Game/LocalOnly/CBArtCordon/Shaders/CB_'+name)
                if not original:
                    raise RuntimeError(name)
                dest = root+'/Shaders/House_'+name
                mi = (ED.load_asset(dest) if ED.does_asset_exist(dest) else
                      TOOLS.create_asset('House_'+name,root+'/Shaders',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew()))
                ML.set_material_instance_parent(mi,parents[names[name]])
                for param in ('Base','Relief'):
                    tex = ML.get_material_instance_texture_parameter_value(original,param)
                    if not tex or not ML.set_material_instance_texture_parameter_value(mi,param,tex):
                        raise RuntimeError(name+' '+param)
                rough = ML.get_material_instance_scalar_parameter_value(original,'Roughness')
                ML.set_material_instance_scalar_parameter_value(mi,'Roughness',rough)
                ML.update_material_instance(mi)
                save(mi)
                instances[name] = mi
            c.set_material(i,instances[name])
            changed.append(label)
    u.log(f'CB_HOUSES {len(changed)} {len(instances)} {set(changed)}')
    if move:
        raise RuntimeError(str(move))
    if set(instances)!=set(names):
        raise RuntimeError(str(set(names)-set(instances)))
    for key,mesh in meshes.items():
        actor = actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
        actor.set_actor_label('HouseDetail_'+key)
        actor.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name('NoCollision')
    # Только дополнительные обзоры. Первые 18 камер остаются от KitCordon.
    views = [
        ((-360,1950,782),(-1010,2510,480),66,1.3),
        ((-2340,1570,129),(-2750,1540,90),66,2.1),
        ((3640,713,151),(3943,53,129),76,1.6),
    ]
    for i,(pos,target,fov,bias) in enumerate(views,18):
        loc = u.Vector(*pos)
        rot = u.MathLibrary.find_look_at_rotation(loc,u.Vector(*target))
        camera = actors.spawn_actor_from_class(u.CameraActor,loc,rot)
        camera.set_actor_label(f'HouseView_{i}')
        camera.set_editor_property('tags',[f'Rookie{i}'])
        component = camera.get_component_by_class(u.CameraComponent)
        component.set_editor_property('constrain_aspect_ratio',False)
        component.set_field_of_view(fov)
        settings = component.get_editor_property('post_process_settings')
        settings.set_editor_property('override_auto_exposure_bias',True)
        settings.set_editor_property('auto_exposure_bias',bias)
        component.set_editor_property('post_process_settings',settings)
    return changed
