"""Настилы, ночлег, гитара и свет в подвале с исходной радиостанцией."""
import unreal as u
from pathlib import Path

ROOT='/Game/LocalOnly/CBAshCordon'
ED=u.EditorAssetLibrary
LEVEL=u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS=u.get_editor_subsystem(u.EditorActorSubsystem)


def threshold(x,y,z,angle,length):
    cube=ED.load_asset('/Engine/BasicShapes/Cube')
    oak=ED.load_asset(ROOT+'/PBR/M_CB_Oak')
    for i in range(5):
        a=ACTORS.spawn_actor_from_object(cube,u.Vector(x+(i-2)*22,y,z))
        a.set_actor_label('Ash_Step_'+str(int(x))+'_'+str(i))
        a.set_actor_rotation(u.Rotator(pitch=angle,yaw=90,roll=0),False)
        a.set_actor_scale3d(u.Vector(length,.216,.062))
        c=a.get_component_by_class(u.StaticMeshComponent)
        c.set_material(0,oak)
        c.set_collision_profile_name('BlockAll')


def light(label,xyz,rgb,power):
    a=ACTORS.spawn_actor_from_class(u.PointLight,u.Vector(*xyz))
    a.set_actor_label(label)
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_intensity(power)
    c.set_light_color(u.LinearColor(*rgb,1))
    c.set_attenuation_radius(510.)
    c.set_source_radius(15.)


if not LEVEL.load_level(ROOT+'/AshCordon'):
    raise RuntimeError('AshCordon')
all_actors=ACTORS.get_all_level_actors()
if any(a.get_actor_label()=='Ash_Refuge' for a in all_actors):
    raise RuntimeError('Ночлег уже установлен')
if not ED.does_asset_exist(ROOT+'/Lodging/Lodging/StaticMeshes/Refuge'):
    task=u.AssetImportTask()
    task.filename=str(Path(r'F:\ColdBlood\Assets\Pilot\Ash\Lodging.glb'))
    task.destination_path=ROOT+'/Lodging'
    task.automated=True
    task.save=True
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
for key in ('Refuge','Guitar'):
    mesh=ED.load_asset(ROOT+'/Lodging/Lodging/StaticMeshes/'+key)
    sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    settings=sub.get_nanite_settings(mesh)
    settings.enabled=False
    sub.set_nanite_settings(mesh,settings,True)
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if not ED.save_loaded_asset(mesh,only_if_is_dirty=False):
        raise RuntimeError(key)
    a=ACTORS.spawn_actor_from_object(mesh,u.Vector(0,0,0))
    a.set_actor_label('Ash_'+key)
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.set_collision_profile_name('BlockAll')
    for i,mat in enumerate(c.get_materials()):
        k=mat.get_name().removeprefix('VDetail')
        if k!='Dark':
            shader=ED.load_asset(ROOT+'/PBR/M_CB_'+k)
            if not shader:
                raise RuntimeError(k)
            c.set_material(i,shader)
if not any(a.get_actor_label().startswith('Ash_Step_-139') for a in all_actors):
    threshold(-139.9,-31,10.6,-14.5,1.59)
threshold(768,-341,-4.1,-13.1,1.05)
heat=next(a for a in all_actors if a.get_actor_label()=='Ash_Heat')
copy=ACTORS.duplicate_actor(heat,offset=u.Vector(-2840,1608,-2))
copy.set_actor_label('Ash_RefugeFire')
light('Ash_RefugeGlow',(-2522,1851,56),(1,.278,.079),11.)
light('Ash_CellarBulb',(-338,-1440,-142),(.69,.78,.62),6.6)
if not LEVEL.save_current_level():
    raise RuntimeError('Не сохранился уровень')
u.log('CB_BEDS_READY')
