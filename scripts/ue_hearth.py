"""Обновить предметы на отдельной копии LivedCordon, сохранив камеры и коллизии."""
import ast
import hashlib
from pathlib import Path
import unreal as u

KIT = '-CBKit' in u.SystemLibrary.get_command_line().split()
HOUSE = '-CBHouse' in u.SystemLibrary.get_command_line().split()
WIND = '-CBWind' in u.SystemLibrary.get_command_line().split()
YARD = WIND or '-CBYard' in u.SystemLibrary.get_command_line().split()
SOURCE = Path(r'F:\ColdBlood\Assets\Remaster\Cordon\Hearth')
ROOT = '/Game/LocalOnly/CBHearthCordon'
MAP = ROOT+'/HearthCordon'
BASE = '/Game/LocalOnly/CBLivedCordon/LivedCordon'
TAG = 'CB_HEARTH'
if KIT:
    BASE = MAP
    SOURCE = SOURCE.parent/'Kit'
    ROOT = '/Game/LocalOnly/CBKitCordon'
    MAP = ROOT+'/KitCordon'
    TAG = 'CB_KIT'
if HOUSE:
    BASE = '/Game/LocalOnly/CBKitCordon/KitCordon'
    SOURCE = SOURCE.parent/'House'
    ROOT = '/Game/LocalOnly/CBHouseCordon'
    MAP = ROOT+'/HouseCordon'
    TAG = 'CB_HOUSE'
if YARD:
    BASE = '/Game/LocalOnly/CBHouseCordon/HouseCordon'
    SOURCE = SOURCE.parent/'Yard'
    ROOT = '/Game/LocalOnly/CBYardCordon'
    MAP = ROOT+'/YardCordon'
    TAG = 'CB_YARD'
if WIND:
    BASE = MAP
    SOURCE = SOURCE.parent/'Wind'
    ROOT = '/Game/LocalOnly/CBWindCordon'
    MAP = ROOT+'/WindCordon'
    TAG = 'CB_WIND'
ED = u.EditorAssetLibrary
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
SUB = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)

# Абсолютные отметки опор в см. Повторный запуск не накапливает смещение.
KIT_Z = {
    'CoC_04_dev_guitar':42.29, 'CoC_08_dev_bred':37.23, 'CoC_09_dev_conserv':37.29,
    'CoC_11_item_sleepbag':-19.85, 'CoC_12_dev_rukzak':-19.87,
    'RookieProp_01_02_dev_drink_stalker':37.29,
    'RookieProp_03_08_dev_conserv':-268.61, 'RookieProp_03_09_dev_conserv':-268.61,
    'RookieProp_03_10_dev_drink_stalker':-268.61, 'RookieProp_03_11_dev_bred':-268.67,
    'RookieProp_05_19_dev_kolbasa':79.82, 'RookieProp_06_27_dev_rukzak':33.68,
    'RookieProp_08_37_dev_rukzak':-18.66, 'RookieProp_08_41_item_sleepbag':-10.37,
}


def load(src):
    key = src.stem
    dest = ROOT+'/Input/V'+hashlib.sha256(src.read_bytes()).hexdigest()[:12]
    path = dest+'/'+key+'/StaticMeshes/'+key
    if not ED.does_asset_exist(path):
        task = u.AssetImportTask()
        task.filename = str(src)
        task.destination_path = dest
        task.automated = True
        task.save = True
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = ED.load_asset(path)
    if not mesh:
        raise RuntimeError(path)
    opts = SUB.get_nanite_settings(mesh)
    if opts.enabled:
        opts.enabled = False
        SUB.set_nanite_settings(mesh,opts,True)
    for i in range(len(mesh.get_editor_property('static_materials'))):
        mat = mesh.get_material(i)
        for param in ('BaseColorTexture','MetallicRoughnessTexture','NormalTexture','OcclusionTexture'):
            tex = u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mat,param)
            if not tex or tex.get_editor_property('srgb') != (param=='BaseColorTexture'):
                raise RuntimeError(f'{key} {mat} {param} {tex}')
        u.log(f'{TAG}_SLOT {key} {mat.get_name()}')
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if not ED.save_loaded_asset(mesh,only_if_is_dirty=False):
        raise RuntimeError(key)
    return mesh


def stage():
    source = Path(__file__).with_name('ue_rookie_dressing.py').read_text('utf8')
    views, = [ast.literal_eval(node.value) for node in ast.parse(source).body
              if isinstance(node,ast.Assign) and node.targets[0].id=='VIEWS']
    meshes = {p.stem:load(p) for p in sorted(SOURCE.glob('*.glb'))}
    if YARD:
        source = Path(__file__).with_name('ue_house_surfaces.py').read_text('utf8')
        extra, = [ast.literal_eval(node.value) for node in ast.walk(ast.parse(source))
                  if isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None)=='views']
        views = list(views)+extra
    if len(meshes)!=(2 if WIND else 4 if YARD else 2 if HOUSE else 12 if KIT else 18):
        raise RuntimeError(str(meshes))
    refresh = ED.does_asset_exist(MAP)
    if not LEVEL.load_level(MAP if refresh else BASE):
        raise RuntimeError('Нет уровня')
    changed = []
    cameras = set()
    for actor in ACTORS.get_all_level_actors():
        label = actor.get_actor_label()
        if label.startswith('RookieView_') or (YARD and label.startswith('HouseView_')):
            i = int(label.split('_')[-1])
            pos,target,fov,bias = views[i]
            component = actor.get_component_by_class(u.CameraComponent)
            settings = component.get_editor_property('post_process_settings')
            rot = u.MathLibrary.find_look_at_rotation(u.Vector(*pos),u.Vector(*target))
            actual = actor.get_actor_rotation()
            if (not actor.actor_has_tag(f'Rookie{i:02}') or
                (actor.get_actor_location()-u.Vector(*pos)).length()>.01 or
                max(abs(actual.pitch-rot.pitch),abs(actual.yaw-rot.yaw),abs(actual.roll))>.01 or
                abs(component.get_editor_property('field_of_view')-fov)>.01 or
                not settings.get_editor_property('override_auto_exposure_bias') or
                abs(settings.get_editor_property('auto_exposure_bias')-bias)>.001):
                raise RuntimeError(label)
            cameras.add(i)
        if not label.startswith(('RookieProp_','CoC_')):
            continue
        key = label.split('_',3 if label.startswith('RookieProp_') else 2)[-1]
        if key not in meshes:
            continue
        if KIT and label in KIT_Z:
            p = actor.get_actor_location()
            actor.set_actor_location(u.Vector(p.x,p.y,KIT_Z[label]),False,True)
        if key=='mattress02' and actor.get_actor_location().y>1600:
            key += '_blue'
        if label=='CoC_10_kitchen_miska':
            # У новой миски шире основание. Отодвинуть от хлеба на том же ящике.
            actor.set_actor_location(u.Vector(496,11,37.28),False,True)
        mesh = meshes[key]
        c = actor.get_component_by_class(u.StaticMeshComponent)
        profile = c.get_collision_profile_name()
        c.set_static_mesh(mesh)
        for i in range(len(mesh.get_editor_property('static_materials'))):
            c.set_material(i,mesh.get_material(i))
        if c.get_editor_property('static_mesh')!=mesh or profile!=c.get_collision_profile_name():
            raise RuntimeError(label)
        changed.append(key)
        u.log(f'{TAG}_ACTOR {label} {key} {actor.get_actor_location()}')
    if cameras!=set(range(len(views))):
        raise RuntimeError(str(cameras))
    if HOUSE or YARD:
        import sys
        sys.path.insert(0,str(Path(__file__).parent))
        try:
            if WIND:
                from ue_wind import apply
            elif YARD:
                from ue_yard import apply
            else:
                from ue_house_surfaces import apply
            changed = apply(ROOT,SOURCE,meshes,ACTORS)
        finally:
            sys.path.pop(0)
    elif set(changed)!=set(meshes) or len(changed)!=(23 if KIT else 34):
        raise RuntimeError(str(changed))
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if not (LEVEL.save_current_level() if refresh else u.EditorLoadingAndSavingUtils.save_map(world,MAP)):
        raise RuntimeError(MAP)
    u.log(f'{TAG}_READY {len(changed)} {len(cameras)}')


stage()
