"""Обустройство копии CupCordon. Размеры UE в сантиметрах."""
from pathlib import Path
import unreal as u

ROOT = '/Game/LocalOnly/CBLivedCordon'
MAP = ROOT+'/LivedCordon'
SOURCE = Path(r'F:\ColdBlood\Assets\Pilot\Lived')
ED = u.EditorAssetLibrary
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)

# Сдвиги исходных вещей без замены материалов и без переноса очагов.
MOVES = {
    0:(153,204,-15,17), 1:(490,211,-17.5,-13),
    5:(102,222,-15,21), 10:(502,17,37,-12),
    11:(-2331,1850,-19,36), 12:(-2373,1860,-20,-9),
    16:(-2455,1700,-20,17),
}

# Зона, ключ OGF, x,y,z, поворот. Для повторов смещаем точку использования.
ITEMS = [
    (1,'taburet_village',169,356,-21.6,34),
    (1,'kitchen_lojka',508,52,37,88),
    (1,'dev_drink_stalker',541,36,37,-36),
    (2,'mattress02',-2538,1453,-20.4,2),
    (2,'mattress02',-2343,1662,-20.4,88),
    (2,'vedro_01',-2690,1446,-20.3,18),
    # Запасы в более мелком из двух подвалов. К стене прижат длинный борт.
    (3,'box_wood_02',144,-960,-271,90),
    (3,'box_wood_02',265,-930,-271,-7),
    (3,'dev_conserv',128,-987,-268.5,-15),
    (3,'dev_conserv',146,-982,-268.5,37),
    (3,'dev_drink_stalker',129,-965,-268.5,19),
    (3,'dev_bred',156,-942,-268.5,17),
    (4,'table_lamp_01',-534,-1613,-274,-90),
    (4,'box_metall_01',-517,-1660,-335.5,83),
    # Плита и радиатор уже есть. Табурет у торца стола.
    (5,'teapot_1',-687,2661,90.1,-93),
    (5,'stol_4',-766,2513,-10.1,90),
    (5,'bottle_3l',-795,2456,79.8,31),
    (5,'kitchen_tarelka2',-762,2561,79.8,-19),
    (5,'kitchen_lojka',-788,2560,79.9,7),
    (5,'dev_kolbasa',-750,2484,80,40),
    (5,'dev_conserv',-786,2523,79.8,-27),
    (5,'taburet_wood_01',-764,2631,-10.1,-8),
    (5,'bidon',-788,2266,-10.1,80),
    # Лавка под окном, личные вещи за пределами прохода.
    (6,'child_bench',1380,-771,33.7,0),
    (6,'priemnik_gorizont',1315,-778,85.7,0),
    (6,'dev_harmonica',1334,-761,87,14),
    (6,'item_sewingkit',1461,-772,85.7,-8),
    (6,'dev_rukzak',1276,-704,33.8,-12),
    (6,'dev_aptechka_low',1282,-762,85.6,2),
    (6,'dev_bandage',1490,-768,87,20),
    # Тиски зацеплены за переднюю кромку. Правая часть свободна для работы.
    (7,'stol_4',3547,-905,-18.7,0),
    (7,'tiski',3497,-866,71.2,0),
    (7,'dev_instrument_1',3590,-918,71.2,-6),
    (7,'box_wood_01',3686,-914,-18.7,0),
    (7,'box_paper',3682,-909,61.9,-6),
    (7,'box_metall_01',3577,-898,-18.7,5),
    # Две комнаты смены, по разные стороны дороги через деревню.
    (8,'mattress02',4480,-345,-19.1,0),
    (8,'dev_rukzak',4624,-365,-18.6,11),
    (8,'box_wood_02',4420,-438,31.4,-6),
    (8,'bottle_bar_stakan',4399,-422,31.2,5),
    (8,'mattress02',2948,2650,-10.8,89),
    (8,'item_sleepbag',3010,2760,-9.6,53),
    (8,'taburet_village',3079,2722,-10.4,-12),
    (9,'stul_wood_01',4046,2346,-42,-94),
    (9,'box_metall_01',4044,2418,-41.5,75),
    (10,'taburet_wood_01',-1838,1390,-55.4,18),
    (10,'box_wood_02',-1740,1412,-57.6,0),
]

# Позиция, цель, горизонтальное поле зрения и компенсация экспозиции.
VIEWS = [
    ((103,654,132),(313,154,32),77,1.6),
    ((374,353,115),(468,51,34),61,1.7),
    ((-2620,1617,128),(-2405,1780,5),90,1.5),
    ((-2360,1925,105),(-2543,1570,13),81,1.4),
    ((202,-1033,-85),(157,-956,-250),66,3.6),
    ((-232,-1280,-176),(-481,-1654,-250),73,1.6),
    ((-684,2290,151),(-742,2575,80),73,3.2),
    ((-633,2430,148),(-764,2549,78),74,3.1),
    ((1457,-556,172),(1366,-771,92),73,2.9),
    ((3380,-631,131),(3553,-907,54),68,2.5),
    ((4247,-485,121),(4500,-380,10),73,2.7),
    ((3123,2414,130),(2950,2634,21),74,2.7),
    ((4314,1959,123),(4140,2350,8),82,2.2),
    ((-1507,1065,103),(-1910,1331,7),74,1.6),
    ((2303,951,152),(1186,410,62),81,1.2),
    ((30,111,125),(183,77,32),68,1.7),
    ((-2545,1950,142),(-2460,1525,2),86,1.5),
    ((-220,418,126),(280,212,37),77,1.4),
]


def import_mesh(key):
    for base in ('/Game/LocalOnly/CBBaseCordon',ROOT):
        path = base+'/Input/'+key+'/StaticMeshes/'+key
        if ED.does_asset_exist(path):
            return ED.load_asset(path)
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
        'collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if not ED.save_loaded_asset(mesh,only_if_is_dirty=False):
        raise RuntimeError(key)
    return mesh


def stage():
    meshes = {k:import_mesh(k) for k in sorted({i[1] for i in ITEMS})}
    refresh = ED.does_asset_exist(MAP)
    if not LEVEL.load_level(MAP if refresh else '/Game/LocalOnly/CBCupCordon/CupCordon'):
        raise RuntimeError('Нет уровня')
    kept = {}
    for a in ACTORS.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(('RookieProp_','RookieView_')):
            if not ACTORS.destroy_actor(a):
                raise RuntimeError(label)
        elif label.startswith('CoC_'):
            kept[int(label.split('_')[1])] = a
    if len(kept)!=17:
        raise RuntimeError(str(kept))
    for idx,(x,y,z,angle) in MOVES.items():
        kept[idx].set_actor_location_and_rotation(u.Vector(x,y,z),u.Rotator(yaw=angle),False,True)
    for i,(area,key,x,y,z,angle) in enumerate(ITEMS):
        a = ACTORS.spawn_actor_from_object(meshes[key],u.Vector(x,y,z))
        a.set_actor_rotation(u.Rotator(yaw=angle,roll=180 if area==8 and key=='box_wood_02' else 0),False)
        a.set_actor_label(f'RookieProp_{area:02}_{i:02}_{key}')
        c = a.get_component_by_class(u.StaticMeshComponent)
        c.set_collision_profile_name('BlockAll' if key.startswith(('box_wood','stol','taburet','stul','child_bench','bidon','mattress')) else 'NoCollision')
        u.log(f'CB_PLACE {a.get_actor_label()} {a.get_actor_bounds(False)}')
    for i,(pos,target,fov,bias) in enumerate(VIEWS):
        loc = u.Vector(*pos)
        rot = u.MathLibrary.find_look_at_rotation(loc,u.Vector(*target))
        a = ACTORS.spawn_actor_from_class(u.CameraActor,loc,rot)
        a.set_actor_label(f'RookieView_{i:02}')
        a.set_editor_property('tags',[f'Rookie{i:02}'])
        c = a.get_component_by_class(u.CameraComponent)
        c.set_editor_property('constrain_aspect_ratio',False)
        c.set_field_of_view(fov)
        pp = c.get_editor_property('post_process_settings')
        pp.set_editor_property('override_auto_exposure_bias',True)
        pp.set_editor_property('auto_exposure_bias',bias)
        c.set_editor_property('post_process_settings',pp)
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if not (LEVEL.save_current_level() if refresh else u.EditorLoadingAndSavingUtils.save_map(world,MAP)):
        raise RuntimeError(MAP)
    u.log(f'CB_LIVED_READY {len(ITEMS)+len(kept)} {len(VIEWS)}')


stage()
