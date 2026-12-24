"""Runtime mechanics options used by the custom-module DLL."""
import copy
import math
import os
import tempfile
from pathlib import Path

FILE = "deadlock-mechanics.txt"
DEFAULTS = {"campaign_refit": False, "campaign_refit_turns": 2, "drone_self_targeting": True, "magazine_loadout_display": True,
            "performance_log": False, "replay_preloaded_rounds": 2,
            "campaign_refit_pairs": [[0, 24], [29, 206]]}     # ship type IDs: Jupiter and Mercury to their Mk II
INTEGERS = ("campaign_refit_turns", "replay_preloaded_rounds")


def refit_turns(value):
    if type(value) is not int or not 0 <= value <= 99:
        raise ValueError("Refit downtime must be a whole number from 0 to 99")
    return value


def preloaded_rounds(value):
    if type(value) is not int or not 1 <= value <= 10:
        raise ValueError("Replay rounds kept in memory must be a whole number from 1 to 10")
    return value


def check_integer(key, value):
    return refit_turns(value) if key == "campaign_refit_turns" else preloaded_rounds(value)


def refit_pairs(value):
    """Check [[from id, to id], ...]: each ship refits to one other ship."""
    pairs = []
    for pair in value if isinstance(value, (list, tuple)) else [None]:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or any(type(ship) is not int or ship < 0 for ship in pair):
            raise ValueError("A refit pair must be two ship type IDs")
        if pair[0] == pair[1]:
            raise ValueError("Ship %d cannot be refitted to itself" % pair[0])
        if any(pair[0] == other[0] for other in pairs):
            raise ValueError("Ship %d has more than one refit; each ship can have one" % pair[0])
        pairs.append(list(pair))
    return pairs


def parse_pairs(text):
    if text == "none":
        return []
    return refit_pairs([[int(ship) for ship in pair.split(":")] for pair in text.split(",")])


def format_pairs(pairs):
    return ",".join("%d:%d" % tuple(pair) for pair in refit_pairs(pairs)) or "none"


def refit_ships(db):
    """{id: name} of the ships a campaign fleet can refit: Colonial, not fighters, not a story flagship."""
    return {int(s["id"]): s["name"] for s in db.ships
            if db.faction.get(s["Faction"]) == "Colonial" and db.sclass.get(s["ShipClass"]) != "Squadron"
            and not s["AlwaysFlagship"]}


def check_new_pairs(pairs, known, ships):
    """Check the ships of pairs that are not already in known (the saved ones may name a ship not in this level data)."""
    for pair in refit_pairs(pairs):
        for ship in pair if pair not in known and pair not in DEFAULTS["campaign_refit_pairs"] else ():
            if ship not in ships:
                raise ValueError("Ship type %d cannot be refitted: it must be a Colonial ship in the level data, "
                                 "not a fighter or a story flagship" % ship)


def read(path):
    settings = copy.deepcopy(DEFAULTS)
    if Path(path).is_file():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            words = line.split()
            if len(words) == 2 and words[0] in settings and words[1] in ("on", "off"):
                settings[words[0]] = words[1] == "on"
            elif len(words) == 2 and words[0] in INTEGERS:
                try:
                    settings[words[0]] = check_integer(words[0], int(words[1]))
                except ValueError:
                    pass
            elif len(words) == 2 and words[0] == "campaign_refit_pairs":
                try:
                    settings[words[0]] = parse_pairs(words[1])
                except ValueError:
                    pass
    return settings


def write(path, settings):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                     dir=path.parent, delete=False) as stream:
        name = stream.name
        try:
            for key in DEFAULTS:
                value = settings.get(key, DEFAULTS[key])
                if key in INTEGERS:
                    value = str(check_integer(key, value))
                elif key == "campaign_refit_pairs":
                    value = format_pairs(value)
                else:
                    value = "on" if value else "off"
                stream.write(f"{key} {value}\n")
            stream.close()
            os.replace(name, path)
        finally:
            if os.path.exists(name):
                os.unlink(name)


def magazine_preview(bundle, *, allow_nonship=False):
    """Read the loadout preview multiplier from a ship's actual battle prefab."""
    from deadlock_tools import weapons
    data = weapons.read_bundle(bundle)
    offset, size, *_ = data["nodes"][0]
    prefab = weapons.SerFile(data["data"][offset:offset + size])
    scripts = {obj.pid: prefab.read(obj)[0].get("m_ClassName")
               for obj in prefab.objs if obj.classid == 115}
    ship_types = set()
    multipliers = set()
    for obj in prefab.objs:
        if obj.classid != 114:
            continue
        fields = prefab.read(obj)[0]
        script = scripts.get(fields.get("m_Script", {}).get("m_PathID"))
        if script == "ShipInfo" and "ShipType" in fields:
            ship_types.add(int(fields["ShipType"]))
        if script == "CustomMagazineCapacityModule" and "capacityMultiplier" in fields:
            multipliers.add(float(fields["capacityMultiplier"]))
    if not ship_types and not multipliers and allow_nonship:
        return None
    if len(ship_types) != 1 or len(multipliers) > 1:
        raise ValueError("need one ship type and one consistent magazine multiplier in the bundle")
    multiplier = next(iter(multipliers), 1.0)
    if not math.isfinite(multiplier) or multiplier <= 0:
        multiplier = 1.0
    return "deadlock-magazine-%d.txt" % ship_types.pop(), format(multiplier, ".9g") + "\n"


def magazine_output(bundle, folder, fallback=None):
    """Return output bytes and destination when a magazine preview needs synchronization."""
    preview = magazine_preview(bundle, allow_nonship=True)
    if preview is None:
        return None
    filename, value = preview
    target = Path(folder, filename)
    if value == "1\n" and not target.is_file() and not (fallback and Path(fallback, filename).is_file()):
        return None
    return value.encode("ascii"), str(target)
