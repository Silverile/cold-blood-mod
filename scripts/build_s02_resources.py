#!/usr/bin/env python3
"""Build CP1251 CoC slice02 resources; never writes game directories."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
from merge_s02_resources import merge_bar,merge_system
ROOT=Path(__file__).resolve().parents[1]
C=ROOT/'mod/gamedata/configs'
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base-bar',type=Path);p.add_argument('--base-system',type=Path);a=p.parse_args()
bar=C/'gameplay/character_desc_bar.xml';system=C/'system.ltx'
if not a.base_bar and not bar.exists():p.error('First build requires --base-bar from your own unpacked CoC configs.db')
bar.write_bytes(merge_bar((a.base_bar or bar).read_bytes()))
system.write_bytes(merge_system((a.base_system or system).read_bytes()))
S={
'TOPIC_P':'Петренко. По старой службе.', 'TOPIC_V':'Нужен доступ к архиву.',
'NOTICE':'Внимание. «Монолит» назначил награду за живого сталкера в сером камуфляже с бесшумным оружием. Приметы переданы постам.',
'START':'Найти Петренко в ангаре «Долга» в Баре. Тестовая сборка: бессмертие включено.',
'P_001':'Серый. Знакомая выправка. По сети тебя уже ищут. Откуда столько внимания?',
'P_002':'Нужен архив. Остальное не твоё дело.',
'P_003':'Бывшим сослуживцам помогаю. Но архив — с разрешения Воронина. Он в бункере. Скажи, что от меня.',
'P_REPEAT':'Воронин ждёт. В ангаре без команды ничего не трогай.',
'V_001':'Петренко поручился за тебя. Прежде чем открыть архив, объясни, что ищешь.',
'LEGEND':'Нужно уничтожить ракетный комплекс, доставшийся «Монолиту».',
'HALF':'Комплекс ищу. На Агропроме уже побывал.',
'REFUSE':'Ведомство не отчитывается.',
'V_REFUSE':'Тогда архива не будет. Захочешь договориться — возвращайся.',
'V_LEGEND':'Осторожничаешь. Ладно. Помощь за помощь: уберёшь Гурона, полевого командира «Монолита».',
'V_HALF':'Агропром, значит. Ценю прямоту. Людей возьмёшь моих. Условие то же: Гурон должен исчезнуть.',
'SNIPER':'Снайперская засада.',
'V_SNIPER':'Не выйдет. Он без армии не ходит. Нужен предлог подпустить его близко.',
'FAKE':'Ложная сделка. Твои люди поймали «серого» и хотят продать.',
'V_FAKE':'Сводники. Сойдёт. На Складах у них вертолёт в ангаре. Вот план базы. Корсар, Мракобес и Бульба ждут во дворе у выхода из бара «Сто рентген».',
'ACCEPT':'Договорились.',
'V_DONE':'План у тебя. Встреться с отрядом во дворе у выхода из «Ста рентген». Командовать на месте будешь сам.',
'MAP_NAME':'План базы на Военных Складах',
'MAP_DESC':'План, выданный Ворониным: вертолёт «Монолита» убран в ангар на Военных Складах. Доступ к архиву — после операции против Гурона. Рабочая записка прототипа.',
'MAP_RECEIVED':'Получено: план базы на Военных Складах. Встретиться с отрядом у выхода из бара «Сто рентген».',
'KORSAR':'Корсар','MRAKOBES':'Мракобес','BULBA':'Бульба',
'M_001':'Ты и есть «серый»? Этот нас первым продаст, если прижмёт. Ладно, майор. Веди.',
'B_001':'Не слушай Леонида. Он ворчит, когда нервничает. Мы готовы.',
'K_001':'Корсар. Пулемёт мой. Дорогу показывай.',
'FOLLOW':'За мной.',
'WAIT':'Ждать здесь.',
'ACK':'Понял.',
'FOLLOW_ACK':'Идём за тобой. Не убегай далеко.',
'WAIT_ACK':'Держим место. Возвращайся.',
'FOLLOW_NEWS':'Отряд следует за вами. Пройдите обычный переход Бар → Дикая территория; затем вернитесь.',
'WILD':'Дикая территория: отряд перенесён на этот уровень. Проверьте, что живые бойцы подошли к вам.',
'BACK':'Отряд вернулся в Бар. Первая итерация сопровождения выполнена; постановка сделки будет следующим шагом.',
'K_DEAD':'Корсар погиб. Замены не дадут. Его позицию в операции держать некому.',
'FAILED':'Мракобес или Бульба потерян до сюжетной сцены. Тест остановлен: загрузите сохранение до потери NPC.',
'MISSING':'Один из отслеживаемых бойцов отсутствует. Копия не создана; проверьте лог CB_S02 и загрузите прежнее сохранение.',
'OUTSIDE':'Сопровождение этой итерации ограничено Баром и Дикой территорией. Отряд не переносится на другие уровни.',
'OFFLINE':'Не найден штатный Петренко или Воронин. Дубликат не создаётся: проверьте состояние базы «Долга».',
}
S.update({'SCENE_PREPARE':'Занять позиции на Стройке. Тест 2a.', 'SCENE_PREPARE_ACK':'Сначала очистим площадку от посторонних. Затем займём места.', 'SCENE_CANCEL':'Отменить расстановку. Снова за мной.', 'SCENE_CANCEL_ACK':'Снимаемся. Посторонние возвращаются к обычной жизни.', 'SCENE_CLEARING':'Тест 2a: местные отряды временно выводятся offline. Дождитесь расстановки.', 'SCENE_BLOCKED':'Площадка ещё не изолирована: есть online-отряд или защищённый NPC. Делегация не запускается. При необходимости отмените сцену.', 'SCENE_READY':'Тест 2a: позиции заняты, запрошено сохранение cb_s02_stroyka_2a. Осмотрите верхний этаж и фланг Корсара. Делегация и бой будут в 2b.', 'SCENE_CANCELLED':'Расстановка отменена. Переключатели местных отрядов и респавн восстановлены.', 'SCENE_MISSING':'Для постановки нужны живые Мракобес и Бульба. Загрузите прежнее сохранение.'})
scene=__import__('json').loads((C/'scripts/cb_s02/scene_sites.json').read_text())
S['SCENE_READY']='Позиции заняты. Контрольная точка cb_s02_stroyka_2a. У Бульбы можно поставить растяжку; у Мракобеса — начать ожидание гостей.'
import re,json
assert set(scene)=={'level','center_path','radius','prepare_distance','positions','respawn_smarts'}
assert set(scene['positions'])=={'korsar','mrakobes','bulba'}
assert 10<=scene['radius']<=150 and 10<=scene['prepare_distance']<=150
assert all(re.fullmatch(r'[a-z0-9_]+',v) for v in [scene['level'],scene['center_path'],*scene['positions'].values(),*scene['respawn_smarts']])
def lua(v):
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,dict):return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
    if isinstance(v,list):return '{'+','.join(lua(x) for x in v)+'}'
    return str(v)
(ROOT/'mod/gamedata/scripts/cb_s02_scene_sites.script').write_text('-- Generated from scene_sites.json.\nconfig='+lua(scene)+'\n',encoding='ascii')
for lang in ['rus','eng']:
    path=C/f'text/{lang}/st_cb_s02.xml';path.parent.mkdir(parents=True,exist_ok=True)
    t=ET.Element('string_table')
    for k,v in S.items():ET.SubElement(ET.SubElement(t,'string',id='CB_S02_'+k),'text').text=v
    for k,v in json.loads((C/'scripts/cb_s02/battle_strings.json').read_text(encoding='utf-8')).items():
        ET.SubElement(ET.SubElement(t,'string',id=k),'text').text=v
    ET.indent(t);ET.ElementTree(t).write(path,encoding='windows-1251',xml_declaration=True)
profiles=ET.Element('xml');characters=ET.Element('xml');dialogs=ET.Element('game_dialogs')
for role in ['petrenko','voronin','korsar','mrakobes','bulba']:
    d=ET.SubElement(dialogs,'dialog',id='cb_s02_'+role)
    ET.SubElement(d,'precondition').text='cb_s02.is_'+role
    ET.SubElement(d,'init_func').text='cb_s02.init_'+role
for role in ['korsar','mrakobes','bulba']:
    ident='cb_s02_'+role;ch=ET.SubElement(profiles,'character',id=ident)
    ET.SubElement(ch,'class').text=ident;ET.SubElement(ch,'specific_character').text=ident
    sp=ET.SubElement(characters,'specific_character',id=ident,no_random='1')
    # Native CoC mercenary suits: visual disguise only, actual community remains Duty.
    fields={'name':'CB_S02_'+role.upper(),'icon':'ui_inGame2_merc_2','class':ident,'community':'dolg','terrain_sect':'stalker_terrain','rank':'800','reputation':'0','visual':'actors\\stalker_merc\\stalker_merc2'+{'korsar':'a','mrakobes':'b','bulba':'c'}[role],'snd_config':'characters_voice\\human_01\\dolg\\','supplies':'[spawn] \\n wpn_ak74 \\n ammo_5.45x39_fmj = 3 \\n device_torch \\n','start_dialog':'cb_s02_'+role}
    for k,v in fields.items():ET.SubElement(sp,k).text=v
    ET.SubElement(sp,'money',min='0',max='0',infinitive='0')
for role in ['commander','rifle','exo','gauss']:
    ident='cb_s02_delegate_'+role
    ch=ET.SubElement(profiles,'character',id=ident)
    ET.SubElement(ch,'class').text=ident;ET.SubElement(ch,'specific_character').text=ident
    sp=ET.SubElement(characters,'specific_character',id=ident,no_random='1')
    weapon,ammo=('wpn_gauss','ammo_gauss') if role=='gauss' else ('wpn_groza','ammo_9x39_ap') if role=='exo' else ('wpn_ak74','ammo_5.45x39_fmj')
    fields={'name':'CB2_MONOLITH','icon':'ui_inGame2_monolit_2','class':ident,'community':'monolith','terrain_sect':'stalker_terrain','rank':'900','reputation':'0','visual':'actors\\stalker_monolith\\stalker_monolith_'+('4' if role=='exo' else '2'),'snd_config':'characters_voice\\human_01\\monolith\\','supplies':'[spawn] \\n '+weapon+' \\n '+ammo+' = 3 \\n device_torch \\n'}
    for k,v in fields.items():ET.SubElement(sp,k).text=v
    ET.SubElement(sp,'money',min='0',max='0',infinitive='0')
for name,tree in [('cb_s02_profiles',profiles),('cb_s02_characters',characters),('cb_s02_dialogs',dialogs)]:
    ET.indent(tree);ET.ElementTree(tree).write(C/f'gameplay/{name}.xml',encoding='windows-1251',xml_declaration=True)
parts=['; CB_S02 iteration1, CoC1.4.22. Independent from cb_s01.']
for role in ['commander','rifle','exo','gauss']:
    parts.append(f'[cb_s02_delegate_{role}]:stalker\ncharacter_profile = cb_s02_delegate_{role}\ncommunity = monolith\ncustom_data = scripts\\cb_s02\\delegate.ltx\nspec_rank = master\n')
(C/'scripts/cb_s02/delegate.ltx').write_text('[logic]\nactive = remark@arrival\n\n[remark@arrival]\nanim = guard\nmeet = no_meet\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\ngather_items_enabled = false\nhelp_wounded_enabled = false\ncorpse_detection_enabled = false\n',encoding='ascii')
(C/'scripts/cb_s02/battle.ltx').write_text('[logic]\nactive = remark@battle\n\n[remark@battle]\nanim = sit\nmeet = no_meet\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\ngather_items_enabled = false\nhelp_wounded_enabled = false\ncorpse_detection_enabled = false\n\n[beh@approach]\nbehavior_state = beh_move\ntarget = lvid:16592\nwalk_dist = 1000\njog_dist = 2000\nnear_desired_dist = 1\nfar_desired_dist = 1\nwalk_anim = patrol\njog_anim = patrol\nrun_anim = patrol\nwait_anim = guard\ndelay_anim = guard\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\nmeet = no_meet\n',encoding='ascii')
for role in ['korsar','mrakobes','bulba']:
    parts.append(f'[cb_s02_{role}]:stalker\ncharacter_profile = cb_s02_{role}\ncommunity = dolg\ncustom_data = scripts\\cb_s02\\{role}.ltx\nspec_rank = veteran\n')
    logic='''[logic]
active = remark@wait

[remark@wait]
anim = guard
combat_ignore_cond = false
combat_ignore_keep_when_attacked = false
invulnerable = INVI
meet = meet@cb

[beh@follow]
behavior_state = beh_move
target = actor
walk_dist = 5
jog_dist = 10
near_desired_dist = DIST
far_desired_dist = DIST
keep_distance = near
walk_anim = patrol
jog_anim = rush
run_anim = assault
wait_anim = guard
delay_anim = guard
use_camp = false
gather_items_enabled = false
help_wounded_enabled = false
corpse_detection_enabled = false
combat_ignore_cond = false
combat_ignore_keep_when_attacked = false
invulnerable = INVI
meet = meet@cb

[meet@cb]
use = true
use_wpn = true
meet_dialog = cb_s02_ROLE
close_snd_hello = nil
close_snd_bye = nil
'''.replace('INVI','false' if role=='korsar' else 'true').replace('DIST',str({'korsar':4,'mrakobes':6,'bulba':8}[role])).replace('ROLE',role)
    logic += '\n[walker@scene]\npath_walk = '+scene['positions'][role]+'\ndef_state_standing = guard\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\ninvulnerable = '+('false' if role=='korsar' else 'true')+'\nmeet = meet@cb\ngather_items_enabled = false\nhelp_wounded_enabled = false\ncorpse_detection_enabled = false\nuse_camp = false\n'
    out=C/f'scripts/cb_s02/{role}.ltx';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(logic,encoding='ascii')
parts.append('[cb_s02_base_map]:device_pda\nvisual = dynamics\\equipments\\quest\\notes_writing_book_1.ogf\ninv_weight = 0.05\ninv_grid_width = 2\ninv_grid_height = 1\ninv_grid_x = 2\ninv_grid_y = 7\ncost = 0\ninv_name = CB_S02_MAP_NAME\ninv_name_short = CB_S02_MAP_NAME\ndescription = CB_S02_MAP_DESC\nquest_item = true\ncan_trade = false\ndefault_to_ruck = true\n')
(C/'misc/items/cb_s02.ltx').write_text('\n'.join(parts),encoding='ascii')
print('Built CB_S02 resources; native topics merged; game directories unchanged')
