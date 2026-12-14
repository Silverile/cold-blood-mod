"""Отдельный уровень ArtCordon. Запускать через -ExecutePythonScript."""
import json
from pathlib import Path
import unreal as u

SOURCE = Path(r'F:\ColdBlood\Assets\Pilot\Surfaces')
ROOT = '/Game/LocalOnly/CBArtCordon'
MAP = ROOT + '/ArtCordon'
ED = u.EditorAssetLibrary
ML = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)


def save(asset):
    if not ED.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(asset.get_name())


def assets():
    tasks = []
    for path in sorted(SOURCE.glob('*.png')) + [SOURCE/'CBVerge.glb']:
        dest = ROOT + '/Input'
        if ED.does_asset_exist(dest + '/' + path.stem) or (
                path.suffix == '.glb' and ED.does_directory_exist(dest + '/CBVerge')):
            continue
        task = u.AssetImportTask()
        task.filename = str(path)
        task.destination_path = dest
        task.automated = True
        task.save = True
        tasks.append(task)
    if tasks:
        TOOLS.import_asset_tasks(tasks)
    textures = {}
    for path in ED.list_assets(ROOT + '/Input', recursive=True):
        obj = ED.load_asset(path)
        name = obj.get_name()
        if isinstance(obj, u.StaticMesh):
            sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
            n = sub.get_nanite_settings(obj)
            if n.enabled:
                n.enabled = False
                sub.set_nanite_settings(obj,n,True)
                save(obj)
            textures['verge'] = obj
        if not isinstance(obj, u.Texture2D):
            continue
        if name.startswith('N_') and obj.get_editor_property('srgb'):
            obj.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP)
            obj.set_editor_property('srgb', False)
            save(obj)
        textures[name.lower()] = obj
    u.log('CB_INPUT ' + str(len(textures)))
    return textures


if ED.does_asset_exist(MAP):
    raise RuntimeError('Уровень уже существует')
tex = assets()


def make_asset(name, cls, factory):
    path = ROOT + '/Shaders/' + name
    if ED.does_asset_exist(path):
        return ED.load_asset(path)
    return TOOLS.create_asset(name, ROOT+'/Shaders', cls, factory())


def shader(name, ground=False):
    m = make_asset(name, u.Material, u.MaterialFactoryNew)
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided', True)
    def node(kind, x, y, **props):
        expr = ML.create_material_expression(m, getattr(u, 'MaterialExpression'+kind), x,y)
        for key,val in props.items():
            expr.set_editor_property(key,val)
        return expr

    def link(a,b,pin,channel=''):
        if not ML.connect_material_expressions(a,channel,b,pin):
            raise RuntimeError(f'{a} {b} {pin}')

    def output(expr, prop):
        if not ML.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+prop)):
            raise RuntimeError(prop)

    def sample(param, texture, x,y, uv=None, normal=False):
        expr = node('TextureSampleParameter2D',x,y,parameter_name=param,texture=texture,
                    sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if uv:
            link(uv, expr, 'UVs')
        return expr

    def mul(a,b,x,y):
        expr = node('Multiply',x,y)
        link(a,expr,'A')
        link(b,expr,'B')
        return expr

    def blend(a,b,mask,x,y):
        expr = node('LinearInterpolate',x,y)
        link(a,expr,'A')
        link(b,expr,'B')
        link(mask,expr,'Alpha','B')
        return expr

    base = sample('Base', tex['earth'], -1300,-400)
    if ground:
        mask = sample('RoadMask',tex['road'],-1300,50)
        uv = node('TextureCoordinate',-1600,450,u_tiling=500.,v_tiling=500.)
        grass = sample('Field', tex['grass'],-1300,400,uv)
        earth = sample('Track', tex['earth'],-1300,800,uv)
        detail = blend(grass,earth,mask,-900,300)
        n1 = sample('FieldN',tex['n_detail_detail_grnd_grass'],-1300,1200,uv,True)
        n2 = sample('TrackN',tex['n_detail_detail_grnd_earth'],-1300,1600,uv,True)
        normal = blend(n1,n2,mask,-850,1100)
        gain = node('Constant',-700,450,r=3.0)
        base = mul(base,mul(detail,gain,-500,150),-270,-150)
    else:
        normal = sample('Relief',tex['n_detail_detail_grnd_earth'],-800,350,normal=True)
    output(base,'BASE_COLOR')
    output(normal,'NORMAL')
    output(node('ScalarParameter',-340,650,parameter_name='Roughness',default_value=.86),'ROUGHNESS')
    ML.recompile_material(m)
    save(m)
    return m


def instance(parent, name, maps, roughness):
    mi = make_asset('CB_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
    ML.set_material_instance_parent(mi,parent)
    for param, texture in maps.items():
        if not texture or not ML.set_material_instance_texture_parameter_value(mi,param,texture):
            raise RuntimeError(name + ' ' + param)
    ML.set_material_instance_scalar_parameter_value(mi,'Roughness',roughness)
    ML.update_material_instance(mi)
    save(mi)
    return mi


def surfaces():
    common = shader('M_Worn')
    terrain = shader('M_Field',True)
    targets = json.loads((SOURCE/'materials.json').read_text())
    layers = {'12':'asphalt','260':'sand','266':'asphalt','268':'grass'}
    cache = {}
    for actor in ACTORS.get_all_level_actors():
        if not isinstance(actor,u.StaticMeshActor) or not actor.get_actor_label().startswith('Visual_'):
            continue
        component = actor.get_component_by_class(u.StaticMeshComponent)
        for i, original in enumerate(component.get_materials()):
            name = original.get_name()
            if name in targets or name.endswith('_terrain_terrain_escape'):
                if name not in cache:
                    base = ML.get_material_instance_texture_parameter_value(original,'BaseColorTexture')
                    maps = dict(Base=base)
                    if name in targets:
                        normal, rough = targets[name]
                        maps['Relief'] = tex[normal.lower()]
                        parent = common
                    else:
                        layer = layers[name.split('_')[3]]
                        track = 'earth' if layer == 'grass' else layer
                        maps.update(Field=tex[layer],Track=tex[track],
                                    FieldN=tex['n_detail_detail_grnd_'+layer],
                                    TrackN=tex['n_detail_detail_grnd_'+track])
                        parent, rough = terrain, .91
                    cache[name] = instance(parent,name,maps,rough)
                component.set_material(i,cache[name])
    if len(cache) < 100:
        raise RuntimeError(str(len(cache)))
    u.log('CB_SURFACES '+str(len(cache)))


def light():
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,u.DirectionalLight):
            sun = a.get_component_by_class(u.DirectionalLightComponent)
            sun.set_mobility(u.ComponentMobility.MOVABLE)
            a.set_actor_rotation(u.Rotator(roll=0,pitch=-31,yaw=53),False)
            sun.set_intensity(4.3)
            sun.set_light_color(u.LinearColor(1,.86,.69,1))
            sun.set_editor_property('light_source_angle', 2.4)
            sun.set_editor_property('dynamic_shadow_distance_movable_light',16000.)
        if isinstance(a,u.SkyLight):
            sky = a.get_component_by_class(u.SkyLightComponent)
            sky.set_mobility(u.ComponentMobility.MOVABLE)
            sky.set_intensity(1.25)
            sky.set_editor_property('real_time_capture', True)
    mist = ACTORS.spawn_actor_from_class(u.ExponentialHeightFog,u.Vector(0,0,180))
    fog = mist.get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_fog_density(.025)
    fog.set_fog_height_falloff(.17)
    fog.set_start_distance(800.)
    fog.set_fog_inscattering_color(u.LinearColor(.34,.42,.49,1))


if not LEVEL.load_level('/Game/LocalOnly/CBCordon/Cordon'):
    raise RuntimeError('Cordon')
light()
surfaces()
verge = ACTORS.spawn_actor_from_object(tex['verge'],u.Vector(0,0,0))
verge.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name('NoCollision')
if not u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(), MAP):
    raise RuntimeError(MAP)
u.log('CB_ART_READY')
