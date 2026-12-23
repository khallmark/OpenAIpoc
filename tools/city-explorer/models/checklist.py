"""List every model the game needs, from the game's own data.

python checklist.py BASE_GAMESTATE

BASE_GAMESTATE is the archive the extractor writes to
data/mods/base/base_gamestate. Names, keys and picture numbers come from it
and from data/common_patch. The aliens' equipment sets come from
data/submods beside it. The state of each entry comes from the GLBs. The
result is checklist.json and CHECKLIST.md; both hold names only, no game art.
"""

import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATCH = HERE.parents[2] / "data/common_patch/gamestate"

# Vehicle equipment is drawn from shared modules. The numbers are the
# pictures in VEHEQUIP.PCK, which the data ties to each item.
MODULES = [
    ("gun pod: one body, different muzzles; twin versions carry two", [0, 1, 2, 3, 8, 16, 17]),
    ("defence dome: small gun balls on one housing", [4]),
    ("disruptor beam: one tube used two, two and four times", [5, 6, 7]),
    ("missile launchers", [9, 10, 11, 12, 26]),
    ("alien bombs: one organic casing", [13, 14, 15]),
    ("engines: a turbine and a slim booster in different numbers", [18, 19, 20, 21, 22, 23, 30, 31, 32, 33, 34]),
    ("ball turret: one shield, one or two guns", [24, 25]),
    ("turret cannon: one cradle, three guns", [27, 28, 29]),
    ("control box: one box used once, twice or three times", [35, 36, 37]),
    ("transport crate: one shell, three interiors", [39, 40, 41]),
    ("single devices", [38, 42, 43, 44, 45, 46, 47]),
]
# Weapons that are a limb, a mouth or an action of the creature.
CREATURE_WEAPONS = re.compile(r"_S_|^BRAINSUCKER_WEAPON$|^MULTIWORM_BURST$")
STATUS = ["blockout", "pilot", "finished"]
ORDER = ["agents", "weapons and equipment", "aliens", "X-COM craft", "alien ships", "other vehicles", "vehicle equipment", "other people"]
XCOM_CRAFT = {"ANNIHILATOR", "BIOTRANS", "DIMENSION_PROBE", "EXPLORER", "RETALIATOR", "HAWK_AIR_WARRIOR", "HOVERBIKE", "PHOENIX_HOVERCAR",
              "VALKYRIE_INTERCEPTOR", "BLAZER_TURBO_BIKE", "GRIFFON_AFV", "STORMDOG", "WOLFHOUND_APC"}


def entries(root):
    for e in root.findall("entry"):
        value = e.find("value")
        if value is not None:
            yield e.findtext("key").strip(), value


def load(archive, table):
    found = dict(entries(ET.fromstring(archive.read(f"gamestate/{table}.xml"))))
    patch = PATCH / f"{table}.xml"
    if patch.exists():
        for key, value in entries(ET.parse(patch).getroot()):
            if value.findtext("name") and key not in found:
                found[key] = value
    return found


def keys(text, prefix):
    return set(re.findall(rf"{prefix}_[\w-]+", text))


def owners(archive, base):
    """Who makes or carries each piece of equipment, as {key: factions}.

    X-COM: made in its workshops, issued at the start, worn as armour or
    standard on its craft. Civilian: made by a company or gang of the city.
    Alien: in the aliens' equipment sets or standard on their ships. Some
    unused items belong to nobody.
    """
    found = defaultdict(set)
    for table in ("agent_equipment", "vehicle_equipment"):
        for key, value in load(archive, table).items():
            if value.findtext("type") == "Armor":
                found[key].add("xcom")
            if value.findtext("manufacturer", "").strip() not in ("", "ORG_X-COM", "ORG_ALIEN"):
                found[key].add("civilian")
    for value in ET.fromstring(archive.read("gamestate/research.xml")).iter("value"):
        if value.findtext("type") == "Engineering":
            found[value.findtext("itemId", "").strip()].add("xcom")
    start = re.search(r"<initial_agent_equipment>.*?</initial_agent_equipment>", archive.read("gamestate.xml").decode(), re.S)
    for key in keys(start[0], "AEQUIPMENTTYPE"):
        found[key].add("xcom")
    # The aliens' sets are the same at every difficulty.
    sets = zipfile.ZipFile(base / "data/submods/org.openapoc.base/difficulty0").read("gamestate/equipment_sets.xml").decode()
    for key in keys(sets, "AEQUIPMENTTYPE"):
        found[key].add("alien")
    fleet = json.loads((HERE.parent / "vehicles/loadouts.json").read_text())["vehicles"]
    types = {value.findtext("name"): key.replace("VEHICLETYPE_", "") for key, value in load(archive, "vehicle_types").items()}
    items = {value.findtext("name"): key for key, value in load(archive, "vehicle_equipment").items()}
    for name, craft in fleet.items():
        owner = "alien" if types[name].startswith("ALIEN_") else "xcom" if types[name] in XCOM_CRAFT else "civilian"
        for *_, item in craft["slots"]:
            if item:
                found[items[item]].add(owner)
    return {key: [f for f in ("xcom", "civilian", "alien") if f in who] for key, who in found.items()}


def packs(value):
    return sorted({t.text.strip().removeprefix("BATTLEUNITIMAGEPACK_") for t in value.iter()
                   if t.tag != "shadow_pack" and t.text and t.text.strip().startswith("BATTLEUNITIMAGEPACK_")})


def look(names):
    """Packs named a to e are body, legs, helmet, left arm and right arm."""
    return " ".join(sorted({n[:-1] if n[-1] in "abcde" and n[:-1] + "a" in names else n for n in names}))


def collect(archive):
    out = []

    def add(group, key, name, **more):
        out.append({"key": key, "name": name, "group": group, **{k: v for k, v in more.items() if v}})

    agents = load(archive, "agent_types")
    aliens = {k[: -len("_ALIVE")] for k in (x.replace("AEQUIPMENTTYPE_", "") for x in load(archive, "agent_equipment")) if k.endswith("_ALIVE")}
    for key, value in agents.items():
        short, names = key.replace("AGENTTYPE_", ""), packs(value)
        alien = short in aliens or short == "ALIEN_GREY"
        group = "aliens" if alien else "agents" if short.startswith("X-COM") else "other people"
        parts = {n[-1] for n in names if n[:-1] + "a" in names} == set("abcde")
        add(group, key, value.findtext("name"), art=look(names), build="five parts on the shared skeleton" if parts else None)
    # The data lists a live and a dead Overspawn but no unit for them, because
    # it only walks through the city. This key is ours, not the game's.
    if "OVERSPAWN" in aliens and "AGENTTYPE_OVERSPAWN" not in agents:
        add("aliens", "CITY_OVERSPAWN", "Overspawn", build="city creature")

    for key, value in load(archive, "agent_equipment").items():
        short, name = key.replace("AEQUIPMENTTYPE_", ""), value.findtext("name")
        kind = value.findtext("type")
        body, held = value.findtext("body_image_pack"), (value.findtext("held_image_pack") or "").replace("BATTLEUNITIMAGEPACK_", "")
        creature = re.match(r"(.*)_(ALIVE|DEAD)$", short)
        need = art = None
        if creature:
            need = f"uses the {creature[1].replace('_', ' ').lower()} model"
        elif CREATURE_WEAPONS.search(short):
            need = "part of the creature that carries it"
        elif short.startswith("X-COM_BASE_TURRET"):
            need = "part of the base turret model"
        elif short == "ALIEN_ARTIFACT":
            need = "left out: its only picture is the Vomit Tube's icon"
        else:
            art = body.replace("BATTLEUNITIMAGEPACK_", "") if body else held if held != "item59" else None
        add("weapons and equipment", key, name, art=art, need=need, hands=2 if value.findtext("two_handed") == "true" else None,
            build="armour part on the shared skeleton" if kind == "Armor" else None)

    for key, value in load(archive, "vehicle_types").items():
        short = key.replace("VEHICLETYPE_", "")
        ship = value.findtext("type") == "UFO"
        add("alien ships" if ship else "X-COM craft" if short in XCOM_CRAFT else "other vehicles", key, value.findtext("name"))

    for key, value in load(archive, "vehicle_equipment").items():
        picture = re.search(r"vehequip\.tab:(\d+)", value.findtext("equipscreen_sprite") or "")
        icon = int(picture[1]) if picture else None
        family = next((n for n, icons in MODULES if icon in icons), None)
        add("vehicle equipment", key, value.findtext("name"), art=f"icon {icon}" if picture else None, build=family,
            need=None if picture else "a projectile, not a fitted item")
    return out


def models():
    found, damaged = defaultdict(list), set()
    for file in sorted((HERE / "glb").glob("*.glb")):
        data = file.read_bytes()
        info = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])["scenes"][0]["extras"]["openapoc"]
        # Props stand for map sprites, which ground-audit/props.json lists.
        if info["kind"] in ("clips", "prop"):
            continue
        if "variantOf" in info:
            damaged.add(info["variantOf"])
        else:
            for key in info["covers"]:
                found[key].append((file.stem, info["status"], info["kind"]))
    return found, damaged


def pictures(row):
    looks = row.get("looks", [row["model"]] if "model" in row else [])
    return " ".join(f'<img src="shots/{m}.webp" width="120" alt="{row["name"]}">' for m in looks)


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    archive = zipfile.ZipFile(sys.argv[1])
    rows, (built, damaged) = collect(archive), models()
    factions = owners(archive, Path(sys.argv[1]).parent)
    unknown = set(built) - {r["key"] for r in rows}
    if unknown:
        raise SystemExit(f"Models cover keys the game does not have: {sorted(unknown)}")
    by_art = {(r["group"] == "weapons and equipment", r["art"]): built[r["key"]] for r in rows if r["key"] in built and "art" in r and not r["art"].startswith("icon")}
    for r in rows:
        found = built.get(r["key"]) or by_art.get((r["group"] == "weapons and equipment", r.get("art")))
        # An entry with several looks is only as far along as its worst one.
        model = min(found, key=lambda m: STATUS.index(m[1])) if found else None
        r["state"] = "no model needed" if r.get("need") else model[1] if model else "missing"
        if model and not r.get("need"):
            r["model"], r["kind"] = found[0][0], model[2]
            if len(found) > 1:
                r["looks"] = [m[0] for m in found]
            if r["model"] in damaged:
                r["damaged"] = True
            # The groups of people and craft already say whose they are.
            if "equipment" in r["group"]:
                r["factions"] = " ".join(factions.get(r["key"], []))
    rows.sort(key=lambda r: (ORDER.index(r["group"]), r["name"], r["key"]))
    (HERE / "checklist.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")

    looks = len({(r["group"] in ("agents", "other people", "aliens"), r["art"]) if "art" in r else r["key"] for r in rows if not r.get("need")})
    count = Counter(r["state"] for r in rows)
    text = ["# Model checklist", "",
            "Generated by `checklist.py` from the extracted game data. Do not edit by hand.", "",
            f"{len(rows)} entries: " + ", ".join(f"{count[s]} {s}" for s in ("finished", "pilot", "blockout", "missing", "no model needed")) + ".",
            f"Entries that share the same original art count once, which leaves {looks} different looks.",
            "`pilot` means built and compared with the original, waiting for style approval. `blockout` means shape and rig only.", ""]
    text += ["| Group | Entries | Finished | Pilot | Blockout | Missing | No model needed |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for g in ORDER:
        c = Counter(r["state"] for r in rows if r["group"] == g)
        text.append(f"| {g} | {sum(c.values())} | " + " | ".join(str(c[s]) for s in ("finished", "pilot", "blockout", "missing", "no model needed")) + " |")
    text += ["", "## Shared modules", "",
             "The original artists reused parts. One module serves every item in its row.", "",
             "| Module | Items |", "| --- | --- |"]
    for family, _ in MODULES:
        text.append(f"| {family} | {', '.join(r['name'] for r in rows if r.get('build') == family)} |")
    for g in ORDER:
        text += ["", f"## {g[0].upper() + g[1:]}", "", "| Name | Picture | State | Model | Original art | Build |", "| --- | --- | --- | --- | --- | --- |"]
        text += [f"| {r['name']} | {pictures(r)} | {r['state']} | {' '.join(r.get('looks', [r.get('model', '')]))} | {r.get('art', '')} | {r.get('need') or r.get('build', '')} |" for r in rows if r["group"] == g]
    (HERE / "CHECKLIST.md").write_text("\n".join(text).replace("|  |", "| |").replace("|  |", "| |") + "\n")
    print(f"{len(rows)} entries, {looks} looks, {dict(count)}")


if __name__ == "__main__":
    main()
