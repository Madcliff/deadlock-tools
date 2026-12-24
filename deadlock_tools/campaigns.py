"""Campaigns of your own: the story missions and their order, the starting fleets and the starting resources.

A campaign is spread over these places (docs/game/custom-campaigns.md):

  * CampaignSelectionManager.campaignList: title, rules and starting fleets, one entry per campaign.
  * its story script: a CampaignManager object whose child objects are the steps, each a list of action components.
    Both are in the two menu levels, level3 and level97; the main menu's copy stays loaded during the campaign.
  * WarRoomDataTables.BlueprintInfo (level5 and level85): the research list needs a row for the campaign.
  * the `default` text table in resources.assets: title and description.

Only campaigns made here (type 6 and up) can be changed or deleted; the game's own six are left alone.

Every function takes `files` like missions.py does, and returns changed files as {file name: bytes}. Nothing here
writes to disk.
"""
import copy
import struct

from deadlock_tools import fleets, level_tables as lt, missions as mis, shipdb as sd

MENU_LEVELS = ("level3", "level97")
FIRST_OWN = 6                            # campaign types 0 to 5 are the game's
START_LOCATIONS_EXCLUDED = (999, 1000)   # Cylon territory; the Galactica campaigns' staging area
STATIONS = (20, 21, 22, 23, 24, 25)      # starlane stations, the only way between star systems once jumps are limited
SHOWABLE = (31, 55)                      # Marathon and Avalon: hidden places that the game's own scripts show
DAIDALOS = 11
NOT_FOR_FLEETS = {DAIDALOS, 50, 51, 52, 53}     # the Daidalos comes by itself; the others are civilian mission ships
DAIDALOS_SHIP_ID = -1
MAX_MISSIONS, MAX_FLEETS, MAX_DELAY = 60, 8, 50
OFFICER_XP = 20000
SPECIALISATION = "NCICOBNCMNO"
# rule: (ChangeCampaignFlags numbers, label)
RULES = {"cylonFleets": ((2, 3), "The Cylons start with a fleet, build more and move them"),
         "resourceMissions": ((0,), "Resource missions appear"),
         "jumpLimits": ((1, 6), "Jumps have a limited range and a cooldown"),
         "colonyIncome": ((5,), "Colonies pay Tylium and RP"),
         "recruitOfficers": ((4,), "Officers can be recruited")}
KEEP_ARTICLES = 9                        # without it, new story missions stop when too many colonies leave
ACTION = "CampaignAction"


# --------------------------------------------------------------------------- level files
def rewrite(data, changed=(), added=(), removed=()):
    """a level file with objects changed {path id: bytes}, added [(path id, type index, bytes)] and removed {path id}.

    The object table is written again and the objects are laid out in their old order, each on 8 bytes, as Unity does."""
    changed, removed = dict(changed), set(removed)
    _meta, _size, _version, start = struct.unpack_from(">IIII", data)
    objects, count_at = sd.read_objects(data, with_count_offset=True)
    rows = [(pid, struct.unpack_from("<i", data, row + 16)[0], changed.get(pid, data[off:off + size]), off)
            for pid, off, size, _cid, row in objects if pid not in removed]
    rows += [(pid, kind, body, len(data) + n) for n, (pid, kind, body) in enumerate(added)]
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError("an object id is used twice")
    table_end = objects[-1][4] + 20
    head = bytearray(data[:count_at]) + struct.pack("<i", len(rows))
    head += b"\0" * (-len(head) % 4)
    body, offsets = bytearray(), {}
    for pid, _kind, content, _off in sorted(rows, key=lambda row: row[3]):
        body += b"\0" * (-len(body) % 8)
        offsets[pid] = len(body)
        body += content
    for pid, kind, content, _off in sorted(rows):
        head += struct.pack("<qIIi", pid, offsets[pid], len(content), kind)
    head += data[table_end:20 + struct.unpack_from(">I", data)[0]]
    meta = len(head) - 20
    new_start = max((len(head) + 15) & ~15, 4096)
    head += b"\0" * (new_start - len(head))
    struct.pack_into(">II", head, 0, meta, len(head) + len(body))
    struct.pack_into(">I", head, 12, new_start)
    return bytes(head + body)


def _string(text):
    raw = text.encode("utf-8")
    return struct.pack("<i", len(raw)) + raw + b"\0" * (-len(raw) % 4)


def _ints(*values):
    return struct.pack("<%di" % len(values), *values)


class Menu:
    """The campaign list and story scripts in one menu level. Edits collect here until `save`."""

    def __init__(self, S, scripts, data, name):
        self.S, self.data, self.name = S, data, name
        self.objects = {pid: (off, size, cid) for pid, off, size, cid, _e in sd.read_objects(data)}
        self.types = {pid: struct.unpack_from("<i", data, row + 16)[0] for pid, _o, _s, _c, row in sd.read_objects(data)}
        self.changed, self.added, self.removed = {}, {}, set()
        self.next = max(self.objects) + 1
        self.template = {}                                      # {script name or class id: path id of one}
        self.kinds = {}
        for pid, (off, _size, cid) in self.objects.items():
            kind = scripts.get(struct.unpack_from("<q", data, off + 20)[0]) if cid == 114 else cid
            self.kinds[pid] = kind
            self.template.setdefault(kind, pid)
        self.manager = self.template.get("CampaignSelectionManager")
        if self.manager is None:
            raise ValueError("%s has no campaign list" % name)
        reader = sd.Reader(S, self.body(self.manager), lt.HEADER)
        self.tree = lt.plain(reader.obj(S.typedef_index("CampaignSelectionManager")))
        if reader.p != self.objects[self.manager][1] or lt.pack(S, "CampaignSelectionManager", self.tree) != self.body(self.manager)[lt.HEADER:]:
            raise ValueError("the campaign list in %s has an unknown layout" % name)
        self.campaigns = self.tree["campaignList"]

    def body(self, pid):
        if pid in self.changed:
            return self.changed[pid]
        if pid in self.added:
            return self.added[pid]
        off, size, _cid = self.objects[pid]
        return self.data[off:off + size]

    def components(self, go):
        body = self.body(go)
        return [struct.unpack_from("<q", body, 8 + 12 * i)[0] for i in range(struct.unpack_from("<i", body)[0])]

    def owner(self, pid):
        """the GameObject of a component"""
        return struct.unpack_from("<q", self.body(pid), 4)[0]

    def children(self, transform):
        body = self.body(transform)
        return [struct.unpack_from("<q", body, 60 + 12 * i)[0] for i in range(struct.unpack_from("<i", body, 52)[0])]

    def father(self, transform):
        return struct.unpack_from("<q", self.body(transform), 60 + 12 * len(self.children(transform)))[0]

    def script(self, entry):
        """[{"id", "actions": [(name without CampaignAction, bytes behind the header)]}] of a campaign entry"""
        steps = []
        for child in self.children(self.components(self.owner(entry["CampaignManager"][1][1]))[0]):
            parts = self.components(self.owner(child))
            step = {"id": None, "actions": []}
            for pid in parts[1:]:
                kind, tail = self.kinds.get(pid), self.body(pid)[lt.HEADER:]
                if kind == "CampaignActionSet":
                    step["id"] = struct.unpack_from("<i", tail)[0]
                else:
                    step["actions"].append((str(kind).replace(ACTION, ""), tail))
            steps.append(step)
        return steps

    # ---- editing
    def _new(self, like, body):
        pid, self.next = self.next, self.next + 1
        self.added[pid] = body
        self.types[pid], self.kinds[pid] = self.types[like], self.kinds[like]
        return pid

    def _set(self, pid, body):
        (self.added if pid in self.added else self.changed)[pid] = body

    def _set_children(self, transform, children):
        body = self.body(transform)
        end = 56 + 12 * len(self.children(transform))
        self._set(transform, body[:52] + _ints(len(children)) + b"".join(struct.pack("<iq", 0, c) for c in children) + body[end:])

    def _object(self, name, father, like, components):
        """a GameObject under `father` with components [(script name, bytes behind the header)]; returns its component ids"""
        body = self.body(like)
        at = 4 + 12 * struct.unpack_from("<i", body)[0]          # component list, layer, name, tag and active flag
        behind = at + 4 + ((4 + struct.unpack_from("<i", body, at + 4)[0] + 3) & ~3)
        layer = body[at:at + 4]
        like_transform = self.components(like)[0]
        go = self._new(like, b"")
        shape = self.body(like_transform)
        transform = self._new(like_transform, shape[:4] + struct.pack("<q", go) + shape[12:52] + _ints(0) + struct.pack("<iq", 0, father))
        ids = [transform]
        for kind, tail in components:
            if kind not in self.template:
                raise ValueError("%s has no %s to copy" % (self.name, kind))
            header = self.body(self.template[kind])[:lt.HEADER]
            ids.append(self._new(self.template[kind], header[:4] + struct.pack("<q", go) + header[12:] + tail))
        self.added[go] = _ints(len(ids)) + b"".join(struct.pack("<iq", 0, i) for i in ids) + layer + _string(name) + body[behind:]
        self._set_children(father, self.children(father) + [transform])
        return ids

    def remove(self, entry):
        """take a campaign and its story script out"""
        top = self.components(self.owner(entry["CampaignManager"][1][1]))[0]
        stack, father = [top], self.father(top)
        self._set_children(father, [c for c in self.children(father) if c != top])
        while stack:
            transform = stack.pop()
            stack += self.children(transform)
            go = self.owner(transform)
            self.removed |= {go, *self.components(go)}
        self.campaigns.remove(entry)

    def add(self, entry, steps, index=None):
        """add a campaign entry with its story script [(name, id, [(action, bytes)])]"""
        stock = self.owner(self.campaigns[0]["CampaignManager"][1][1])
        stock_transform = self.components(stock)[0]
        stock_step = self.owner(self.children(stock_transform)[0])
        top = self._object("CampaignManager-" + entry["name"], self.father(stock_transform), stock,
                           [("CampaignManager", _ints(entry["CampaignType"], 0))])
        for name, ident, actions in steps:
            self._object("%02d-%s" % (ident, name), top[0], stock_step,
                         [("CampaignActionSet", _ints(ident))] + [(kind + ACTION, tail) for kind, tail in actions])
        entry["CampaignManager"] = ("PPtr", (0, top[1]))
        self.campaigns.insert(len(self.campaigns) if index is None else index, entry)

    def save(self):
        """the new level file, read back and compared"""
        self._set(self.manager, self.body(self.manager)[:lt.HEADER] + lt.pack(self.S, "CampaignSelectionManager", self.tree))
        added = [(pid, self.types[pid], body) for pid, body in self.added.items()]
        data = rewrite(self.data, self.changed, added, self.removed)
        after = {pid: data[off:off + size] for pid, off, size, _c, _e in sd.read_objects(data)}
        wanted = {pid: self.body(pid) for pid in [*self.objects, *self.added] if pid not in self.removed}
        if after != wanted:
            raise ValueError("the edited %s did not read back; nothing was written" % self.name)
        return data


# --------------------------------------------------------------------------- reading
def _menus(S, files):
    scripts = mis.script_names(files)
    return [Menu(S, scripts, files.read(name), name) for name in MENU_LEVELS if name in files.names()]


def _texts(files):
    from deadlock_tools import localisation
    return localisation.Localisation(files.read("resources.assets"))


def _english(text):
    return {row["id"]: row["translations"].get("en", {}).get("text", "") for row in text.table("default")["rows"]}


def names(S, files):
    """{campaign type: title} of the campaigns made here"""
    entries = [e for e in _menus(S, files)[0].campaigns if e["CampaignType"] >= FIRST_OWN]
    text = _english(_texts(files)) if entries else {}
    return {e["CampaignType"]: text.get(e["CampaignTitleID"]) or e["name"] for e in entries}


def _officer_view(officer):
    return {"name": officer["Name"], "xp": officer["XP"], "specialisation": officer["FleetSpecialisation"]} if officer["Name"] else None


def _spec(entry, steps, text):
    """an own campaign as the editor shows it"""
    missions, flags = [], set()
    for step in steps:
        for kind, tail in step["actions"]:
            if kind == "AddStoryMission":
                length = struct.unpack_from("<i", tail, 8)[0]
                missions.append({"scene": tail[12:12 + length].decode("utf-8"), "delay": struct.unpack_from("<i", tail, len(tail) - 4)[0]})
            elif kind == "ChangeCampaignFlags" and struct.unpack_from("<i", tail, 8)[0]:
                flags.add(struct.unpack_from("<i", tail, 4)[0])
    start = entry["CampaignStartingResources"][0]
    own, flagship = [], None
    for fleet in start["ColonialFleets"]:
        view = {"name": fleet["Name"], "location": fleet["AnchorPointId"], "officer": _officer_view(fleet["Commander"]),
                "ships": [{"ship": s["ShipType"], "name": s["Name"], "squadrons": s["ActiveSquadrons"], "munitions": s["ActiveMunitions"]}
                          for s in fleet["FleetShips"] if s["ShipId"] != DAIDALOS_SHIP_ID]}
        if any(s["ShipId"] == DAIDALOS_SHIP_ID for s in fleet["FleetShips"]):
            flagship = view
        else:
            own.append(view)
    return {"type": entry["CampaignType"], "title": text.get(entry["CampaignTitleID"], entry["name"]),
            "description": text.get(entry["CampaignDescriptionID"], ""), "missions": missions, "daidalos": flagship, "fleets": own,
            "tylium": start["StartingTylium"], "rp": start["StartingRP"],
            "rules": {key: set(numbers) <= flags for key, (numbers, _label) in RULES.items()}}


def refusal(info, places):
    """why a mission can't be part of an own campaign, or None"""
    if info["AnchorPointId"] == mis.DYNAMIC_LOCATION:
        return "its place on the map is set by the campaign it belongs to"
    if any(p["PreReqType"] == 1 and p["Id"] < 0 and p["Id"] != DAIDALOS_SHIP_ID for p in info["Prerequisites"]):
        return "it needs the Galactica or another special ship"
    place = places.get(info["AnchorPointId"])
    if place is None or (place["hidden"] and place["id"] not in STATIONS + SHOWABLE):
        return "its place can't be shown on the map"
    return None


def default_spec():
    """what a new campaign starts with"""
    return {"type": None, "title": "My campaign", "description": "A campaign made with Deadlock Tools.", "missions": [],
            "daidalos": {"location": 15, "officer": None, "ships": [{"ship": 6, "name": "Perses"}, {"ship": 6, "name": "Lancer"}]},
            "fleets": [], "tylium": 2000, "rp": 500, "rules": dict.fromkeys(RULES, True)}


def _catalogue(S, files):
    return fleets.catalogue(S, {name: files.read(name) for name in mis.TABLE_LEVELS if name in files.names()})


def fleet_ships(known):
    """{ship type: catalogue row} of the ships a starting fleet can have"""
    return {i: row for i, row in known["ships"].items() if row["faction"] == 0 and not row["craft"] and i not in NOT_FOR_FLEETS}


def overview(S, files):
    """the campaigns page: own campaigns, and what their forms can choose from"""
    scripts, text, titles = mis.script_names(files), _english(_texts(files)), mis.titles(files)
    menu = Menu(S, scripts, files.read(MENU_LEVELS[0]), MENU_LEVELS[0])
    places = {row["id"]: row for row in mis.locations(S, scripts, files)}
    use = mis.campaign_use(scripts, files)
    missions = []
    for number, info in enumerate(mis._missions(S, files), 1):
        missions.append({"number": number, "scene": info["EnvironmentName"], "title": titles.get(info["DescriptionID"], "") or info["name"],
                         "location": info["AnchorPointId"], "refusal": refusal(info, places),
                         "campaigns": [mis.CAMPAIGNS[c] for c in sorted(use.get(info["EnvironmentName"], [])) if c in mis.CAMPAIGNS]})
    known, dlc = _catalogue(S, files), fleets.dlc_names(S)
    return {"campaigns": [_spec(e, menu.script(e), text) for e in menu.campaigns if e["CampaignType"] >= FIRST_OWN],
            "missions": missions, "new": default_spec(),
            "places": [row for row in places.values() if row["id"] not in START_LOCATIONS_EXCLUDED],
            "startPlaces": [i for i, row in places.items() if not row["hidden"] and i not in START_LOCATIONS_EXCLUDED],
            "ships": [{"type": i, "name": row["name"], "points": row["points"], "dlc": dlc.get(row["dlc"], "") if row["dlc"] >= 0 else ""}
                      for i, row in sorted(fleet_ships(known).items(), key=lambda item: item[1]["name"].lower())],
            "specialisations": {i: n for i, n in sd.enum_names(S, S.typedef_index(SPECIALISATION)).items() if i >= 0},
            "rules": {key: label for key, (_numbers, label) in RULES.items()},
            "limits": {"ships": _fleet_info(S, files)["MaxShips"], "points": _fleet_info(S, files)["StartingFleetPointCap"],
                       "fleets": MAX_FLEETS, "missions": MAX_MISSIONS, "delay": MAX_DELAY, "xp": OFFICER_XP}}


def _war_table(S, files):
    for data in mis._war_tables(S, files).values():
        found = lt.find(S, data, "WarRoomDataTables", lambda tree: bool(tree["StoryMissionInfo"]))
        if found:
            return found[3]
    raise ValueError("no level file here holds the war room tables (level5, level85)")


def _fleet_info(S, files):
    return _war_table(S, files)["FleetInfo"]


# --------------------------------------------------------------------------- editing
def _line(value, what, limit, empty=False):
    text = str(value or "").replace("\r\n", "\n").strip().replace("\n", "<br>")
    if not text and not empty:
        raise ValueError("%s can't be empty" % what)
    if len(text) > limit or "|" in text:
        raise ValueError("%s can have at most %d characters and no | sign" % (what, limit))
    return text


def _ships(rows, known, what, limit, warn):
    usable = fleet_ships(known)
    if not isinstance(rows, list) or len(rows) > limit:
        raise ValueError("%s can have at most %d ships" % (what, limit))
    out = []
    for number, row in enumerate(rows, 1):
        ship = int(row["ship"])
        if ship not in usable:
            raise ValueError("%s ship %d: %s can't be in a starting fleet" % (what, number, known["ships"].get(ship, {}).get("name", "type %d" % ship)))
        loadout = fleets.default_loadout(ship, known)
        if row.get("squadrons") is not None and row.get("munitions") is not None:
            loadout = {"ship": ship, "squadrons": row["squadrons"], "munitions": row["munitions"]}
        checked, notes = fleets.check_ships([loadout], known, what)
        warn += [note for note in notes if "Cylon ship" not in note]
        name = _line(row.get("name") or "%s %d" % (usable[ship]["name"].title(), number), "%s ship %d name" % (what, number), 40)
        out.append({**checked[0], "name": name, "dlc": usable[ship]["dlc"], "points": usable[ship]["points"]})
    return out


def _commander(template, officer, S, what):
    """CommanderData. Without an officer: no name and no rank, like the Daidalos fleet at the start of the first campaign"""
    data = copy.deepcopy(template)
    data.update(Name="", PreventRename=False, XP=0, Rank=0, Specialisations=[], FleetSpecialisation=0, FleetSpecialisationRank=0,
                CommandPointSpecialisationRank=0)
    if officer:
        special = lt.number(officer.get("specialisation", 0), "int", 0, 100, what + " officer specialisation")
        if special not in sd.enum_names(S, S.typedef_index(SPECIALISATION)):
            raise ValueError("%s: there is no officer specialisation %d" % (what, special))
        # rank 1 with one fleet level is how the game's own first officers start; the XP is the player's to spend on promotions
        data.update(Name=_line(officer.get("name"), what + " officer name", 30), Rank=1, FleetSpecialisation=special, FleetSpecialisationRank=1,
                    XP=lt.number(officer.get("xp", 0), "int", 0, OFFICER_XP, what + " officer XP"))
    return data


def _formation(count, daidalos):
    """places for the ships in the deployment area, which is 600 wide and 600 deep. The widest hulls need 180 between them.
    The Daidalos stands at the back in the middle, so its escorts line up from the front."""
    lines = [270.0, 90.0, -90.0, -270.0] if daidalos else [90.0, -90.0, 270.0, -270.0]
    places = []
    for start in range(0, count, 4):
        n = min(4, count - start)
        places += [((i - (n - 1) / 2) * 180.0, 0.0, lines[start // 4]) for i in range(n)]
    return places


def _fleet(template, ship_template, spec, known, S, what, limits, places, warn, lead=None):
    room = limits["MaxShips"] - (1 if lead else 0)
    ships = _ships(spec.get("ships") or [], known, what, room, warn)
    if not ships and not lead:
        raise ValueError("%s needs at least one ship" % what)
    location = int(spec["location"])
    if location not in places or places[location]["hidden"] or location in START_LOCATIONS_EXCLUDED:
        raise ValueError("%s can't start at location %s" % (what, spec["location"]))
    points = sum(s["points"] for s in ships)
    if points > limits["StartingFleetPointCap"]:
        warn.append("%s has %d fleet points in ships; a new officer can lead %d" % (what, points, limits["StartingFleetPointCap"]))
    rows = [copy.deepcopy(lead)] if lead else []
    for ship, position in zip(ships, _formation(len(ships), bool(lead))):
        row = copy.deepcopy(ship_template)
        row.update(ShipType=ship["ship"], Name=ship["name"], ShipPosition=position, ShipId=0, ActiveMunitions=ship["munitions"],
                   ActiveSquadrons=ship["squadrons"], SquadronGroupNumbers=[0] * len(ship["squadrons"]), CrewVeterancyXP=0)
        rows.append(row)
    fleet = copy.deepcopy(template)
    fleet.update(FleetId=0, AnchorPointId=location, FleetShips=rows, Commander=_commander(template["Commander"], spec.get("officer"), S, what))
    return fleet, ships


def _steps(rows, rules, kind):
    """the story script, in the shape the game's own campaigns have"""
    wait = lambda event: ("WaitForEvent", _ints(0, event))
    follow = lambda ident: ("NextActionSet", _ints(0, ident))
    war_room = lambda music, picture, only_load=0: ("LoadWarroom", _ints(music, picture, only_load))
    show = lambda place: ("ChangeAnchorPoint", _ints(0, place, 1, 0, 0))
    flag = lambda number: ("ChangeCampaignFlags", _ints(0, number, 1, 0))
    flags = [KEEP_ARTICLES] + [n for key, (numbers, _label) in RULES.items() if rules[key] for n in numbers]
    steps = [("Intro", 0, [("PlayCinematicSequence", _ints(1) + _string("intro") + _ints(1)), war_room(0, 0),
                           ("WaitForWarroomReady", _ints(0)), follow(1)])]     # places on the map can't be shown before that
    for n, (scene, location, delay) in enumerate(rows, 1):
        first = [show(place) for place in STATIONS] + [flag(number) for number in flags] if n == 1 else []
        if location in SHOWABLE:
            first.append(show(location))
        last = n == len(rows)
        music = 1 + min(3, 4 * (n - 1) // len(rows))             # the war room music gets darker as the story goes on
        steps.append(("Mission%d" % n, n, [*first, ("AddStoryMission", _ints(0, 1) + _string(scene) + _ints(delay)), wait(0),
                                           war_room(music, 1, int(last)), *([] if last else [wait(1)]), follow(n + 1)]))
    steps.append(("End", len(rows) + 1, [("PlayCinematicSequence", _ints(0) + _string("outro") + _ints(0)), ("FinishCampaign", _ints(0, kind)),
                                         ("LoadMainMenu", _ints(0))]))
    return steps


def _start_fleets(S, files):
    """(the Daidalos fleet, the Cylon fleets) the game's first campaign starts with"""
    for data in mis._war_tables(S, files).values():
        found = lt.find(S, data, "InitialFleetSetup", lambda tree: bool(tree["colonialFleets"]))
        if found:
            return found[3]["colonialFleets"][0], found[3]["cylonFleets"]
    raise ValueError("no level file here holds the starting fleets (level5, level85)")


def save(S, files, spec):
    """create a campaign (spec type None) or replace one made here. Returns ({file: bytes}, campaign type, log)"""
    menus = _menus(S, files)
    if len(menus) != len(MENU_LEVELS):
        raise ValueError("campaigns need the game's complete BSG_Data folder (%s)" % " and ".join(MENU_LEVELS))
    kind = spec.get("type")
    own = [e["CampaignType"] for e in menus[0].campaigns if e["CampaignType"] >= FIRST_OWN]
    if kind is not None and kind not in own:
        raise ValueError("there is no campaign of your own with number %s" % kind)
    creating = kind is None
    if creating:
        kind = max(own, default=FIRST_OWN - 1) + 1
    warn, scripts = [], mis.script_names(files)
    title, description = _line(spec.get("title"), "the title", 60), _line(spec.get("description"), "the description", 1000)
    places = {row["id"]: row for row in mis.locations(S, scripts, files)}
    rows, seen = [], set()
    table = _war_table(S, files)
    info = {}
    for row in table["StoryMissionInfo"]:
        info.setdefault(row["EnvironmentName"], row)
    if not isinstance(spec.get("missions"), list) or not 1 <= len(spec["missions"]) <= MAX_MISSIONS:
        raise ValueError("a campaign has 1 to %d missions" % MAX_MISSIONS)
    for number, row in enumerate(spec["missions"], 1):
        scene = row["scene"]
        if scene not in info:
            raise ValueError("mission %d: there is no mission with the scene name %s" % (number, scene))
        reason = refusal(info[scene], places)
        if reason:
            raise ValueError("%s can't be in your campaign: %s" % (scene, reason))
        if scene in seen:
            raise ValueError("%s is in the campaign twice; the game offers a mission only once. Copy it to use it again." % scene)
        seen.add(scene)
        rows.append((scene, info[scene]["AnchorPointId"], lt.number(row.get("delay", 0), "int", 0, MAX_DELAY, "mission %d delay" % number)))
    rules = {key: bool((spec.get("rules") or {}).get(key, True)) for key in RULES}

    known = _catalogue(S, files)
    daidalos_fleet, cylons = _start_fleets(S, files)
    stock = menus[0].campaigns
    model = next(e for e in stock if e["CampaignType"] == 3)["CampaignStartingResources"][0]   # a row that brings its own fleets
    lead = next(s for s in daidalos_fleet["FleetShips"] if s["ShipId"] == DAIDALOS_SHIP_ID)
    plain_fleet = next(f for f in model["ColonialFleets"] if not any(s["ShipId"] for s in f["FleetShips"]))
    plain_ship = plain_fleet["FleetShips"][0]
    if not isinstance(spec.get("fleets") or [], list) or len(spec.get("fleets") or []) > MAX_FLEETS:
        raise ValueError("a campaign can start with at most %d fleets besides the Daidalos fleet" % MAX_FLEETS)
    first, ships = _fleet(daidalos_fleet, plain_ship, spec["daidalos"], known, S, "the Daidalos fleet", table["FleetInfo"], places, warn, lead)
    first["Name"] = "Daidalos"
    colonial = [first]
    for number, row in enumerate(spec.get("fleets") or [], 1):
        what = _line(row.get("name"), "fleet %d name" % number, 30)
        fleet, more = _fleet(plain_fleet, plain_ship, row, known, S, what, table["FleetInfo"], places, warn)
        fleet["Name"] = what
        colonial.append(fleet)
        ships += more
    enemies = copy.deepcopy(cylons) if rules["cylonFleets"] else []     # one that never moves would raid every mission at Marathon
    for n, fleet in enumerate(enemies, 1):                       # the names hold text placeholders that only the stock start fills in
        fleet["Name"] = "Cylon Fleet %d" % n
    start = {**copy.deepcopy(model), "DifficultyLevels": sorted(fleets.difficulty_names(S)), "OverrideInitialFleets": True, "ColonialFleets": colonial,
             "CylonFleets": enemies, "StartingTylium": lt.number(spec.get("tylium", 0), "int", 0, 10**6, "starting Tylium"),
             "StartingRP": lt.number(spec.get("rp", 0), "int", 0, 10**6, "starting RP"), "BlueprintShipsPurchased": [],
             "BlueprintSquadronsPurchased": [], "BlueprintMunitionsPurchased": [], "ImportantBlueprintShipsPurchased": []}

    dlc = fleets.dlc_names(S)
    needs = {s["dlc"] for s in ships if s["dlc"] >= 0}
    use = mis.campaign_use(scripts, files)
    for scene, _location, _delay in rows:
        own_dlc = [e["DLCRequired"] for e in stock if e["CampaignType"] in use.get(scene, []) and e["CampaignType"] < FIRST_OWN]
        if own_dlc and min(own_dlc) >= 0:
            needs.add(min(own_dlc))
    if needs:
        warn.append("players need this DLC: %s" % ", ".join(dlc.get(n, str(n)) for n in sorted(needs)))

    out, text = {}, _texts(files)
    old = next((e for e in stock if e["CampaignType"] == kind), None)
    ids, english = {}, _english(text)
    for key, field, value in (("title", "CampaignTitleID", title), ("description", "CampaignDescriptionID", description)):
        ids[field] = old[field] if old else text.table("default")["next_id"]
        if english.get(ids[field]) != value:
            languages = text.table("default")["languages"]
            data = text.update("default", text.revision, ids[field], old is None, dict.fromkeys(languages, value), "" if old else "own campaign " + key)
            out["resources.assets"] = data
            text = type(text)(data)

    for menu in menus:
        entry = copy.deepcopy(next(e for e in menu.campaigns if e["CampaignType"] == 0))
        entry.update(ids, name="Own%d" % kind, CampaignType=kind, DLCRequired=-1, HasTutorial=True, LastStoryMissionCompleted=0, CinematicInfo=[],
                     ImportInfo=[], StartingSaveFiles=[], DontUseStartingSaveFiles=True, CampaignStartingResources=[start])
        steps, index = _steps(rows, rules, kind), None
        existing = next((e for e in menu.campaigns if e["CampaignType"] == kind), None)
        if existing:
            entry["CampaignManager"] = existing["CampaignManager"]
            if lt._equal(entry, existing) and [(s["id"], s["actions"]) for s in menu.script(existing)] == [s[1:] for s in steps]:
                continue                                         # nothing to change in this file
            index = menu.campaigns.index(existing)
            menu.remove(existing)
        menu.add(entry, steps, index)
        out[menu.name] = menu.save()
    out.update(_blueprints(S, files, kind, True))
    log = ["%s campaign %d, %s: %d mission%s, %d starting fleet%s" % ("created" if creating else "saved", kind, title, len(rows), "s"[:len(rows) != 1],
                                                                     len(colonial), "s"[:len(colonial) != 1])]
    if not out:
        log = ["no change"]
    return out, kind, log + ["note: " + note for note in dict.fromkeys(warn)]


def _blueprints(S, files, kind, wanted):
    """add or remove the campaign's row in the research table. An empty row is enough: it takes over every row above it."""
    def change(tree):
        rows = tree["BlueprintInfo"]
        have = any(row["Campaign"] == kind for row in rows)
        if wanted and not have:
            rows.append({"Campaign": kind, "CapitalShipUnlocks": [], "MunitionUnlocks": [], "SquadronUnlocks": [], "BattlestarShipUnlocks": []})
        elif not wanted:
            tree["BlueprintInfo"] = [row for row in rows if row["Campaign"] != kind]
    return mis._table_edit(S, files, change)


def delete(S, files, kind):
    """remove a campaign made here. Its title stays in the text tables, where nothing uses it any more."""
    out = {}
    for menu in _menus(S, files):
        entry = next((e for e in menu.campaigns if e["CampaignType"] == kind and kind >= FIRST_OWN), None)
        if entry is None:
            raise ValueError("there is no campaign of your own with number %s" % kind)
        menu.remove(entry)
        out[menu.name] = menu.save()
    out.update(_blueprints(S, files, kind, False))
    return out, ["deleted campaign %d" % kind]
