"""Добавить облицовку к созданному уровню ArtCordon."""
import unreal as u

ROOT = '/Game/LocalOnly/CBArtCordon'
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
ed = u.EditorAssetLibrary
if not level.load_level(ROOT+'/ArtCordon'):
    raise RuntimeError('ArtCordon')
if any(a.get_actor_label() == 'CB_FrontBoards' for a in actors.get_all_level_actors()):
    raise RuntimeError('Забор уже установлен')

path = ROOT+'/Input/CBFront/StaticMeshes/CBFront'
if not ed.does_asset_exist(path):
    task = u.AssetImportTask()
    task.filename = r'F:\ColdBlood\Assets\Pilot\Surfaces\CBFront.glb'
    task.destination_path = ROOT+'/Input'
    task.automated = True
    task.save = True
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh = ed.load_asset(path)
sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
settings = sub.get_nanite_settings(mesh)
if settings.enabled:
    settings.enabled = False
    sub.set_nanite_settings(mesh,settings,True)
    if not ed.save_loaded_asset(mesh, only_if_is_dirty=False):
        raise RuntimeError(path)
actor = actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
actor.set_actor_label('CB_FrontBoards')
component = actor.get_component_by_class(u.StaticMeshComponent)
component.set_collision_profile_name('NoCollision')
wood = {'CBTimberRight':'155_wood_wood_veranda_01','CBTimberLeft':'156_wood_wood_veranda_02'}
count = 0
for i,m in enumerate(component.get_materials()):
    if m.get_name() in wood:
        mat = ed.load_asset(ROOT+'/Shaders/CB_M_l01_escape_'+wood[m.get_name()])
        if not mat:
            raise RuntimeError(m.get_name())
        component.set_material(i,mat)
        count += 1
if count != 2:
    raise RuntimeError(str(component.get_materials()))
for j, rgb in enumerate([(.068,.056,.02),(.1,.078,.028),(.052,.055,.021),(.045,.037,.03),(.083,.068,.051)]):
    mat = ed.load_asset(ROOT+'/Input/CBVerge/Materials/CBField'+str(j))
    ml = u.MaterialEditingLibrary
    if ml.set_material_instance_vector_parameter_value(mat,'BaseColorFactor',u.LinearColor(*rgb,1)):
        ml.update_material_instance(mat)
        ed.save_loaded_asset(mat,only_if_is_dirty=False)
if not level.save_current_level():
    raise RuntimeError('ArtCordon')
u.log('CB_FENCE_READY')
