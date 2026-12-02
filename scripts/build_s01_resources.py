#!/usr/bin/env python3
"""Regenerate cb_s01 XML/LTX from the dialogue CSV; optional merge of an unpacked CoC system.ltx."""
import sys,csv,re,hashlib,argparse,json,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from merge_s01_system import merge
from merge_s01_sidorovich import merge as merge_sid
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-system',type=Path,help='optional unpacked system.ltx to merge; no installation')
parser.add_argument('--base-sidorovich',type=Path,help='optional unpacked character_desc_escape.xml; append native actor_dialog without rewriting original bytes')
args=parser.parse_args()
project=Path(__file__).resolve().parents[1]
root=project/'mod/gamedata/configs'
base=None
if args.base_system:
    base=args.base_system.read_bytes();(root/'system.ltx').write_bytes(merge(base))
if args.base_sidorovich:
    (root/'gameplay/character_desc_escape.xml').write_bytes(merge_sid(args.base_sidorovich.read_bytes()))
strings={}
for r in csv.DictReader((project/'mod/text/slice01_ru.csv').open(encoding='utf-8-sig',newline='')):
    text=r['Text']
    if r['Speaker']=='Kalter' and text.startswith('(') and text.endswith(')'):text=text[1:-1]
    else:text=re.sub(r'\([^)]*\)\s*','',text)
    strings[r['ID']]=text.strip()
extra={'CB_S01_X_ACK':'Понял.','CB_S01_X_NEXT':'Дальше.','CB_S01_X_CONTACT':'Сидорович','CB_S01_X_SHPALA':'Шпала','CB_S01_X_CHUPRENKO':'Капитан Чупренко','CB_S01_X_START':'Гость от Ведомства: найти Сидоровича в бункере на Кордоне.','CB_S01_X_BRIEFED':'Задание: найти Чупренко и блок управления во дворе НИИ «Агропром».','CB_S01_X_TRAP_WAIT':'Уйдите с Кордона и вернитесь, прежде чем повторять проверку.','CB_S01_X_ITER_END':'Плата у вас. Можно вернуться к Сидоровичу и сдать её Ведомству.','CB_S01_X_CHIP_NAME':'Плата ЦМТ','CB_S01_X_LEDGER_NAME':'Записи Чупренко','CB_S01_X_ORDERS_NAME':'Указание Ведомства','CB_S01_X_CHIP_BOX':'Блок управления «Пурги-Д»','CB_S01_X_LEDGER_BOX':'Тайник Чупренко'}
extra["CB_S01_X_DEV_GOD"]="Тестовая сборка: бессмертие включено. Выключить: cb_tp.god(false)."
extra.update({'CB_S01_X_BOLTS_NAME':'Мешочек болтов','CB_S01_X_BOLTS_DESC':'Мешочек болтов от осведомителя. Бросайте болт перед собой, чтобы проверять аномалии. Памятный предмет брифинга; штатный болт для броска остаётся отдельным предметом.','CB_S01_X_BOLTS_RECEIVED':'Получено от осведомителя: мешочек болтов.'})
extra.update({'CB_S01_X_CONTACT_TOPIC':'По делу Ведомства.','CB_S01_X_RETURN_DONE':'Плату отправил. Ждите указаний, майор.'})
extra.update({'CB_S01_X_RADIO_TOPIC':'Связаться с «Индейцем» по рации Шпалы.','CB_S01_X_RADIO_OPEN':'Рация: канал «Эол». На другом конце — Индеец. Выберите сообщение.','CB_S01_X_RADIO_WAIT':'Рация: встреча назначена у восточной окраины деревни. Координаты в ПДА.','CB_S01_X_MEETING':'Тест: Радист ждёт у восточной окраины деревни новичков. Без ограничения по времени.','CB_S01_X_RADIST':'Радист «Монолита»','CB_S01_X_GUARD':'Охранник Радиста','CB_S01_X_RECOVERY_BOX':'Тайник обмена с «Монолитом»','CB_S01_X_HOOP_NAME':'Обруч Медузы','CB_S01_X_HOOP_DESC':'Синий мерцающий обруч, полученный в обмен на плату ЦМТ. Тест механики: временная модель Медузы, без паралича и иных эффектов.','CB_S01_X_EXCHANGE_PENDING':'Передача платы подтверждается. Дождитесь получения обруча.','CB_S01_X_RECOVERY_READY':'Плата принята тайником. Откройте его и заберите обруч.','CB_S01_X_RADIST_BUSY':'Обмен завершён или недоступен.','CB_S01_X_DEBUG_B':'Тест ветки «Эол»: плата выдана заново. Свяжитесь с Индейцем по рации Шпалы.','CB_S01_X_RECOVERY_DONE':'Обруч уже передан.','CB_S01_X_RECOVERY_RESUME':'Сделка в силе. Тайник отмечен на карте.'})
extra.update({"CB_S01_X_UNKNOWN":"Неизвестный отправитель","CB_S01_X_STRATEG":"Стратег","CB_S01_X_INDEEC":"Индеец","CB_S01_X_GUARD_WAIT":"Говори с Радистом. Я здесь только для страховки."})
strings.update(extra)
meeting=json.loads((root/'scripts/cb_s01/meeting.json').read_text())
assert set(meeting)=={'level','radist_path','guard_path','cache_path'}
assert all(re.fullmatch(r'[a-z0-9_]+',v) for v in meeting.values())
(project/'mod/gamedata/scripts/cb_s01_sites.script').write_text('-- Generated from configs/scripts/cb_s01/meeting.json; point 0 only.\nmeeting = {\n'+''.join('    '+k+'="'+v+'",\n' for k,v in meeting.items())+'}\n',encoding='ascii')
for lang in ['rus','eng']:
    table=ET.Element('string_table')
    for k,v in sorted(strings.items()):ET.SubElement(ET.SubElement(table,'string',id=k),'text').text=v
    ET.indent(table);ET.ElementTree(table).write(root/f'text/{lang}/st_cb_s01.xml',encoding='windows-1251',xml_declaration=True)
profiles=ET.Element('xml');characters=ET.Element('xml')
for role,title,visual,dialog in [('informant','CB_S01_X_CONTACT','actors\\stalker_neutral\\stalker_neytral_balon_1','cb_s01_contact'),('shpala','CB_S01_X_SHPALA','actors\\stalker_neutral\\stalker_neutral_1','cb_s01_shpala'),('chup','CB_S01_X_CHUPRENKO','actors\\stalker_soldier\\stalker_soldier_3_beret','cb_s01_chup'),('radist','CB_S01_X_RADIST','actors\\stalker_monolith\\stalker_monolith_2','cb_s01_radist'),('guard','CB_S01_X_GUARD','actors\\stalker_monolith\\stalker_monolith_2','cb_s01_guard')]:
    ident='cb_s01_'+role
    ch=ET.SubElement(profiles,'character',id=ident);ET.SubElement(ch,'class').text=ident;ET.SubElement(ch,'specific_character').text=ident
    sp=ET.SubElement(characters,'specific_character',id=ident,no_random='1')
    fields={'name':title,'icon':'ui_inGame2_neutral_1','class':ident,'community':'army' if role=='chup' else ('trader' if role in ['radist','guard'] else 'stalker'),'terrain_sect':'stalker_terrain','rank':'500','reputation':'0','visual':visual,'snd_config':'characters_voice\\human_01\\stalker\\','supplies':'[spawn] \\n wpn_pm \\n ammo_9x18_fmj = 2 \\n device_torch \\n','start_dialog':dialog}
    for k,v in fields.items():ET.SubElement(sp,k).text=v
    ET.SubElement(sp,'money',min='100',max='100',infinitive='0')
for name,tree in [('cb_s01_profiles',profiles),('cb_s01_characters',characters)]:
    ET.indent(tree);ET.ElementTree(tree).write(root/f'gameplay/{name}.xml',encoding='windows-1251',xml_declaration=True)
dialogs=ET.Element('game_dialogs')
for role in ['contact','shpala','chup','radist','guard']:
    d=ET.SubElement(dialogs,'dialog',id='cb_s01_'+role)
    ET.SubElement(d,'precondition').text='cb_s01.is_'+role
    ET.SubElement(d,'init_func').text='cb_s01.init_'+role
ET.indent(dialogs);ET.ElementTree(dialogs).write(root/'gameplay/cb_s01_dialogs.xml',encoding='windows-1251',xml_declaration=True)
paths={'informant':'esc_smart_terrain_2_12_home_2','shpala':'esc_smart_terrain_2_12_assaulter_1_walk','chup':'agr_smart_terrain_1_6_walker_2_walk'}
for role,path in paths.items():
    trade='trade = misc\\trade\\trade_sidorovich.ltx\n' if role=='informant' else ''
    text=f'[logic]\nactive = walker@idle\n{trade}\n[walker@idle]\npath_walk = {path}\ndef_state_standing = guard\ninvulnerable = {"false" if role=="chup" else "true"}\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\nmeet = meet@cb\n\n[meet@cb]\nuse = true\nuse_wpn = true\nmeet_dialog = cb_s01_{"contact" if role=="informant" else role}\nclose_snd_hello = nil\nclose_snd_bye = nil\n'
    if role=='chup':text+=f'\n[walker@fight]\npath_walk = {path}\ndef_state_standing = guard\ninvulnerable = false\ncombat_ignore_cond = false\ncombat_ignore_keep_when_attacked = false\nmeet = no_meet\n'
    (root/f'scripts/cb_s01/{role}.ltx').write_text(text,encoding='ascii')
for role in ['radist','guard']:
    # Remark deliberately stands at the spawn position; no multi-point walker route.
    logic='[logic]\nactive = remark@idle\n\n[remark@idle]\nanim = guard\ncombat_ignore_cond = true\ncombat_ignore_keep_when_attacked = true\ninvulnerable = '+('false' if role=='radist' else 'true')+'\nmeet = meet@cb\n\n[meet@cb]\nuse = true\nuse_wpn = true\nmeet_dialog = cb_s01_'+role+'\nclose_snd_hello = nil\nclose_snd_bye = nil\n'
    (root/f'scripts/cb_s01/{role}.ltx').write_text(logic,encoding='ascii')
paths.update({'radist':meeting['radist_path'],'guard':meeting['guard_path']})
parts=['; CoC 1.4.22; temporary vanilla models/icons.']
for role in paths:
    parts.append(f'[cb_s01_{role}]:stalker\ncharacter_profile = cb_s01_{role}\ncommunity = {"army" if role=="chup" else ("trader" if role in ["radist","guard"] else "stalker")}\ncustom_data = scripts\\cb_s01\\{role}.ltx\nspec_rank = veteran\n')
for kind,name,desc in [('hoop','CB_S01_X_HOOP_NAME','CB_S01_X_HOOP_DESC'),('chip','CB_S01_X_CHIP_NAME','CB_S01_PRK_001'),('ledger','CB_S01_X_LEDGER_NAME','CB_S01_LED_002'),('orders','CB_S01_X_ORDERS_NAME','CB_S01_ORD_002')]:
    visual='dynamics\\artefacts\\af_medusa.ogf' if kind=='hoop' else 'dynamics\\equipments\\quest\\notes_writing_book_1.ogf'
    parts.append(f'[cb_item_{kind}]:device_pda\nvisual = {visual}\ninv_weight = 0.05\ninv_grid_width = {1 if kind=="hoop" else 2}\ninv_grid_height = 1\ninv_grid_x = {0 if kind=="hoop" else 2}\ninv_grid_y = {1 if kind=="hoop" else 7}\ncost = 0\ninv_name = {name}\ninv_name_short = {name}\ndescription = {desc}\nquest_item = {"false" if kind=="chip" else "true"}\ncan_trade = false\ndefault_to_ruck = true\n')
parts.append('[cb_item_bolt_pouch]:device_pda\nvisual = dynamics\\devices\\dev_bolt\\dev_bolt.ogf\ninv_weight = 0.1\ninv_grid_width = 1\ninv_grid_height = 1\ninv_grid_x = 0\ninv_grid_y = 0\ncost = 0\ninv_name = CB_S01_X_BOLTS_NAME\ninv_name_short = CB_S01_X_BOLTS_NAME\ndescription = CB_S01_X_BOLTS_DESC\nquest_item = true\ncan_trade = false\ndefault_to_ruck = true\n')
for kind in ['chip','ledger','exchange']:
    parts.append(f'[cb_s01_{kind}_box]:inventory_box\nvisual = cb\\s01\\{"ledger" if kind=="exchange" else kind}_box.ogf\ncustom_data = scripts\\cb_s01\\box.ltx\n')
(root/'scripts/cb_s01/box.ltx').write_text('[logic]\nactive = ph_idle@cb_s01\n\n[ph_idle@cb_s01]\nnonscript_usable = true\n',encoding='ascii')
(root/'misc/items/cb_s01.ltx').write_text('\n'.join(parts),encoding='ascii')
source_path=project/'tools/engine_tests/cb_s01_sources.json'
meta=json.loads(source_path.read_text()) if source_path.exists() else {}
if base is not None:
    meta['system_baseline_sha256']=hashlib.sha256(base).hexdigest()
meta.update({'system_baseline':'installed CoC configs.db/configs/system.ltx','storage':'alife_storage_manager.get_state(), full-table marshal in paired .scoc','encoding':'windows-1251 XML in rus and eng; addon default rus, empty font_prefix; original installation eng','temporary_item_base':'device_pda with vanilla quest-book visual/grid; no inherited story_id','container_base':'inventory_box (S_INVBOX, cform skeleton), visible material copies cb/s01/chip_box and ledger_box of native equipment_cache boxes; explicit ph_idle nonscript_usable=true'})
source_path.write_text(json.dumps(meta,indent=2)+'\n')
(root/'localization.ltx').write_text('[string_table]\nfont_prefix =\nlanguage = rus\n',encoding='ascii')
print('Built cb_s01 resources; game directories unchanged')
