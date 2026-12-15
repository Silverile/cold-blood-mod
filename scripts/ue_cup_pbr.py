"""Импорт пробной кружки только в локальный вариант Кордона."""
import hashlib
from pathlib import Path
import unreal as u

SOURCE = Path(r'F:\ColdBlood\Assets\Remaster\Cordon\Cup\PBR\CupEnamel.glb')
ROOT = '/Game/LocalOnly/CBCupCordon'
MAP = ROOT+'/CupCordon'
ED = u.EditorAssetLibrary
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE = '/Game/LocalOnly/CBBaseCordon/BaseCordon'
dest = ROOT+'/Input/V'+hashlib.sha256(SOURCE.read_bytes()).hexdigest()[:10]
path = dest+'/CupEnamel/StaticMeshes/CupEnamel'
if not ED.does_asset_exist(path):
    task = u.AssetImportTask()
    task.filename = str(SOURCE)
    task.destination_path = dest
    task.automated = True
    task.save = True
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh = ED.load_asset(path)
if not mesh:
    raise RuntimeError(path)
material = mesh.get_material(0)
sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
nanite = sub.get_nanite_settings(mesh)
if nanite.enabled:
    nanite.enabled = False
    sub.set_nanite_settings(mesh,nanite,True)
u.log(f'CB_ENAMEL_NANITE {sub.get_nanite_settings(mesh).enabled}')
u.log('CB_ENAMEL_MAT '+material.get_path_name())
for asset in ED.list_assets(dest,recursive=True):
    obj = ED.load_asset(asset)
    if isinstance(obj,u.Texture2D):
        u.log(f"CB_ENAMEL_TEX {obj.get_name()} {obj.get_editor_property('srgb')} {obj.get_editor_property('compression_settings')}")
for param in ('BaseColorTexture','MetallicRoughnessTexture','NormalTexture','OcclusionTexture'):
    tex = u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(material,param)
    if not tex or tex.get_editor_property('srgb') != (param=='BaseColorTexture'):
        raise RuntimeError(param)
    u.log(f'CB_ENAMEL_SLOT {param} {tex}')
mesh.get_editor_property('body_setup').set_editor_property(
    'collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
if not ED.save_loaded_asset(mesh,only_if_is_dirty=False):
    raise RuntimeError('mesh')
refresh = ED.does_asset_exist(MAP)
if not LEVEL.load_level(MAP if refresh else BASE):
    raise RuntimeError('Не удалось загрузить уровень')
cups = [a for a in ACTORS.get_all_level_actors()
        if a.get_actor_label().startswith('CoC_') and a.get_actor_label().endswith('_kitchen_krujka')]
if len(cups)!=2:
    raise RuntimeError(str(len(cups)))
for a in cups:
    c = a.get_component_by_class(u.StaticMeshComponent)
    c.set_static_mesh(mesh)
    c.set_material(0,material)
    if c.get_editor_property('static_mesh') != mesh:
        raise RuntimeError(a.get_actor_label())
    u.log(f'CB_ENAMEL_ACTOR {a.get_actor_label()} {a.get_actor_location()}')
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if not (LEVEL.save_current_level() if refresh else u.EditorLoadingAndSavingUtils.save_map(world,MAP)):
    raise RuntimeError(MAP)
u.log('CB_ENAMEL_READY')
