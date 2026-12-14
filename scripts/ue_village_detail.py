"""Импорт объёмных деталей и новых материалов в отдельную карту DetailCordon."""
from pathlib import Path
import unreal as u

ROOT = '/Game/LocalOnly/CBDetailCordon'
MAP = ROOT+'/DetailCordon'
SOURCE = Path(r'F:\ColdBlood\Assets\Pilot\VillageDetail')
ED = u.EditorAssetLibrary
ML = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)


def save(asset):
    if not ED.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(asset.get_name())


def inputs(root=ROOT, source=SOURCE, model='CBDetails', counts=(18,7)):
    folder = root+'/Inputs'
    tasks = []
    for path in sorted(source.glob('*.png'))+[source/(model+'.glb')]:
        if ED.does_asset_exist(folder+'/'+path.stem) or (
                path.suffix=='.glb' and ED.does_directory_exist(folder+'/'+model)):
            continue
        task = u.AssetImportTask()
        task.filename = str(path)
        task.destination_path = folder
        task.automated = True
        task.save = True
        tasks.append(task)
    if tasks:
        TOOLS.import_asset_tasks(tasks)
    textures, meshes = {}, []
    for path in ED.list_assets(folder,recursive=True):
        obj = ED.load_asset(path)
        name = obj.get_name()
        if isinstance(obj,u.StaticMesh):
            sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
            n = sub.get_nanite_settings(obj)
            if n.enabled:
                n.enabled = False
                sub.set_nanite_settings(obj,n,True)
                save(obj)
            meshes.append(obj)
        if isinstance(obj,u.Texture2D):
            if name.endswith(('_N','_R')):
                fmt = (u.TextureCompressionSettings.TC_NORMALMAP if name.endswith('_N')
                       else u.TextureCompressionSettings.TC_MASKS)
                obj.set_editor_property('compression_settings',fmt)
                obj.set_editor_property('srgb',False)
                save(obj)
            textures[name] = obj
    u.log(f'CB_DETAIL_INPUT {len(textures)} {len(meshes)}')
    if (len(textures),len(meshes))!=counts:
        raise RuntimeError(str([m.get_name() for m in meshes])+str(list(textures)))
    return textures, meshes


def material(key, textures, root=ROOT):
    name = 'M_CB_'+key
    path = root+'/PBR/'+name
    m = (ED.load_asset(path) if ED.does_asset_exist(path) else
         TOOLS.create_asset(name,root+'/PBR',u.Material,u.MaterialFactoryNew()))
    ML.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    if key == 'Bark':
        coord = ML.create_material_expression(m,u.MaterialExpressionTextureCoordinate,-790,320)
        coord.set_editor_property('u_tiling',3.5)
        coord.set_editor_property('v_tiling',2.8)
    for j,(suffix,sampler,pin) in enumerate([('C','COLOR','BASE_COLOR'),('N','NORMAL','NORMAL'),
                                              ('R','MASKS','ROUGHNESS')]):
        node = ML.create_material_expression(m,u.MaterialExpressionTextureSample,-460,j*320)
        node.set_editor_property('texture',textures[key+'_'+suffix])
        node.set_editor_property('sampler_type',getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler))
        if key == 'Bark' and not ML.connect_material_expressions(coord,'',node,'UVs'):
            raise RuntimeError('Bark UV')
        if not ML.connect_material_property(node,'R' if suffix=='R' else '',getattr(u.MaterialProperty,'MP_'+pin)):
            raise RuntimeError(pin)
    if key=='Oxide':
        node = ML.create_material_expression(m,u.MaterialExpressionConstant,-250,-140)
        node.set_editor_property('r',.32)
        ML.connect_material_property(node,'',u.MaterialProperty.MP_METALLIC)
    ML.recompile_material(m)
    save(m)
    return m


def mount(mesh, shaders):
    actor = ACTORS.spawn_actor_from_object(mesh,u.Vector(0,0,0))
    actor.set_actor_label('Detail_'+mesh.get_name())
    component = actor.get_component_by_class(u.StaticMeshComponent)
    component.set_collision_profile_name('NoCollision')
    for i,mat in enumerate(component.get_materials()):
        key = mat.get_name().removeprefix('VDetail')
        if key in shaders:
            component.set_material(i,shaders[key])
        elif key not in ('Dark','Olive','Ochre','Amber'):
            raise RuntimeError('Неизвестный материал '+key)


def trunks():
    # Только основание ствола блокирует движение. Масштаб куба UE по умолчанию 1 м.
    cube = ED.load_asset('/Engine/BasicShapes/Cube')
    for i,(x,y,z,diameter) in enumerate([(2.63,16.91,-.57,.23),(-4.3,17.1,-.64,.26),
            (-3.3,23.5,-.46,.17),(1.2,32.4,-.55,.31),(-2.2,33.5,-.45,.26)]):
        a = ACTORS.spawn_actor_from_object(cube,u.Vector(x*100,y*100,z*100+100))
        a.set_actor_label('TrunkCollider'+str(i))
        a.set_actor_scale3d(u.Vector(diameter,diameter,2.2))
        c = a.get_component_by_class(u.StaticMeshComponent)
        c.set_hidden_in_game(True)
        c.set_visibility(False)
        c.set_cast_shadow(False)
        c.set_collision_profile_name('BlockAll')


def environment(shaders):
    bark = 0
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,u.DirectionalLight):
            sun = a.get_component_by_class(u.DirectionalLightComponent)
            a.set_actor_rotation(u.Rotator(roll=0,pitch=-32,yaw=64),False)
            sun.set_light_color(u.LinearColor(1,.85,.69,1))
            sun.set_intensity(4.7)
            sun.set_editor_property('light_source_angle',2.1)
        if isinstance(a,u.SkyLight):
            a.get_component_by_class(u.SkyLightComponent).set_intensity(1.85)
        if isinstance(a,u.ExponentialHeightFog):
            fog = a.get_component_by_class(u.ExponentialHeightFogComponent)
            fog.set_fog_density(.032)
            fog.set_fog_height_falloff(.22)
            fog.set_start_distance(1300.)
        if isinstance(a,u.StaticMeshActor) and a.get_actor_label().startswith('Visual_'):
            c = a.get_component_by_class(u.StaticMeshComponent)
            for i,mat in enumerate(c.get_materials()):
                if '_trees_trees_bark_a_' in mat.get_name():
                    c.set_material(i,shaders['Bark'])
                    bark += 1
    u.log('CB_BARK '+str(bark))


if __name__ == '__main__':
    if ED.does_asset_exist(MAP):
        raise RuntimeError('Карта уже существует')
    textures, meshes = inputs()
    shaders = {k:material(k,textures) for k in ('Bark','Birch','Sill','Oak','Oxide','Slate')}
    if not LEVEL.load_level('/Game/LocalOnly/CBArtCordon/ArtCordon'):
        raise RuntimeError('ArtCordon')
    environment(shaders)
    for mesh in meshes:
        mount(mesh,shaders)
    trunks()
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if not u.EditorLoadingAndSavingUtils.save_map(world,MAP):
        raise RuntimeError(MAP)
    u.log('CB_DETAIL_READY')
