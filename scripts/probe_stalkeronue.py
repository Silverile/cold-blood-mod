"""Проверка карт и интерфейсов среза 01 без запуска Unreal Editor."""
import argparse
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def revision(path):
    return subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
    ).strip()


def probe(project):
    engine = project / "Source/XRayEngine"
    descriptor = json.loads((project / "Stalker.uproject").read_text(encoding="utf-8-sig"))
    config = (project / "Config/DefaultGame.ini").read_text(encoding="utf-8-sig")
    script = (ROOT / "mod/gamedata/scripts/cb_s01.script").read_bytes().decode("cp1251")
    methods = set(re.findall(r"\b(?:dialog|phrase|helper):(\w+)\(", script))
    callbacks = sorted(set(re.findall(r'RegisterScriptCallback\("([^"]+)"', script)))
    if not methods or not callbacks:
        raise ValueError("В cb_s01 не найдены методы диалога или события. Проверьте формат скрипта.")
    result = {
        "project": revision(project),
        "engine": revision(engine),
        "unreal": descriptor["EngineAssociation"],
        "required_dialog_methods": sorted(methods),
        "callbacks": callbacks,
        "games": {},
    }
    for game, module, data in [
        ("SOC", "XrGameSOC", "gamedata_soc"),
        ("COP", "XrGame", "gamedata"),
        ("CS", "XrGameCS", "gamedata_cs"),
    ]:
        line = next(s for s in config.splitlines() if s.startswith(f"Levels{game}="))
        maps = re.findall(r'Map="/Game/([^".]+)', line)
        if not maps:
            raise ValueError(f"Формат Levels{game} не распознан")
        missing = [m for m in maps if not (project / "Content" / (m + ".umap")).is_file()]
        bindings = engine / "Source" / module / "PhraseDialog_script.cpp"
        exports = set(re.findall(rb'\.def\s*\(\s*"(\w+)"', bindings.read_bytes()))
        scripts = sorted((project / data / "scripts").rglob("*.script"))
        if not scripts or not exports:
            raise ValueError(f"Проверьте наличие скриптов и привязок Lua для {game}")
        symbols = ["RegisterScriptCallback", "alife_storage_manager", "USE_MARSHAL"]
        counts = dict.fromkeys(symbols, 0)
        for path in scripts:
            raw = path.read_bytes()
            for name in symbols:
                counts[name] += int(name.encode() in raw)
        result["games"][game] = {
            "maps_configured": len(maps),
            "missing_umaps": missing,
            "missing_in_phrase_bindings": sorted(methods - {s.decode() for s in exports}),
            "script_files": len(scripts),
            "scripts_mentioning": counts,
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Каталог с Stalker.uproject и подмодулями")
    print(json.dumps(probe(parser.parse_args().project), indent=2))
