"""Импорт пилотной площадки в отдельную карту через Unreal Editor -ExecutePythonScript."""
import json
import os
from pathlib import Path
import unreal as ue

ROOT = '/Game/LocalOnly/CBVillage'
LEVEL = ROOT + '/Village'
SOURCE = Path(os.environ.get('CB_VILLAGE_SOURCE', r'F:\ColdBlood\Assets\Pilot\CBVillage'))
ED = ue.EditorAssetLibrary
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
LEVELS = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def import_meshes(stem, group):
    dest = ROOT + '/' + group
    task = ue.AssetImportTask()
    task.set_editor_property('filename', str(SOURCE / (stem + '.glb')))
    task.set_editor_property('destination_path', dest)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', False)
    task.set_editor_property('save', True)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    results = task.get_objects()
    meshes = [a for a in results if isinstance(a, ue.StaticMesh)]
    if not meshes:
        for path in ED.list_assets(dest, recursive=True, include_folder=False):
            asset = ED.load_asset(path)
            if isinstance(asset, ue.StaticMesh):
                meshes.append(asset)
    require(meshes, 'Нет StaticMesh в ' + dest)
    return meshes


def place(mesh, collision):
    if collision:
        body = mesh.get_editor_property('body_setup')
        require(body is not None, 'Не создано тело коллизии')
        body.set_editor_property('collision_trace_flag',
                                 ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        require(ED.save_loaded_asset(mesh, only_if_is_dirty=False), 'Ошибка записи коллизии')
    actor = ACTORS.spawn_actor_from_object(mesh, ue.Vector(0, 0, 0))
    require(actor is not None, 'Ошибка размещения ' + mesh.get_name())
    component = actor.get_component_by_class(ue.StaticMeshComponent)
    component.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
    if collision:
        component.set_hidden_in_game(True)
        component.set_visibility(False)
        component.set_cast_shadow(False)
    actor.set_actor_label(('Collision_' if collision else 'Visual_') + mesh.get_name())
    return actor


def main():
    require(not ED.does_asset_exist(LEVEL), 'Карта уже существует. Перезапись отключена.')
    require(not ED.does_directory_exist(ROOT) or not ED.list_assets(ROOT, recursive=True),
            'Папка импорта занята. Проверьте уже созданные материалы.')
    for filename in ('CBVillage.glb', 'CBVillage_collision.glb'):
        require((SOURCE / filename).is_file(), 'Нет файла ' + filename)
    visual = import_meshes('CBVillage', 'Visual')
    collision = import_meshes('CBVillage_collision', 'Collision')
    require(LEVELS.new_level(LEVEL), 'Не создан новый уровень')
    for mesh in visual:
        place(mesh, False)
    bounds = []
    for mesh in collision:
        actor = place(mesh, True)
        origin, ext = actor.get_actor_bounds(False)
        bounds.append([[origin.x,origin.y,origin.z], [ext.x,ext.y,ext.z]])
    for axis in (0, 1):
        size = max(c[axis]+e[axis] for c,e in bounds)-min(c[axis]-e[axis] for c,e in bounds)
        require(5500 < size < 11000, f'Проверить масштаб оси {axis}, размер {size} см')
    ACTORS.spawn_actor_from_class(ue.DirectionalLight, ue.Vector(0,0,1800),
                                  ue.Rotator(roll=0,pitch=-48,yaw=34))
    ACTORS.spawn_actor_from_class(ue.SkyAtmosphere, ue.Vector(0,0,0))
    ACTORS.spawn_actor_from_class(ue.SkyLight, ue.Vector(0,0,900))
    require(LEVELS.save_current_level(), 'Ошибка сохранения уровня')
    report = dict(level=LEVEL, visual_meshes=len(visual), collision_meshes=len(collision),
                  collision_bounds_cm=bounds)
    ue.log('CB_VILLAGE_OK ' + json.dumps(report))


main()
