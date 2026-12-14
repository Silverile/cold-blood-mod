"""Отдельный вариант с исходной мебелью CoC. Запускать в UE после AshCordon."""
from pathlib import Path
import unreal as u

ROOT = '/Game/LocalOnly/CBBaseCordon'
MAP = ROOT+'/BaseCordon'
SOURCE = Path(r'F:\ColdBlood\Assets\Pilot\Props')
ED = u.EditorAssetLibrary
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)

# Координаты в сантиметрах, поворот вокруг вертикали в градусах.
PLACEMENT = [
    ('taburet_village', 150, 215, -16, 11),
    ('taburet_wood_01', 490, 211, -18, -16),
    ('stul_wood_01', 395, 87, -14, 24),
    ('box_wood_02', 145, 45, -8, 8),
    ('dev_guitar', 168, 48, 42, 98),
    ('dev_rukzak', 193, 325, -21, 42),
    ('box_wood_02', 510, 32, -13, -9),
    ('kitchen_krujka', 484, 48, 37, 35),
    ('dev_bred', 514, 36, 37, -22),
    ('dev_conserv', 535, 16, 37, 8),
    ('kitchen_miska', 489, 19, 37, 0),
    ('item_sleepbag', -2343, 1864, -19, 53),
    ('dev_rukzak', -2358, 1812, -20, 20),
    ('box_wood_02', -2669, 1582, -20, -7),
    ('kitchen_kastrula', -2677, 1580, 30, 18),
    ('kitchen_krujka', -2638, 1589, 30, 85),
    ('taburet_village', -2440, 1577, -20, -31),
]


def load_prop(key):
    path = ROOT+'/Input/'+key+'/StaticMeshes/'+key
    if not ED.does_asset_exist(path):
        task = u.AssetImportTask()
        task.filename = str(SOURCE/(key+'.glb'))
        task.destination_path = ROOT+'/Input'
        task.automated = True
        task.save = True
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = ED.load_asset(path)
    if not mesh:
        raise RuntimeError(path)
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag', u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if not ED.save_loaded_asset(mesh, only_if_is_dirty=False):
        raise RuntimeError(key)
    return mesh


refresh = ED.does_asset_exist(MAP)
if not LEVEL.load_level(MAP if refresh else '/Game/LocalOnly/CBAshCordon/AshCordon'):
    raise RuntimeError('Проверить исходную и целевую карты')
meshes = {key: load_prop(key) for key in sorted({p[0] for p in PLACEMENT})}
for a in ACTORS.get_all_level_actors():
    label = a.get_actor_label()
    if refresh:
        if label.startswith('CoC_') and not ACTORS.destroy_actor(a):
            raise RuntimeError(label)
        continue
    if label == 'OilLantern':
        ACTORS.destroy_actor(a)
    elif isinstance(a, u.StaticMeshActor):
        c = a.get_component_by_class(u.StaticMeshComponent)
        if label.startswith('Ash_Step_'):
            c.set_visibility(False)
            c.set_cast_shadow(False)
        elif label.startswith('Visual_'):
            mesh = c.get_editor_property('static_mesh')
            for i, mat in enumerate(c.get_materials()):
                if mat.get_name() == 'M_CB_Bark':
                    c.set_material(i, mesh.get_material(i))
        elif not label.startswith('Collision_') and label not in ('Ash_Heat','Ash_Stratus','Ash_RefugeFire'):
            u.log('CB_REMOVE '+label)
            if not ACTORS.destroy_actor(a):
                raise RuntimeError(label)
for i, (key, x, y, z, angle) in enumerate(PLACEMENT):
    # У открытых ящиков плоское дно служит столешницей.
    inverted = key == 'box_wood_02'
    if inverted:
        z += 50.3
    a = ACTORS.spawn_actor_from_object(meshes[key], u.Vector(x, y, z))
    a.set_actor_rotation(u.Rotator(yaw=angle, pitch=0, roll=180 if inverted else 0), False)
    a.set_actor_label(f'CoC_{i:02d}_{key}')
    a.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name('BlockAll')
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if not (LEVEL.save_current_level() if refresh else u.EditorLoadingAndSavingUtils.save_map(world, MAP)):
    raise RuntimeError(MAP)
u.log('CB_BASE_READY '+str(len(PLACEMENT)))
