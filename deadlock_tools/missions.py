"""Story missions: enemy ships, map location and rewards, dialogue and objectives (mission_story.py), and copies of a mission as a scene of its own.

A mission is spread over three places (docs/game/custom-campaigns.md):

  * WarRoomDataTables.StoryMissionInfo (level5 and level85): location, rewards, text IDs, scene name. A mission's number
    is its position in that list, and campaign progress, ship unlocks and enemy fleet strength go by that number.
  * its own scene file, levelN: the `Scenario` component lists the enemy ships, each a complete ship object in the scene.
  * BuildSettings in globalgamemanagers: the scene list; a scene's position in it is the N of its level file.

Listing and changing the list, positions and rewards works on the raw bytes. Adding a ship copies the whole ship object
(about 300 objects) from this or another mission's scene, which needs the UnityPy package.

Every function takes `files`, an object with read(name) -> bytes and names() -> file names, and returns changed files as
{file name: bytes}. Nothing here writes to disk.
"""
import array
import bisect
import copy
import hashlib
import os
import re
import struct
import sys

from deadlock_tools import level_tables as lt, mission_script, mission_story as story, shipdb as sd

TABLE_LEVELS = ("level5", "level85")
MENU_LEVEL = "level3"                    # main menu: its copy of the campaign scripts is the one the game keeps
FROM_START = -1                          # RoundToSpawn of a ship that is there when the battle starts
DYNAMIC_LOCATION = 999                   # the campaign script picks the place (Ghost Fleet, Armistice)
MAX_ENEMIES = 40                         # the largest stock mission has 30
MAX_COORDINATE = 20000
STORY_EDITS = ("conversations", "briefing", "objectives", "minRounds", "script")
CAMPAIGNS = {0: "Deadlock", 1: "The Broken Alliance", 2: "Sin and Sacrifice", 3: "Resurrection", 4: "Ghost Fleet Offensive", 5: "Armistice"}
SCENE_NAME = re.compile(r"[a-z][a-z0-9_]{2,39}", re.ASCII)
_DATA_FILE = re.compile(r"level\d+|sharedassets\d+\.assets|resources\.assets|globalgamemanagers(\.assets)?")
VETERANCY, DIFFICULTY = "JABKBFLINIH", "DDODCGAHHJG"
_ENEMY_FIELDS = {"round": "RoundToSpawn", "veterancy": "CylonVeterancyRank", "difficulty": "MinDifficultyLevel"}


class Folders:
    """game data files, each taken from the first of the folders that has it"""

    def __init__(self, folders):
        self.paths, self._data = {}, {}
        for folder in folders:
            if os.path.isdir(folder):
                for name in os.listdir(folder):
                    if _DATA_FILE.fullmatch(name):
                        self.paths.setdefault(name, os.path.join(folder, name))

    def names(self):
        return self.paths.keys()

    def read(self, name):
        if name not in self._data:
            if name not in self.paths:
                raise ValueError("%s was not found in the configured game folders. Missions need the game's complete BSG_Data folder." % name)
            with open(self.paths[name], "rb") as stream:
                self._data[name] = stream.read()
        return self._data[name]


# --------------------------------------------------------------------------- reading
def _prefix(S, typedef, body, last):
    """(fields up to and including `last`, offset behind it). The rest of the component stays unread: later fields of
    Scenario hold UnityEvents, which the DLL's own field layout does not describe."""
    reader, tree = sd.Reader(S, body, lt.HEADER), {}
    for name, sig, context in S.fields(S.typedef_index(typedef), ()):
        saved, reader.ctx = reader.ctx, context
        tree[name], _ = reader.typ(sig, 1)
        reader.ctx = saved
        if name == last:
            return lt.plain(tree), reader.p
    raise ValueError("%s has no field %s" % (typedef, last))


def _pack_prefix(S, typedef, tree, last):
    writer = lt.Writer(S)
    for name, sig, context in S.fields(S.typedef_index(typedef), ()):
        saved, writer.ctx = writer.ctx, context
        writer.put(sig, 1, tree[name])
        writer.ctx = saved
        if name == last:
            return bytes(writer.out)


def script_names(files):
    """{path id: class name} of the MonoScripts in globalgamemanagers.assets"""
    data, out = files.read("globalgamemanagers.assets"), {}
    for pid, off, _size, cid, _e in sd.read_objects(data):
        if cid == 115:
            length = struct.unpack_from("<i", data, off)[0]
            out[pid] = data[off + 4:off + 4 + length].decode("utf-8", "replace")
    return out


def _build_settings(data):
    """(path id, body, scene paths, offset behind the scene list)"""
    pid, off, size = next((p, o, s) for p, o, s, cid, _e in sd.read_objects(data) if cid == 141)
    body = data[off:off + size]
    count, at, scenes = struct.unpack_from("<i", body)[0], 4, []
    for _ in range(count):
        length = struct.unpack_from("<i", body, at)[0]
        scenes.append(body[at + 4:at + 4 + length].decode("utf-8"))
        at = (at + 4 + length + 3) & ~3
    return pid, body, scenes, at


def scene_files(files):
    """{scene name: level file name}"""
    scenes = _build_settings(files.read("globalgamemanagers"))[2]
    return {path.rsplit("/", 1)[-1].rsplit(".", 1)[0]: "level%d" % index for index, path in enumerate(scenes)}


class Scene:
    """One mission's level file, read from its raw bytes"""

    def __init__(self, S, scripts, data):
        self.S, self.scripts, self.data = S, scripts, data
        self.objects = {pid: (off, size, cid) for pid, off, size, cid, _e in sd.read_objects(data)}
        self.scenario = next((p for p in self.objects if self.kind(p) == "Scenario"), None)
        if self.scenario is None:
            raise ValueError("this scene has no Scenario component, so it is not a mission")
        self.tree, self.rest = _prefix(S, "Scenario", self.body(self.scenario), "Enemies")
        self.has_graph = any(self.kind(p) == "FlowScript" for p in self.objects)      # then the graph shows which ships it uses
        self.ships = [self._ship(entry) for entry in self.tree["Enemies"]]

    def body(self, pid):
        off, size, _cid = self.objects[pid]
        return self.data[off:off + size]

    def kind(self, pid):
        off, _size, cid = self.objects[pid]
        return self.scripts.get(struct.unpack_from("<q", self.data, off + 20)[0]) if cid == 114 else cid

    def components(self, go):
        body = self.body(go)
        return [struct.unpack_from("<q", body, 8 + 12 * i)[0] for i in range(struct.unpack_from("<i", body)[0])]

    def name(self, go):
        body = self.body(go)
        at = 8 + 12 * struct.unpack_from("<i", body)[0]
        return body[at + 4:at + 4 + struct.unpack_from("<i", body, at)[0]].decode("utf-8", "replace")

    def extras(self):
        """names of the special scripts that sit next to Scenario"""
        kinds = (self.kind(c) for c in self.components(struct.unpack_from("<q", self.data, self.objects[self.scenario][0] + 4)[0]))
        return [k for k in kinds if isinstance(k, str) and k not in ("Scenario", "FlowScriptController", "Blackboard")]

    def _ship(self, entry):
        go = entry["Object"][1][1]
        if go not in self.objects:
            return {"object": go, "info": None, "name": "(missing)", "type": None, "position": None, "scripted": True}
        parts = self.components(go)
        pid = next((p for p in parts if self.kind(p) == "ShipInfo"), None)
        info = pid and _prefix(self.S, "ShipInfo", self.body(pid), "ShipId")[0]
        position = [float("%.7g" % v) for v in struct.unpack_from("<3f", self.body(parts[0]), 28)]
        return {"object": go, "info": pid, "name": self.name(go), "type": info and info["ShipType"], "position": position,
                "scripted": bool(entry["WaitForObjectiveEvent"]) and not self.has_graph}

    def subtree(self, go):
        """path ids of a ship object with everything below it"""
        out, stack = [], [self.components(go)[0]]
        while stack:
            body = self.body(stack.pop())                       # Transform: GameObject, rotation, position, scale, children
            owner = struct.unpack_from("<q", body, 4)[0]
            out += [owner, *self.components(owner)]
            stack += [struct.unpack_from("<q", body, 60 + 12 * i)[0] for i in range(struct.unpack_from("<i", body, 52)[0])]
        return out

    def mark_scripted(self):
        """flag the ships an objective or another script of the mission points at: those must stay in the mission"""
        owners = {}
        for ship in self.ships:
            if ship["type"] is not None:
                for pid in [ship["object"], *self.components(ship["object"])]:
                    owners[pid] = ship
        if not owners:
            return self
        inside = {pid: ship["object"] for ship in self.ships if ship["type"] is not None for pid in self.subtree(ship["object"])}
        spans = sorted((off, off + size, pid) for pid, (off, size, _c) in self.objects.items())
        starts = [s[0] for s in spans]
        listed = self.objects[self.scenario][0] + self.rest     # references in the enemy list itself do not count
        words = array.array("i", self.data[:len(self.data) & ~3])   # a pointer is three words: file 0, id, 0
        if sys.byteorder == "big":
            words.byteswap()
        for n, word in enumerate(words):
            if word in owners and 0 < n < len(words) - 1 and not words[n - 1] and not words[n + 1]:
                ship = owners[word]
                if not ship["scripted"] and self._refers(4 * n - 4, spans, starts, inside, ship["object"], listed):
                    ship["scripted"] = True
        return self

    def _refers(self, at, spans, starts, inside, ship, listed):
        """is the pointer at this offset held by an object outside the ship (and not by the enemy list)?"""
        index = bisect.bisect_right(starts, at) - 1
        if index < 0 or at + 12 > spans[index][1]:
            return False
        pid = spans[index][2]
        return inside.get(pid) != ship and not (pid == self.scenario and at < listed)


def _war_tables(S, files):
    return {name: files.read(name) for name in TABLE_LEVELS if name in files.names()}


def _missions(S, files):
    for data in _war_tables(S, files).values():
        found = lt.find(S, data, "WarRoomDataTables", lambda tree: bool(tree["StoryMissionInfo"]))
        if found:
            return found[3]["StoryMissionInfo"]
    raise ValueError("no level file here holds the story mission table (level5, level85)")


def locations(S, scripts, files):
    """[{id, name, hidden}] of the places on the war table; a hidden one appears only when a campaign script shows it"""
    out = {}
    for name, data in _war_tables(S, files).items():
        objects = {pid: (off, size, cid) for pid, off, size, cid, _e in sd.read_objects(data)}
        for off, size, cid in objects.values():
            if cid != 114 or scripts.get(struct.unpack_from("<q", data, off + 20)[0]) != "AnchorPoint":
                continue
            tree, _ = _prefix(S, "AnchorPoint", data[off:off + size], "allowedFactions")
            start = objects[struct.unpack_from("<q", data, off + 4)[0]][0]
            at = start + 8 + 12 * struct.unpack_from("<i", data, start)[0]
            title = data[at + 4:at + 4 + struct.unpack_from("<i", data, at)[0]].decode("utf-8", "replace")
            if 0 in tree["allowedFactions"]:                    # the player's fleets can go there
                out.setdefault(tree["AnchorId"], {"id": tree["AnchorId"], "name": title, "hidden": not tree["StartVisible"]})
    return sorted(out.values(), key=lambda row: (row["hidden"], row["name"]))


def campaign_use(scripts, files):
    """{scene name: [campaign type]} from the AddStoryMission steps of the campaign scripts"""
    data, out = files.read(MENU_LEVEL), {}
    objects = {pid: (off, size, cid) for pid, off, size, cid, _e in sd.read_objects(data)}
    kind = lambda pid: scripts.get(struct.unpack_from("<q", data, objects[pid][0] + 20)[0]) if objects[pid][2] == 114 else None

    def components(go):
        off = objects[go][0]
        return [struct.unpack_from("<q", data, off + 8 + 12 * i)[0] for i in range(struct.unpack_from("<i", data, off)[0])]

    for pid, (off, _size, _cid) in objects.items():
        if kind(pid) != "AddStoryMissionCampaignAction":
            continue
        transform = components(struct.unpack_from("<q", data, off + 4)[0])[0]
        base = objects[transform][0]
        father = struct.unpack_from("<q", data, base + 56 + 12 * struct.unpack_from("<i", data, base + 52)[0] + 4)[0]
        if father not in objects:
            continue
        manager = next((c for c in components(struct.unpack_from("<q", data, objects[father][0] + 4)[0]) if kind(c) == "CampaignManager"), None)
        if manager is None:
            continue
        campaign, at = struct.unpack_from("<i", data, objects[manager][0] + 32)[0], off + 40
        for _ in range(struct.unpack_from("<i", data, off + 36)[0]):
            length = struct.unpack_from("<i", data, at)[0]
            scene = data[at + 4:at + 4 + length].decode("utf-8", "replace")
            at = (at + 4 + length + 3) & ~3
            if campaign not in out.setdefault(scene, []):
                out[scene].append(campaign)
    return out


def titles(files):
    """{mission text ID: English title}"""
    from deadlock_tools import localisation
    rows = localisation.Localisation(files.read("resources.assets")).table("mission_titles")["rows"]
    return {row["id"]: row["translations"].get("en", {}).get("text", "") for row in rows}


def overview(S, files):
    """{"missions": [...], "locations": [...], "ships": {type: ship type name}, ...} for the mission list and its forms"""
    scripts, levels, text = script_names(files), scene_files(files), titles(files)
    places, use = locations(S, scripts, files), campaign_use(scripts, files)
    from deadlock_tools import campaigns                         # which needs this module
    called = {**CAMPAIGNS, **campaigns.names(S, files)}
    missions = []
    for number, info in enumerate(_missions(S, files), 1):
        scene = info["EnvironmentName"]
        missions.append({"number": number, "title": text.get(info["DescriptionID"], "") or info["name"], "scene": scene, "file": levels.get(scene),
                         "location": info["AnchorPointId"], "tylium": info["StoryRewards"]["Tylium"], "rp": info["StoryRewards"]["ReqPoints"],
                         "campaigns": [called.get(c, "Campaign %d" % c) for c in sorted(use.get(scene, []))]})
    return {"missions": missions, "locations": places, "veterancy": sd.enum_names(S, S.typedef_index(VETERANCY)),
            "difficulties": sd.enum_names(S, S.typedef_index(DIFFICULTY)), "maxEnemies": MAX_ENEMIES, "story": story.choices()}


def donors(S, files):
    """{ship type: [(scene name, position in its enemy list)]}: where a ship of each type can be copied from"""
    scripts, levels, out = script_names(files), scene_files(files), {}
    for info in _missions(S, files):
        name = levels.get(info["EnvironmentName"])
        if name not in files.names():
            continue
        try:
            scene = Scene(S, scripts, files.read(name))
        except ValueError:
            continue
        for index, ship in enumerate(scene.ships):
            if ship["type"] is not None:
                out.setdefault(ship["type"], []).append((info["EnvironmentName"], index))
    return out


def _find(S, files, number):
    missions = _missions(S, files)
    if type(number) is not int or not 1 <= number <= len(missions):
        raise ValueError("there is no mission %s (1 to %d)" % (number, len(missions)))
    info = missions[number - 1]
    name = scene_files(files).get(info["EnvironmentName"])
    if name not in files.names():
        raise ValueError("the scene file of mission %d (%s) was not found" % (number, info["EnvironmentName"]))
    return info, name


def read(S, files, number, ships=None):
    """one mission with its enemy ships, dialogue and objectives. ships: {ship type: name}, for the objective texts"""
    info, name = _find(S, files, number)
    data = files.read(name)
    scene = Scene(S, script_names(files), data).mark_scripted()
    enemies = [{**ship, **{key: entry[field] for key, field in _ENEMY_FIELDS.items()}, "waits": bool(entry["WaitForObjectiveEvent"])}
               for ship, entry in zip(scene.ships, scene.tree["Enemies"])]
    return {"number": number, "scene": info["EnvironmentName"], "file": name, "location": info["AnchorPointId"],
            "tylium": info["StoryRewards"]["Tylium"], "rp": info["StoryRewards"]["ReqPoints"], "grid": scene.tree["GridSize"], "enemies": enemies,
            "extras": scene.extras(), "story": story.read(S, files, info, scene, ships), "revision": hashlib.sha256(data).hexdigest()}


# --------------------------------------------------------------------------- editing
def _table_edit(S, files, change):
    return lt.edit_all(S, _war_tables(S, files), "WarRoomDataTables", change, lambda tree: bool(tree["StoryMissionInfo"]))


def _enemy_values(S, row, what):
    kinds = {"round": (FROM_START, 200), "veterancy": VETERANCY, "difficulty": DIFFICULTY}
    out = {}
    for key, rule in kinds.items():
        if key not in row:
            continue
        if isinstance(rule, str):
            value = lt.number(row[key], "int", -10**6, 10**6, "%s %s" % (what, key))
            if value not in sd.enum_names(S, S.typedef_index(rule)):
                raise ValueError("%s: %s is not a valid %s" % (what, value, key))
        else:
            value = lt.number(row[key], "int", *rule, "%s arrival round" % what)
        out[_ENEMY_FIELDS[key]] = value
    return out


def _arrival(scene, entry, row, what):
    """set or clear "waits": the ship is not there until a step of the mission's script brings it in"""
    if row.get("waits") is not None and bool(row["waits"]) != bool(entry["WaitForObjectiveEvent"]):
        if not scene.has_graph:
            raise ValueError("%s: only a mission with a script can bring ships in by script; choose a round instead" % what)
        entry.update(WaitForObjectiveEvent=bool(row["waits"]), RoundToSpawn=0 if row["waits"] else row.get("round", FROM_START))
    return entry


def _position(row, what):
    if len(row) != 3:
        raise ValueError("%s: a position has three numbers" % what)
    return [lt.number(v, "float", -MAX_COORDINATE, MAX_COORDINATE, "%s position %s" % (what, axis)) for v, axis in zip(row, "x y z".split())]


def apply(S, files, number, edits, tools=None):
    """edits: {"location", "tylium", "rp", "enemies": [{"object": path id} or {"copy": [scene, index]}, each with optional
    "round", "waits", "veterancy", "difficulty", "position"], "conversations", "briefing", "objectives", "minRounds", "script" (these five:
    mission_story.apply), "revision"}. `enemies` is the whole new list, in order.
    tools: (UnityPy, TypeTreeGenerator, Managed folder, BSG_Data folder), needed to add ships.
    Returns ({file: bytes}, log)."""
    info, name = _find(S, files, number)
    out, log = {}, []
    wanted = {}
    if edits.get("location") is not None and int(edits["location"]) != info["AnchorPointId"]:
        places = {row["id"]: row for row in locations(S, script_names(files), files)}
        place = places.get(int(edits["location"]))
        if info["AnchorPointId"] == DYNAMIC_LOCATION:
            raise ValueError("the campaign script picks this mission's location, so it can't be set here")
        if place is None:
            raise ValueError("unknown map location %s" % edits["location"])
        wanted["AnchorPointId"] = place["id"]
        log.append("location: %s -> %s" % (places.get(info["AnchorPointId"], {}).get("name", info["AnchorPointId"]), place["name"]))
    rewards = {}
    for key, field, label in (("tylium", "Tylium", "Tylium reward"), ("rp", "ReqPoints", "RP reward")):
        if edits.get(key) is not None:
            value = lt.number(edits[key], "int", 0, 10**6, label)
            if value != info["StoryRewards"][field]:
                rewards[field] = value
                log.append("%s: %d -> %d" % (label, info["StoryRewards"][field], value))
    data = new = files.read(name)
    told, scripts, briefing = any(edits.get(key) is not None for key in STORY_EDITS), script_names(files), None
    if (told or edits.get("enemies") is not None) and edits.get("revision") and edits["revision"] != hashlib.sha256(data).hexdigest():
        raise ValueError("the mission changed on disk. Reload it before saving.")
    if told:                                                     # first: a ship an objective lets go of can be removed below
        new, briefing, texts, lines = story.apply(S, files, info, Scene(S, scripts, data), edits)
        out.update(texts)
        log += lines
    if wanted or rewards or briefing is not None:
        def change(tree):
            entry = tree["StoryMissionInfo"][number - 1]
            entry.update(wanted)
            entry["StoryRewards"].update(rewards)
            if briefing is not None:
                entry["MissionBriefingDialogue"]["Lines"] = briefing
        out.update(_table_edit(S, files, change))
    if edits.get("enemies") is not None:
        before = new
        new, lines = _edit_enemies(S, files, info["EnvironmentName"], new, edits["enemies"], tools)
        if new != before:
            log += lines
    if new != data:
        out[name] = new
        scene = Scene(S, scripts, new)
        log += _arrival_note(story.Story(S, scene)) + _waiting_note(scene)
    return out, log


def _arrival_note(told):
    """a warning when the player can win before the last enemies arrive: ships that are not there yet do not count"""
    last = max((e["RoundToSpawn"] for e in told.tree["Enemies"] if not e["WaitForObjectiveEvent"]), default=FROM_START)
    if told.listed and last > told.tree["MinimumRounds"] and any(row["ObjectiveType"] in (0, 4) for row in told.tree["MissionObjectives"]):
        return ["note: ships arrive up to round %d, but the mission can be won from round %d by destroying the ships that are there" % (
            last, told.tree["MinimumRounds"])]
    return []


def _waiting_note(scene):
    """ships that wait for the script although no step brings them in"""
    script = mission_script.of(scene)
    if script is None:
        return []
    brought = {row["values"]["Ship"] for row in mission_script.steps(script) if row["kind"] == "SpawnShipNextRoundNode"}
    return ["note: %s waits for the script, but no step “Bring in a ship next round” names it yet" % ship["name"]
            for ship, entry in zip(scene.ships, scene.tree["Enemies"]) if entry["WaitForObjectiveEvent"] and ship["info"] not in brought]


def _beside(scene, adding):
    """a free place for a ship without a position: 400 units to the side of the last enemy"""
    known = [a[3] for a in adding] or [s["position"] for s in scene.ships if s["position"]] or [[0, 0, -3000]]
    return [known[-1][0] + 400, *known[-1][1:]]


def _edit_enemies(S, files, scene_name, data, rows, tools):
    scripts = script_names(files)
    scene = Scene(S, scripts, data).mark_scripted()
    if not rows:
        raise ValueError("a mission needs at least one enemy ship")
    if len(rows) > MAX_ENEMIES:
        raise ValueError("a mission can have at most %d enemy ships here" % MAX_ENEMIES)
    current = {ship["object"]: (ship, entry) for ship, entry in zip(scene.ships, scene.tree["Enemies"])}
    kept = [row["object"] for row in rows if "object" in row]
    if len(set(kept)) != len(kept) or not set(kept) <= current.keys():
        raise ValueError("the enemy list names a ship twice, or one this mission does not have")
    for go, (ship, _entry) in current.items():
        if go not in kept and ship["scripted"]:
            raise ValueError("%s can't be removed: the mission's objectives or script use it" % ship["name"])
    log = ["removed %s" % ship["name"] for go, (ship, _e) in current.items() if go not in kept]

    entries, moves, adding = [], {}, []
    donor_scenes = {scene_name: scene}
    levels = scene_files(files)
    taken = {ship["name"] for ship in scene.ships}
    for row in rows:
        if "object" in row:
            ship, old = current[row["object"]]
            entry = _arrival(scene, {**copy.deepcopy(old), **_enemy_values(S, row, ship["name"])}, row, ship["name"])
            if entry != old:
                log.append("changed %s" % ship["name"])
            if row.get("position") is not None and ship["position"] is not None:
                position = _position(row["position"], ship["name"])
                if struct.pack("<3f", *position) != struct.pack("<3f", *ship["position"]):
                    moves[ship["object"]] = position
                    log.append("moved %s" % ship["name"])
        else:
            source, index = row["copy"]
            if source not in donor_scenes:
                if levels.get(source) not in files.names():
                    raise ValueError("unknown mission scene %r" % (source,))
                donor_scenes[source] = Scene(S, scripts, files.read(levels[source]))
            donor = donor_scenes[source]
            if type(index) is not int or not 0 <= index < len(donor.ships) or donor.ships[index]["type"] is None:
                raise ValueError("there is no ship %s in %s" % (index, source))
            ship = donor.ships[index]
            base = re.sub(r"(_Mod)?[ _]*[0-9()]*$", "", ship["name"]) or "Ship"
            label = next("%s_Mod%d" % (base, n) for n in range(1, 10**4) if "%s_Mod%d" % (base, n) not in taken)
            taken.add(label)
            entry = copy.deepcopy(donor.tree["Enemies"][index])
            entry.update({"RoundToSpawn": FROM_START, "WaitForObjectiveEvent": False, "CameraMovementName": ""}, **_enemy_values(S, row, label))
            entry = _arrival(scene, entry, row, label)
            position = _position(row["position"], label) if row.get("position") is not None else _beside(scene, adding)
            adding.append((donor, ship["object"], label, position, entry))
            log.append("added %s (copied from %s)" % (label, source))
        entries.append(entry)

    if adding:
        if tools is None:
            raise ValueError("adding a ship needs the UnityPy package")
        data, roots = _copy_ships(data, [(d.data, d.subtree(go), go, label, position) for d, go, label, position, _e in adding], tools)
        for (_d, _go, _l, _p, entry), root in zip(adding, roots):
            entry["Object"] = ("PPtr", (0, root))
    tree = {**scene.tree, "Enemies": entries}
    body = scene.body(scene.scenario)
    new_body = body[:lt.HEADER] + _pack_prefix(S, "Scenario", tree, "Enemies") + body[scene.rest:]
    if new_body != body:
        data = sd.resize_object(data, scene.scenario, new_body)
    if moves:
        edited = bytearray(data)
        offsets = {pid: off for pid, off, _s, _c, _e in sd.read_objects(data)}
        for go, position in moves.items():
            struct.pack_into("<3f", edited, offsets[scene.components(go)[0]] + 28, *position)
        data = bytes(edited)
    _check(S, scripts, scene, data, entries, {scene.components(go)[0] for go in moves})
    return data, log


def _check(S, scripts, before, data, entries, moved):
    """read the new file back: the wanted enemy list, and every object that was not edited byte for byte as it was"""
    after = Scene(S, scripts, data)
    if after.tree["Enemies"] != entries or any(ship["type"] is None and ship["object"] in after.objects for ship in after.ships):
        raise ValueError("the edited mission did not read back; nothing was written")
    for pid in before.objects:
        if pid not in after.objects or (pid != before.scenario and pid not in moved and before.body(pid) != after.body(pid)):
            raise ValueError("editing the mission changed another object; nothing was written")


def _copy_ships(data, ships, tools):
    """copy ship objects into a level file. ships: [(source file bytes, path ids of the ship, its root, new name, position)].
    Returns (new bytes, [path id of each copy's root])."""
    UnityPy, TypeTreeGenerator, managed, game_data = tools

    def load(content, generator=None):
        env = UnityPy.load(content)
        file = next(iter(env.files.values()))
        if generator is None:
            generator = TypeTreeGenerator(file.unity_version)
            generator.load_local_dll_folder(managed)
        env.typetree_generator, env.path = generator, game_data
        return file, generator

    target, generator = load(data)
    sources = {id(data): target}
    template = next(iter(target.objects.values()))
    next_id, roots = max(target.objects) + 1, []
    for content, ids, root, name, position in ships:
        same = content == data
        if same:
            source = target
        else:
            if id(content) not in sources:
                sources[id(content)] = load(content, generator)[0]
            source = sources[id(content)]
        mapping = {pid: next_id + n for n, pid in enumerate(ids)}
        next_id += len(ids)
        roots.append(mapping[root])

        def external(index):
            """the target's number for the source's external file `index`, added when missing"""
            if same:
                return index
            wanted = source.externals[index - 1]
            for n, known in enumerate(target.externals, 1):
                if known.path.lower() == wanted.path.lower():
                    return n
            target.externals.append(copy.copy(wanted))
            return len(target.externals)

        def pointer(file_id, path_id):
            if not path_id:
                return 0, 0
            if file_id:
                return external(file_id), path_id
            if path_id in mapping:
                return 0, mapping[path_id]
            return (0, path_id) if same else (0, 0)              # something else in the other mission's scene

        def remap(value):
            if isinstance(value, dict):
                if value.keys() == {"m_FileID", "m_PathID"}:
                    file_id, path_id = pointer(value["m_FileID"], value["m_PathID"])
                    return {"m_FileID": file_id, "m_PathID": path_id}
                return {key: remap(item) for key, item in value.items()}
            if isinstance(value, tuple):
                return tuple(remap(item) for item in value)
            return [remap(item) for item in value] if isinstance(value, list) else value

        def type_index(obj):
            wanted = obj.serialized_type
            for n, known in enumerate(target.types):
                if known.class_id == wanted.class_id and known.script_id == wanted.script_id:
                    return n
            added = copy.copy(wanted)
            if wanted.class_id == 114:
                script = copy.copy(source.script_types[wanted.script_type_index])
                script.local_serialized_file_index = external(script.local_serialized_file_index)
                target.script_types.append(script)
                added.script_type_index = len(target.script_types) - 1
            target.types.append(added)
            return len(target.types) - 1

        additions = []
        for pid in ids:
            obj = source.objects[pid]
            raw = bytes(obj.get_raw_data())
            tree = obj.read_typetree()
            obj.save_typetree(tree)
            if bytes(obj.data) != raw:
                raise ValueError("%s: a %s object can't be copied exactly; nothing was written" % (name, obj.type.name))
            obj.data = None
            script = tree.pop("m_Script", None)                  # read at a wrong offset by the type tree; set from the raw bytes below
            tree = remap(tree)
            if script is not None:
                tree["m_Script"] = script
            if pid == root:
                tree["m_Name"] = name
            if pid == ids[1]:                                    # the root object's Transform
                tree["m_LocalPosition"].update(zip("xyz", position))
                tree["m_Father"] = {"m_FileID": 0, "m_PathID": 0}
            obj.save_typetree(tree)
            new = bytearray(obj.data)
            obj.data = None
            if obj.class_id == 114:
                struct.pack_into("<iq", new, 16, external(struct.unpack_from("<i", raw, 16)[0]), struct.unpack_from("<q", raw, 20)[0])
            made = copy.copy(template)
            made.path_id, made.class_id, made.type = mapping[pid], obj.class_id, obj.type
            made.type_id = type_index(obj)
            made.serialized_type = target.types[made.type_id]
            made.data = bytes(new)
            additions.append(made)
        for made in additions:
            target.objects[made.path_id] = made
    return bytes(target.save()), roots


# --------------------------------------------------------------------------- copying
def copy_mission(S, files, number, scene_name, title):
    """add a copy of a mission: its own scene file, scene-list entry, mission table entry and title.
    Returns ({file: bytes}, new mission number, log)"""
    info, name = _find(S, files, number)
    scene_name = str(scene_name).strip()
    if not SCENE_NAME.fullmatch(scene_name):
        raise ValueError("a scene name has 3 to 40 lower-case letters, digits and underscores, and starts with a letter")
    manager = files.read("globalgamemanagers")
    pid, body, scenes, end = _build_settings(manager)
    if scene_name in scene_files(files):
        raise ValueError("the game already has a scene called %s" % scene_name)
    folder = scenes[int(name[5:])].rsplit("/", 1)[0]
    path = ("%s/%s.unity" % (folder, scene_name)).encode("utf-8")
    new_body = struct.pack("<i", len(scenes) + 1) + body[4:end] + struct.pack("<i", len(path)) + path + b"\0" * (-len(path) % 4) + body[end:]
    level = "level%d" % len(scenes)
    if level in files.names():
        raise ValueError("%s already exists but is not in the game's scene list" % level)
    out = {"globalgamemanagers": sd.resize_object(manager, pid, new_body), level: files.read(name)}
    if _build_settings(out["globalgamemanagers"])[2] != scenes + [path.decode("utf-8")]:
        raise ValueError("the new scene list did not read back; nothing was written")
    # each scene is loaded together with the sharedassets file of its number; the .resS files are found by name
    out["sharedassets%d.assets" % len(scenes)] = files.read("sharedassets%s.assets" % name[5:])

    from deadlock_tools import localisation
    text = localisation.Localisation(files.read("resources.assets"))
    table = text.table("mission_titles")
    title = str(title).strip() or "Copy of %s" % scene_name
    out["resources.assets"] = text.update("mission_titles", text.revision, table["next_id"], True, dict.fromkeys(table["languages"], title), "added mission")

    def change(tree):
        entry = copy.deepcopy(tree["StoryMissionInfo"][number - 1])
        entry.update(name=title, EnvironmentName=scene_name, DescriptionID=table["next_id"])
        tree["StoryMissionInfo"].append(entry)
    out.update(_table_edit(S, files, change))
    added = len(_missions(S, files)) + 1
    return out, added, ["copied mission %d (%s) to mission %d, %s (%s)" % (number, info["EnvironmentName"], added, scene_name, level)]
