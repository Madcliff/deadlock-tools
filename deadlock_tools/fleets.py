"""Enemy fleets: the ships, squadrons and munitions the computer's fleets bring, and when each fleet is used.

Every scene with computer fleets has a FleetCompositionData ("composer") whose child objects each carry one
FleetBuildData (one fleet). The first campaign's composer is in level5-level8 (193 fleets), the second campaign's in
level85 (72 fleets). Path ids differ per level, so a fleet is identified by composer name and fleet name, and an edit
goes into every level that has the fleet. See docs/game/enemy-fleets.md for how the game picks one.

Existing fleets and fleet sets are edited in place. Sets are never removed or reordered, because a saved campaign
remembers its fleets by position (FleetGroup.FleetTemplateTier / FleetTemplateIndex). A new fleet is a new object
under the composer, and only fleets made that way can be removed again.
"""
import copy
import json
import struct

from deadlock_tools import level_tables as lt, shipdb as sd

MAX_SHIPS = 30                             # stock fleets have up to 16
STOCK_MAX_SHIPS = 16
MAX_WAVE = 999
RAIDER_PROTOTYPE = 100                     # the last choice when a slot is filled automatically
FLAGS = {"skirmish": "AllowInSingeplayerSkirmish", "survival": "UsedInSurvivalMode", "reinforcement": "IsReinforcement",
         "disadvantaged": "DisadvantagedSpawn"}
MAX_NAME, MAX_SUFFIX = 60, 40


def _objects(data):
    """{path id: (offset, size, type index)}"""
    return {pid: (off, size, struct.unpack_from("<i", data, entry + 16)[0])
            for pid, off, size, _cid, entry in sd.read_objects(data)}


def _game_object(data, objects, pid):
    """(name, path id of its Transform)"""
    off = objects[pid][0]
    count = struct.unpack_from("<i", data, off)[0]
    transform = struct.unpack_from("<iq", data, off + 4)[1]
    at = off + 4 + 12 * count + 4
    size = struct.unpack_from("<i", data, at)[0]
    return data[at + 4:at + 4 + size].decode("utf-8"), transform


def _transform(data, objects, pid):
    """(GameObject path id, parent Transform path id)"""
    off = objects[pid][0]
    children = struct.unpack_from("<i", data, off + 52)[0]
    return struct.unpack_from("<iq", data, off)[1], struct.unpack_from("<iq", data, off + 56 + 12 * children)[1]


class Composer:
    """one level file's FleetCompositionData and its fleets"""

    def __init__(self, S, data, file=""):
        found = lt.find(S, data, "FleetCompositionData", lambda tree: bool(tree["Fleets"]))
        if not found:
            raise LookupError("%s has no fleet composition table" % (file or "this file"))
        self.S, self.data, self.file = S, data, file
        self.pid, _off, _size, self.table = found
        objects = _objects(data)
        owner = struct.unpack_from("<iq", data, objects[self.pid][0])[1]
        self.name, self.transform = _game_object(data, objects, owner)
        used = {ref[1][1] for group in self.table["Fleets"] for ref in group["Fleets"]} - {0}
        fleet_type = objects[next(iter(used))][2]
        self.pids, self.trees, self.groups, self.own = {}, {}, {}, []
        ti = S.typedef_index("FleetBuildData")
        for pid, (off, size, kind) in objects.items():
            if kind != fleet_type:
                continue
            reader = sd.Reader(S, data[off:off + size], lt.HEADER)
            tree = lt.plain(reader.obj(ti))
            if reader.p != size or lt.pack(S, "FleetBuildData", tree) != data[off + lt.HEADER:off + size]:
                raise ValueError("%s: fleet object %d has an unknown layout" % (file, pid))
            game_object = struct.unpack_from("<iq", data, off)[1]
            name, transform = _game_object(data, objects, game_object)
            parent = _transform(data, objects, transform)[1]
            group = _game_object(data, objects, _transform(data, objects, parent)[0])[0] if parent in objects else ""
            if name in self.pids:
                raise ValueError("%s: two fleets are called %s" % (file, name))
            self.pids[name], self.trees[name] = pid, tree
            # `restructured` numbers a new fleet's three objects in a row; the game's files number them by type
            if (transform, pid) == (game_object + 1, game_object + 2):
                self.own.append(name)
            self.groups[name] = "" if group == self.name else group
        self.names = {pid: name for name, pid in self.pids.items()}

    def content(self):
        """the composer without path ids: comparable between levels"""
        sets = [{"name": g["name"], "unlock": g["UnlockLevel"], "points": g["FleetPointRequirement"],
                 "fleets": [self.names.get(ref[1][1]) for ref in g["Fleets"]]} for g in self.table["Fleets"]]
        difficulty = [{"difficulty": d["Difficulty"], "multiplier": d["Multiplier"], "additional": d["AdditionalFleets"],
                       "cap": d["FleetCap"], "unlimited": d["AllowUnlimitedFleets"]} for d in self.table["DifficultyInfoList"]]
        return {"sets": sets, "difficulty": difficulty, "own": sorted(self.own),
                "fleets": {name: fleet_view(tree) for name, tree in self.trees.items()}}

    def restructured(self, new, removed):
        """the level file with fleets added {name: tree} and removed [name]. Each fleet is a GameObject under the
        composer's own, with a Transform and a FleetBuildData, like the game's fleets."""
        data, objects = self.data, _objects(self.data)

        def body(pid):
            off, size, _kind = objects[pid]
            return data[off:off + size]

        def owner(pid):
            return struct.unpack_from("<iq", data, objects[pid][0])[1]

        root = body(self.transform)
        end = 56 + 12 * struct.unpack_from("<i", root, 52)[0]
        children = [struct.unpack_from("<iq", root, at) for at in range(56, end, 12)]
        gone, added, free = set(), [], max(objects) + 1
        for name in removed:
            fleet = self.pids[name]
            _name, transform = _game_object(data, objects, owner(fleet))
            gone |= {owner(fleet), transform, fleet}
            children.remove((0, transform))
        like = next(iter(self.pids.values()))
        like_object = owner(like)
        like_transform = _game_object(data, objects, like_object)[1]
        for name, tree in new.items():
            game_object, transform, fleet = free, free + 1, free + 2
            free += 3
            old, raw = body(like_object), name.encode("utf-8")
            at = 4 + 12 * struct.unpack_from("<i", old)[0]                  # component list; layer, name, tag, active flag
            behind = at + 4 + ((4 + struct.unpack_from("<i", old, at + 4)[0] + 3) & ~3)
            added.append((game_object, objects[like_object][2],
                          struct.pack("<iiqiq", 2, 0, transform, 0, fleet) + old[at:at + 4]
                          + struct.pack("<i", len(raw)) + raw + b"\0" * (-len(raw) % 4) + old[behind:]))
            added.append((transform, objects[like_transform][2],
                          struct.pack("<iq", 0, game_object) + body(like_transform)[12:52] + struct.pack("<iiq", 0, 0, self.transform)))
            added.append((fleet, objects[like][2],
                          struct.pack("<iq", 0, game_object) + body(like)[12:lt.HEADER] + lt.pack(self.S, "FleetBuildData", tree)))
            children.append((0, transform))
        root = root[:52] + struct.pack("<i", len(children)) + b"".join(struct.pack("<iq", *c) for c in children) + root[end:]
        return lt.rewrite(data, {self.transform: root}, added, gone)


def fleet_view(tree):
    survival = tree["SurvivalInfo"]
    return {"ships": [{"ship": s["ShipType"], "squadrons": list(s["Squadrons"]), "munitions": list(s["Munitions"])} for s in tree["Ships"]],
            "skirmish": bool(tree["AllowInSingeplayerSkirmish"]), "suffix": tree["FleetNameSuffix"], "tag": tree["FleetTag"],
            "survival": bool(survival["UsedInSurvivalMode"]), "wave": survival["SurvivalModeWave"],
            "reinforcement": bool(survival["IsReinforcement"]), "disadvantaged": bool(survival["DisadvantagedSpawn"]),
            "dlc": list(tree["DLCsRequired"])}


def composers(S, levels):
    """{composer name: [Composer per level file]}"""
    out = {}
    for file, data in levels.items():
        try:
            composer = Composer(S, data, file)
        except LookupError:
            continue
        out.setdefault(composer.name, []).append(composer)
    if not out:
        raise ValueError("no level file here holds computer fleets (level5-level8 and level85)")
    return out


def catalogue(S, levels):
    """what a fleet can hold: ships with their slot counts, squadron types and munitions of the edited level data"""
    from deadlock_tools import munition_types, squadron_table
    ships = squadrons = munitions = None
    for data in levels.values():
        if ships is None:
            found = lt.find(S, data, "ShipDataTable", lambda tree: bool(tree["objects"]))
            ships = found and found[3]["objects"]
        if squadrons is None:
            found = squadron_table.find(S, data)
            squadrons = found and found[3]["objects"]
        if munitions is None:
            found = munition_types.missile_table(S, data)
            munitions = found and found[3]["objects"]
        if ships and squadrons and munitions:
            break
    if not (ships and squadrons and munitions):
        raise ValueError("the level files need the ship, squadron and munition tables to check a fleet")
    craft = {s["ShipType"] for s in squadrons}                       # fighters and raptors, which only launch from a carrier
    return {"ships": {s["id"]: {"name": s["name"], "faction": s["Faction"], "fighter": s["FighterSlots"], "utility": s["UtilityFighterSlots"],
                                "munitions": s["MunitionSlots"], "points": s["FleetPointValue"], "dlc": s["DLCRequired"],
                                "craft": s["id"] in craft} for s in ships},
            "squadrons": {s["id"]: {"name": s["name"], "faction": s["Faction"], "utility": bool(s["IsUtility"]),
                                    "excluded": list(s["shipExclusionList"])} for s in squadrons},
            "munitions": {m["id"]: {"name": m["name"], "faction": m["Faction"], "excluded": list(m["shipExclusionList"])} for m in munitions}}


def difficulty_names(S):
    """{0: "Easy", ...} (the obfuscated enum behind every Difficulty field)"""
    return sd.enum_names(S, S.typedef_index("DDODCGAHHJG"))


# the names the game's main menu shows; the code calls some of them something else (1 is SGUCampaign)
DLC_TITLES = {0: "Reinforcement Pack", 1: "The Broken Alliance", 2: "Anabasis", 3: "Sin & Sacrifice", 4: "Resurrection", 5: "Ghost Fleet",
              6: "Armistice", 7: "Modern Ships Pack"}


def dlc_names(S):
    return {number: DLC_TITLES.get(number, name) for number, name in sd.enum_names(S, S.typedef_index("ELGKEJLKEMM")).items()}


def tag_names(S):
    """{0: "None", 1: "Hacking", ...}: the second campaign's resource missions ask for a fleet with one of these tags"""
    return sd.enum_names(S, S.typedef_index("BAGKNLCJHDA"))


def read(S, levels):
    """[{name, files, sets, difficulty, fleets, groups, differs}] of every composer"""
    out = []
    for name, copies in composers(S, levels).items():
        content = copies[0].content()
        out.append({"name": name, "files": [c.file for c in copies], **content, "groups": copies[0].groups,
                    "differs": [c.file for c in copies[1:] if c.content() != content]})
    return out


def points(ships, known):
    """fleet points of the hulls (squadrons and munitions excluded)"""
    return sum(known["ships"][s["ship"]]["points"] for s in ships if s["ship"] in known["ships"])


def check_ships(rows, known, fleet):
    """validated [{ship, squadrons, munitions}] and a list of warnings"""
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_SHIPS:
        raise ValueError("%s: a fleet has 1 to %d ships" % (fleet, MAX_SHIPS))
    ships, warnings = [], []
    if len(rows) > STOCK_MAX_SHIPS:
        warnings.append("%s has %d ships; the largest stock fleet has %d" % (fleet, len(rows), STOCK_MAX_SHIPS))
    for number, row in enumerate(rows, 1):
        ship = known["ships"].get(int(row["ship"]))
        if not ship:
            raise ValueError("%s ship %d: there is no ship type %s" % (fleet, number, row["ship"]))
        label = "%s ship %d (%s)" % (fleet, number, ship["name"])
        if ship["craft"]:
            raise ValueError("%s is a squadron craft; put it in a carrier's squadron slot" % label)
        squadrons, munitions = [int(x) for x in row.get("squadrons") or []], [int(x) for x in row.get("munitions") or []]
        slots = ship["fighter"] + ship["utility"]
        if len(squadrons) != slots or len(munitions) != ship["munitions"]:
            raise ValueError("%s needs %d squadron(s) and %d munition(s), one per slot; got %d and %d"
                             % (label, slots, ship["munitions"], len(squadrons), len(munitions)))
        for index, ident in enumerate(squadrons):
            squadron = known["squadrons"].get(ident)
            if not squadron:
                raise ValueError("%s: there is no squadron type %d" % (label, ident))
            if index >= ship["fighter"] and not squadron["utility"]:
                raise ValueError("%s: squadron slot %d is a utility slot and %s is not a utility squadron" % (label, index + 1, squadron["name"]))
            if int(row["ship"]) in squadron["excluded"] or squadron["faction"] != ship["faction"]:
                warnings.append("%s normally cannot carry %s" % (label, squadron["name"]))
        for ident in munitions:
            munition = known["munitions"].get(ident)
            if not munition:
                raise ValueError("%s: there is no munition type %d" % (label, ident))
            if int(row["ship"]) in munition["excluded"] or munition["faction"] != ship["faction"]:
                warnings.append("%s normally cannot carry %s" % (label, munition["name"]))
        if ship["faction"] != 1:
            warnings.append("%s is not a Cylon ship" % label)
        ships.append({"ship": int(row["ship"]), "squadrons": squadrons, "munitions": munitions})
    return ships, warnings


def _apply_fleet(tree, change, known, name, tags):
    unknown = set(change) - {"ships", "wave", "dlc", "suffix", "tag", *FLAGS}
    if unknown:
        raise ValueError("%s: unknown fleet setting %s" % (name, ", ".join(sorted(unknown))))
    warnings = []
    if "ships" in change:
        ships, warnings = check_ships(change["ships"], known, name)
        tree["Ships"] = [{"ShipType": s["ship"], "Squadrons": s["squadrons"], "Munitions": s["munitions"]} for s in ships]
    if "wave" in change:
        tree["SurvivalInfo"]["SurvivalModeWave"] = lt.number(change["wave"], "int", 0, MAX_WAVE, name + " survival wave")
    for key, field in FLAGS.items():
        if key in change:
            if type(change[key]) is not bool:
                raise ValueError("%s: %s must be true or false" % (name, key))
            (tree if key == "skirmish" else tree["SurvivalInfo"])[field] = change[key]
    if "dlc" in change:
        tree["DLCsRequired"] = sorted({int(x) for x in change["dlc"]})
    if "suffix" in change:
        tree["FleetNameSuffix"] = _text(change["suffix"], MAX_SUFFIX, name + " menu name ending")
    if "tag" in change:
        tag = lt.number(change["tag"], "int", 0, 1000, name + " tag")
        if tag not in tags:
            raise ValueError("%s: there is no fleet tag %d" % (name, tag))
        tree["FleetTag"] = tag
    return warnings


def _text(value, limit, what):
    text = str(value).strip()
    if len(text) > limit or not text.isprintable():
        raise ValueError("%s must be one line of at most %d characters" % (what, limit))
    return text


def _new_name(name, taken):
    name = _text(name, MAX_NAME, "a fleet name")
    if not name or "/" in name or "," in name:
        raise ValueError("a fleet name needs at least one character and no / or comma")
    if name.lower() in {n.lower() for n in taken}:
        raise ValueError("there already is a fleet called %r" % name)
    return name


def _new_tree(template, trees, change, known, name, tags):
    """(tree, warnings) of a new fleet: a copy of the fleet `like` that is not used anywhere yet, with the settings on top"""
    change = dict(change)
    like = change.pop("like", None)
    if like is not None and like not in trees:
        raise ValueError("there is no fleet called %r to copy" % like)
    if like is None and not change.get("ships"):
        raise ValueError("%s: a new fleet needs ships or a fleet to copy" % name)
    tree = copy.deepcopy(template if like is None else trees[like])
    tree.update(AllowInSingeplayerSkirmish=False, ChallengeUnlockLevel=0, SkirmishFleetID=0)
    tree["SurvivalInfo"] = {"UsedInSurvivalMode": False, "SurvivalModeWave": 0, "IsReinforcement": False, "DisadvantagedSpawn": False}
    if like is None:
        tree.update(FleetTag=0, FleetNameSuffix="", DLCsRequired=[])
    return tree, _apply_fleet(tree, change, known, name, tags)


def _apply_sets(composer, pids, table, sets):
    old = table["Fleets"]
    if not isinstance(sets, list) or len(sets) < len(old):
        raise ValueError("fleet sets can be changed or added at the end, not removed: saved campaigns refer to them by position")
    result = []
    for index, row in enumerate(sets):
        name = str(row["name"]).strip()
        if not row["fleets"]:
            raise ValueError("fleet set %r needs at least one fleet" % name)
        refs = []
        for fleet in row["fleets"]:
            if fleet not in pids:
                raise ValueError("%s has no fleet called %r" % (composer.name, fleet))
            refs.append(("PPtr", (0, pids[fleet])))
        entry = copy.deepcopy(old[index]) if index < len(old) else copy.deepcopy(old[-1])
        entry.update(name=name, UnlockLevel=lt.number(row["unlock"], "int", 0, 1000, name + " unlock level"),
                     FleetPointRequirement=lt.number(row["points"], "int", 0, 10**7, name + " fleet points"), Fleets=refs)
        result.append(entry)
    if not any(e["UnlockLevel"] <= 1 and e["FleetPointRequirement"] == 0 for e in result):
        raise ValueError("at least one fleet set needs unlock level 1 or less and 0 fleet points, or the campaign start has no enemy fleet")
    table["Fleets"] = result


def _apply_difficulty(table, rows):
    known = {d["Difficulty"]: d for d in table["DifficultyInfoList"]}
    for row in rows:
        entry = known.get(int(row["difficulty"]))
        if entry is None:
            raise ValueError("no difficulty %s" % row["difficulty"])
        if "multiplier" in row:
            entry["Multiplier"] = lt.number(row["multiplier"], "float", 0.01, 100, "fleet point multiplier")
        if "additional" in row:
            entry["AdditionalFleets"] = lt.number(row["additional"], "int", 0, 100, "additional fleets")
        if "cap" in row:
            entry["FleetCap"] = lt.number(row["cap"], "int", 0, 100, "fleet cap")
        if "unlimited" in row:
            entry["AllowUnlimitedFleets"] = bool(row["unlimited"])


def _waves(trees):
    """survival waves a player without DLC gets a fleet for"""
    return {t["SurvivalInfo"]["SurvivalModeWave"] for t in trees.values()
            if t["SurvivalInfo"]["UsedInSurvivalMode"] and not t["SurvivalInfo"]["IsReinforcement"] and not t["DLCsRequired"]}


def apply(S, levels, edits, known=None):
    """edits: {composer name: {"fleets": {fleet name: {ships, skirmish, survival, wave, reinforcement, disadvantaged, dlc, suffix, tag}},
    "new": {fleet name: the same settings, and like: a fleet to copy}, "remove": [names of fleets made with "new"],
    "sets": [every set: {name, unlock, points, fleets}], "difficulty": [{difficulty, multiplier, additional, cap, unlimited}]}}
    Returns ({file: new bytes}, log). Every level with the composer is changed the same way."""
    all_composers = composers(S, levels)
    known = known or catalogue(S, levels)
    out, log, tags = {}, [], tag_names(S)
    for name, edit in edits.items():
        if name not in all_composers:
            raise ValueError("no fleet composer called %r (there are: %s)" % (name, ", ".join(all_composers)))
        for composer in all_composers[name]:
            before, table = composer.content(), copy.deepcopy(composer.table)
            trees, warnings = copy.deepcopy(composer.trees), []
            for fleet, change in (edit.get("fleets") or {}).items():
                if fleet not in trees:
                    raise ValueError("%s has no fleet called %r" % (name, fleet))
                warnings += _apply_fleet(trees[fleet], change, known, fleet, tags)
            new, removed = {}, list(dict.fromkeys(edit.get("remove") or []))
            for fleet in removed:
                if fleet not in trees:
                    raise ValueError("%s has no fleet called %r" % (name, fleet))
                if fleet not in composer.own:
                    raise ValueError("%s is one of the game's own fleets; only fleets you created can be removed" % fleet)
                del trees[fleet]
            for fleet, change in (edit.get("new") or {}).items():
                fleet = _new_name(fleet, [*composer.trees, *new])
                new[fleet], notes = _new_tree(next(iter(composer.trees.values())), composer.trees, change, known, fleet, tags)
                warnings += notes
            trees.update(new)
            lost = _waves(composer.trees) - _waves(trees)
            if lost:
                raise ValueError("survival wave(s) %s would have no enemy fleet that works without DLC" % ", ".join(map(str, sorted(lost))))
            data, pids = composer.data, composer.pids
            if new or removed:
                data = composer.restructured(new, removed)
                pids = Composer(S, data, composer.file).pids
            if edit.get("sets") is not None:
                _apply_sets(composer, pids, table, edit["sets"])
            in_sets = {ref[1][1] for row in table["Fleets"] for ref in row["Fleets"]}
            for fleet in removed:
                if composer.pids[fleet] in in_sets:
                    raise ValueError("%s is still in a campaign fleet set; take it out of the set first" % fleet)
            for fleet, tree in new.items():
                if pids[fleet] not in in_sets and not tree["AllowInSingeplayerSkirmish"] and not tree["SurvivalInfo"]["UsedInSurvivalMode"]:
                    warnings.append("%s will not appear yet: put it in a campaign fleet set, or use it in survival or skirmish" % fleet)
            if edit.get("difficulty"):
                _apply_difficulty(table, edit["difficulty"])
            changed = {pids[n]: t for n, t in trees.items() if n not in new and t != composer.trees[n]}
            if changed:
                data = lt.replace(S, data, "FleetBuildData", changed, composer.file)
            if table != composer.table:
                data = lt.replace(S, data, "FleetCompositionData", {composer.pid: table}, composer.file)
            if data == composer.data:
                continue
            out[composer.file] = data
            after = Composer(S, data, composer.file).content()
            if after["fleets"] != {n: fleet_view(t) for n, t in trees.items()} or not set(new) <= set(after["own"]):
                raise ValueError("%s: the edited fleets did not read back; nothing was written" % composer.file)
            files_log = _describe(name, before, after, known) + ["note: " + w for w in dict.fromkeys(warnings)]
            log += [line for line in files_log if line not in log]
    if out:
        log.append("written to " + ", ".join(sorted(out)))
    return out, log


def ships_text(ships, known):
    counts = {}
    for ship in ships:
        label = known["ships"].get(ship["ship"], {}).get("name", "#%d" % ship["ship"])
        counts[label] = counts.get(label, 0) + 1
    return ", ".join("%d %s" % (count, label) for label, count in counts.items())


def _describe(composer, before, after, known):
    lines = ["removed fleet %s" % name for name in before["fleets"] if name not in after["fleets"]]
    for name, fleet in after["fleets"].items():
        old = before["fleets"].get(name)
        if old is None:
            lines.append("new fleet %s: %s" % (name, ships_text(fleet["ships"], known)))
            continue
        if fleet["ships"] != old["ships"]:
            lines.append("%s: %s -> %s" % (name, ships_text(old["ships"], known), ships_text(fleet["ships"], known))
                         if ships_text(old["ships"], known) != ships_text(fleet["ships"], known) else "%s: loadout changed" % name)
        lines += ["%s: %s %s -> %s" % (name, key, old[key], fleet[key]) for key in fleet if key != "ships" and fleet[key] != old[key]]
    for index, row in enumerate(after["sets"]):
        if index >= len(before["sets"]):
            lines.append("new fleet set %s" % row["name"])
        elif row != before["sets"][index]:
            lines.append("fleet set %s: %s" % (row["name"], ", ".join(k for k in row if row[k] != before["sets"][index][k])))
    for old, new in zip(before["difficulty"], after["difficulty"]):
        lines += ["difficulty %d: %s %g -> %g" % (new["difficulty"], k, old[k], new[k]) for k in new if new[k] != old[k]]
    return ["%s / %s" % (composer, line) for line in lines]


def default_loadout(ship, known, like=None):
    """squadrons and munitions that fill the ship's slots, keeping as much of `like` as fits"""
    info = known["ships"][ship]
    like = like or {"squadrons": [], "munitions": []}

    def usable(table, ident, utility):
        entry = known[table].get(ident)
        return entry and entry["faction"] == info["faction"] and ship not in entry["excluded"] and (not utility or entry.get("utility"))

    def fill(table, have, slots, first_utility):
        filled = []
        for index in range(slots):
            utility = table == "squadrons" and index >= first_utility
            pool = have[index:index + 1] + have + sorted(known[table], key=lambda i: (table == "squadrons" and i == RAIDER_PROTOTYPE, i))
            pick = next((i for i in pool if usable(table, i, utility)), None)
            if pick is None:
                raise ValueError("no %s fits %s" % (table[:-1], info["name"]))
            filled.append(pick)
        return filled

    return {"ship": ship, "squadrons": fill("squadrons", like["squadrons"], info["fighter"] + info["utility"], info["fighter"]),
            "munitions": fill("munitions", like["munitions"], info["munitions"], 0)}


def swap_edits(view, known, old, new, text="", every=1):
    """edits that turn every `every`-th `old` ship into `new`, in the fleets whose composer/name contains `text`"""
    edits, seen = {}, 0
    for composer in view:
        for name, fleet in composer["fleets"].items():
            if text.lower() not in ("%s/%s" % (composer["name"], name)).lower():
                continue
            ships = copy.deepcopy(fleet["ships"])
            for index, ship in enumerate(ships):
                if ship["ship"] == old:
                    seen += 1
                    if (seen - 1) % every == 0:
                        ships[index] = default_loadout(new, known, ship)
            if ships != fleet["ships"]:
                edits.setdefault(composer["name"], {"fleets": {}})["fleets"][name] = {"ships": ships}
    return edits


# ---- command line ----
def _pick(table, key, what):
    text = str(key).strip().lower()
    if text.lstrip("-").isdigit() and int(text) in table:
        return int(text)
    hits = [i for i, e in table.items() if e["name"].lower() == text]
    if len(hits) == 1:
        return hits[0]
    raise ValueError("no %s called %r (shipdb list, squadrons and munitions show them)" % (what, key))


def _parse_ship(text, known):
    """SHIP[:SQUADRON,SQUADRON][:MUNITION,MUNITION]; missing slots are filled with something that fits"""
    parts = (text.split(":") + ["", ""])[:3]
    ship = _pick(known["ships"], parts[0], "ship")
    pick = lambda table, value: [_pick(known[table], x, table[:-1]) for x in value.split(",") if x.strip()]
    given = {"squadrons": pick("squadrons", parts[1]), "munitions": pick("munitions", parts[2])}
    filled = default_loadout(ship, known, given)
    return {"ship": ship, "squadrons": given["squadrons"] + filled["squadrons"][len(given["squadrons"]):],
            "munitions": given["munitions"] + filled["munitions"][len(given["munitions"]):]}


def _find_fleet(view, key):
    composer, _sep, name = key.rpartition("/")
    hits = [(c, n) for c in view for n in c["fleets"] if n.lower() == name.lower() and (not composer or c["name"].lower() == composer.lower())]
    if not hits:
        raise ValueError("no fleet called %r (shipdb enemyfleets lists them)" % key)
    return hits


def _flag(value):
    if str(value).lower() in ("yes", "true", "on", "1"):
        return True
    if str(value).lower() in ("no", "false", "off", "0"):
        return False
    raise ValueError("expected yes or no, got %r" % value)


def _settings(composer, name, ships, known, tags, args):
    """({fleet setting: value}, the composer's sets with the fleet added, or None) from SETTING VALUE pairs"""
    change, sets, rest, old = {}, None, list(args), ships
    ships = copy.deepcopy(ships)
    while rest:
        word = rest.pop(0).lower()
        if not rest:
            raise ValueError("%s needs a value" % word)
        value = rest.pop(0)
        if word == "ships":
            ships = [_parse_ship(x, known) for x in value.split(";") if x.strip()]
        elif word == "add":
            ships.append(_parse_ship(value, known))
        elif word == "remove":
            index = int(value) if value.isdigit() else 0
            if not 1 <= index <= len(ships):
                raise ValueError("remove takes a ship number from 1 to %d" % len(ships))
            del ships[index - 1]
        elif word in ("wave", "suffix"):
            change[word] = value
        elif word == "tag":
            change["tag"] = next((i for i, tag in tags.items() if value.lower() in (tag.lower(), str(i))), None)
            if change["tag"] is None:
                raise ValueError("fleet tags: " + ", ".join(tags.values()))
        elif word == "dlc":
            change["dlc"] = [] if value in ("-", "none") else [int(x) for x in value.split(",")]
        elif word == "sets":
            sets = sets or copy.deepcopy(composer["sets"])
            for number in value.split(","):
                index = int(number) - 1 if number.strip().isdigit() else -1
                if not 0 <= index < len(sets):
                    raise ValueError("%s has sets 1 to %d" % (composer["name"], len(sets)))
                if name not in sets[index]["fleets"]:
                    sets[index]["fleets"].append(name)
        elif word in FLAGS:
            change[word] = _flag(value)
        else:
            raise ValueError("unknown fleet setting %r" % word)
    if ships != old:
        change["ships"] = ships
    return change, sets


def _fleet_edits(view, known, tags, args):
    edits = {}
    for composer, name in _find_fleet(view, args[0]):
        change, sets = _settings(composer, name, composer["fleets"][name]["ships"], known, tags, args[1:])
        edits[composer["name"]] = {"fleets": {name: change}, "sets": sets}
    return edits


def _find_composer(view, name, example):
    composer = next((c for c in view if c["name"].lower() == name.lower()), None)
    if composer is None:
        raise ValueError("name the composer too, e.g. %s/%s (there are: %s)" % (view[0]["name"], example, ", ".join(c["name"] for c in view)))
    return composer


def _new_fleet_edits(view, known, tags, args):
    """COMPOSER/NAME [like FLEET] SETTING VALUE ..."""
    composer_name, _sep, name = args[0].partition("/")
    composer = _find_composer(view, composer_name, "My fleet")
    name, rest, like, ships = _new_name(name, composer["fleets"]), list(args[1:]), None, []
    if rest[0].lower() == "like":
        if len(rest) < 2:
            raise ValueError("like needs a fleet name")
        like = next((n for n in composer["fleets"] if n.lower() == rest[1].lower()), None)
        if like is None:
            raise ValueError("%s has no fleet called %r (shipdb enemyfleets lists them)" % (composer["name"], rest[1]))
        ships, rest = composer["fleets"][like]["ships"], rest[2:]
    change, sets = _settings(composer, name, ships, known, tags, rest)
    return {composer["name"]: {"new": {name: {**change, "like": like}}, "sets": sets}}


def _remove_fleet_edits(view, args):
    """take the fleet out of its sets and remove it"""
    if len(args) != 1:
        raise ValueError("removeenemyfleet takes one fleet")
    hits = _find_fleet(view, args[0])
    hits = [hit for hit in hits if hit[1] in hit[0]["own"]] or hits         # the other campaign may have a stock fleet of that name
    edits = {}
    for composer, name in hits:
        sets = [{**row, "fleets": [n for n in row["fleets"] if n != name]} for row in composer["sets"]]
        empty = [row["name"] for row in sets if not row["fleets"]]
        if empty and name in composer["own"]:
            raise ValueError("%s is the only fleet of set %s; add another fleet to that set first" % (name, ", ".join(empty)))
        edits[composer["name"]] = {"remove": [name], "sets": sets if sets != composer["sets"] else None}
    return edits


def _set_edits(view, args):
    """COMPOSER/NUMBER field value ...  or  COMPOSER/new name ..."""
    composer_name, _sep, number = args[0].rpartition("/")
    composer = _find_composer(view, composer_name, "1")
    sets = copy.deepcopy(composer["sets"])
    if number.lower() == "new":
        sets.append({"name": "New set", "unlock": 1, "points": 0, "fleets": []})
        index = len(sets) - 1
    else:
        index = int(number) - 1 if number.isdigit() else -1
        if not 0 <= index < len(sets):
            raise ValueError("%s has sets 1 to %d" % (composer["name"], len(sets)))
    if len(args) % 2 == 0:
        raise ValueError("give KEY VALUE pairs after the set")
    for key, value in zip(args[1::2], args[2::2]):
        key = key.lower()
        if key in ("name", "unlock", "points"):
            sets[index][key] = value
        elif key == "fleets":
            sets[index]["fleets"] = [x.strip() for x in value.split(",") if x.strip()]
        else:
            raise ValueError("a fleet set has name, unlock, points and fleets, not %r" % key)
    return {composer["name"]: {"sets": sets}}


def _difficulty_edits(view, S, args):
    names = {v.lower(): k for k, v in difficulty_names(S).items()}
    if len(args) < 3 or len(args) % 2 == 0:
        raise ValueError("give a difficulty and KEY VALUE pairs (multiplier, additional, cap, unlimited)")
    level = names.get(args[0].lower(), int(args[0]) if args[0].isdigit() else None)
    if level is None:
        raise ValueError("difficulties: " + ", ".join(names))
    row = {"difficulty": level}
    for key, value in zip(args[1::2], args[2::2]):
        if key not in ("multiplier", "additional", "cap", "unlimited"):
            raise ValueError("unknown difficulty setting %r" % key)
        row[key] = _flag(value) if key == "unlimited" else value
    return {composer["name"]: {"difficulty": [row]} for composer in view}


def cli(a):
    """enemyfleets [TEXT] [--json]
    setenemyfleet FLEET [ships "SHIP:SQUADRONS:MUNITIONS;..."] [add SHIP[:..[:..]]] [remove N] [wave N] [survival|reinforcement|disadvantaged|skirmish yes|no] [dlc IDS|none]
                  [suffix TEXT] [tag None|Hacking|Gunship|Carrier|Cruiser|Basestar] [sets N,N]
    newenemyfleet COMPOSER/NAME [like FLEET] [the settings of setenemyfleet]
    removeenemyfleet FLEET
    swapenemyship OLD NEW [TEXT] [EVERY]
    setenemyset COMPOSER/NUMBER|COMPOSER/new [name ..] [unlock N] [points N] [fleets A,B]
    setenemydifficulty Easy|Normal|.. [multiplier F] [additional N] [cap N] [unlimited yes|no]"""
    S = sd.Schema(a.dll)
    levels = lt.cli_levels(a)
    try:
        view, known, args = read(S, levels), catalogue(S, levels), list(a.args)
        if a.cmd == "enemyfleets":
            _show(view, known, " ".join(args), a.json)
            return
        needed = {"setenemyfleet": 3, "newenemyfleet": 3, "removeenemyfleet": 1, "swapenemyship": 2, "setenemyset": 3, "setenemydifficulty": 3}[a.cmd]
        if len(args) < needed:
            raise ValueError("usage: shipdb " + cli.__doc__)
        if a.cmd == "setenemyfleet":
            edits = _fleet_edits(view, known, tag_names(S), args)
        elif a.cmd == "newenemyfleet":
            edits = _new_fleet_edits(view, known, tag_names(S), args)
        elif a.cmd == "removeenemyfleet":
            edits = _remove_fleet_edits(view, args)
        elif a.cmd == "swapenemyship":
            every = int(args.pop()) if len(args) > 3 else 1
            if every < 1:
                raise ValueError("EVERY is 1 or more")
            edits = swap_edits(view, known, _pick(known["ships"], args[0], "ship"), _pick(known["ships"], args[1], "ship"),
                               args[2] if len(args) > 2 else "", every)
        elif a.cmd == "setenemyset":
            edits = _set_edits(view, args)
        else:
            edits = _difficulty_edits(view, S, args)
        outputs, log = apply(S, levels, edits, known)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    lt.cli_write(a, outputs, log)


def _show(view, known, text, as_json):
    if as_json:
        print(json.dumps(view, indent=1))
        return
    for composer in view:
        print("%s (%s)%s" % (composer["name"], ", ".join(composer["files"]), "; DIFFERENT in " + ", ".join(composer["differs"]) if composer["differs"] else ""))
        for d in composer["difficulty"]:
            print("  difficulty %d: fleet points x%.2f, %d additional fleets, cap %d%s" % (d["difficulty"], d["multiplier"], d["additional"], d["cap"], ", unlimited" if d["unlimited"] else ""))
        for index, row in enumerate(composer["sets"], 1):
            if text.lower() in (composer["name"] + "/" + row["name"] + " " + " ".join(row["fleets"])).lower():
                print("  set %-3d %-24s mission %-3d from %6d points: %s" % (index, row["name"], row["unlock"], row["points"], ", ".join(row["fleets"])))
        for name, fleet in composer["fleets"].items():
            if text.lower() not in (composer["name"] + "/" + name).lower():
                continue
            use = (["survival %s %d" % ("reinforcement" if fleet["reinforcement"] else "wave", fleet["wave"])] if fleet["survival"] else []) + (["skirmish"] if fleet["skirmish"] else []) + (["created"] if name in composer["own"] else [])
            print("  fleet %-34s %6d points  %-26s %s" % (name, points(fleet["ships"], known), " + ".join(use), ships_text(fleet["ships"], known)))
