"""Story missions: dialogue and objectives (the win and lose rules).

Both sit in the `Scenario` component of the mission's scene (docs/game/mission-story.md):

  * Conversations: each has a trigger (opening, a round, a new objective, victory, the mission's script) and lines, a
    line being a character, a text ID and the name of a voice recording.
  * MissionObjectives: a chain of objectives. Winning or losing one starts another, or ends the mission.
    Missions with `useLegacyObjectiveSystem` off run a script graph instead: mission_script.py.

The briefing before the battle is a conversation in WarRoomDataTables.StoryMissionInfo. The texts are rows of the
`dialogue` and `mission` tables in resources.assets. A text is never changed under another mission's feet: a new text
gets a row of its own, marked with the scene that owns it, and only that scene's later edits reuse the row.
"""
import copy
import json
import math
import struct

from deadlock_tools import level_tables as lt, localisation, mission_script, shipdb as sd

CHARACTERS = {0: "Helena Agathon", 1: "Clothos", 2: "Lucinda Cain", 3: "Sinon Quade", 4: "Sherman Cottle", 5: "Marcus Thoon", 6: "Samantha Agathon",
              7: "Clothos (not identified)", 8: "Wenutu", 9: "Prince Stefan", 10: "The Herald", 11: "Jubas Sarkis", 12: "Crew", 13: "Silas Nash",
              14: "Alex Singh", 15: "Eleanor Larsen", 16: "Lachesis", 17: "Atropos", 18: "Helena Agathon (digital)", 19: "Lucinda Cain (injured)"}
WHEN = {0: "opening", 1: "objective", 2: "round", 3: "enemy", 4: "victory", 5: "script"}       # ConversationTrigger.TriggerType
CAN_SET = ("opening", "round", "objective", "victory", "script")
KINDS = {0: "Destroy all enemies", 1: "Reach waypoints", 2: "Escort", 3: "Destroy one target", 4: "Defend", 5: "Destroy targets", 6: "Hold a zone",
         7: "Evacuate", 8: "Board a target", 9: "Special script", 10: "Destroy structures", 11: "Board the flagship", 12: "Secure satellites",
         13: "Jump out", 14: "Stay undetected", 15: "Intercept munitions", 16: "Destroy marked ships", 17: "Secure the network"}
NEW_KINDS = {"eliminate": 0, "waypoints": 1, "survive": 4, "destroy": 5}
NEW_LABELS = {"eliminate": "Destroy all enemies", "waypoints": "Reach waypoints", "survive": "Hold out for a number of rounds", "destroy": "Destroy certain ships"}
WIN, LOSE = "win", "lose"                # the mission ends
NOTHING = "nothing"                      # the objective ends and starts nothing: the game stores its own ID
TIME_LIMIT, HOLD = (0, 1, 3, 5, 7), (4, 6, 8, 11)            # what ExpireRounds means for a kind: fails after, or succeeds after
DEADLINE = (1, 6)                        # kinds that fail after FailRounds
SILENT_SECONDS = 2                       # DialogueWidget shows a line without a recording for exactly this long
READING = 15                             # characters a second
MAX_TEXT, MAX_LINES, MAX_CONVERSATIONS, MAX_OBJECTIVES, MAX_ROUNDS = 400, 30, 40, 30, 200
OWNER = "mission editor: %s"
# scripts next to Scenario or on a ship that name an objective or a conversation -> the last field that does
SCRIPT_LINKS = {"StoryMission8": "basestarTargettableObjectiveID", "StoryMission10": "evacuateObjectiveId", "StoryMission11": "boardVirgonObjectiveID",
                "StoryMission12": "defendGalacticaObjectiveID", "StoryMission14": "destroyAvalonObjectiveID", "QuorumMission5": "breakEmbargoConversationId",
                "EscortTechShipCustomObjective": "objectiveID", "DestroyArgosCustomObjective": "objectiveID", "ChangeShipFaction": "changeData"}


# --------------------------------------------------------------------------- the whole Scenario
class _Events:
    """UnityEvent, which the DLL does not describe: a list of calls (always empty here) and its own type name"""
    @staticmethod
    def is_event(schema, tag, idx):
        return tag == 1 and schema.m.s(schema.tr[idx - 1][1]) == "UnityEvent"


class _Reader(sd.Reader):
    def named(self, c, tag, idx):
        if _Events.is_event(self.s, tag, idx):
            if struct.unpack_from("<i", self.b, self.p)[0]:
                raise ValueError("an objective of this mission calls other objects, which is not supported")
            self.p += 4
            return "UnityEvent", self.string()
        return super().named(c, tag, idx)


class _Writer(lt.Writer):
    def _put_named(self, tag, idx, value):
        if _Events.is_event(self.s, tag, idx):
            raw = value[1].encode("utf-8")
            self.out += struct.pack("<ii", 0, len(raw)) + raw
            self._pad()
            return
        super()._put_named(tag, idx, value)


def _parse(S, body, typedef="Scenario", last="Conversations"):
    """(tree of the fields up to `last`, offset behind them)"""
    reader, tree = _Reader(S, body, lt.HEADER), {}
    for name, sig, context in S.fields(S.typedef_index(typedef), ()):
        saved, reader.ctx = reader.ctx, context
        tree[name], _ = reader.typ(sig, 1)
        reader.ctx = saved
        if name == last:
            return lt.plain(tree), reader.p
    raise ValueError("%s has no field %s" % (typedef, last))


def _pack(S, tree, last="Conversations"):
    writer = _Writer(S)
    for name, sig, context in S.fields(S.typedef_index("Scenario"), ()):
        saved, writer.ctx = writer.ctx, context
        writer.put(sig, 1, tree[name])
        writer.ctx = saved
        if name == last:
            return bytes(writer.out)


class Story:
    """the dialogue and objectives of one scene, with what the mission's scripts need of them"""

    def __init__(self, S, scene):
        self.S, self.scene = S, scene
        self.body = scene.body(scene.scenario)
        self.tree, self.end = _parse(S, self.body)
        if self.body[lt.HEADER:self.end] != _pack(S, self.tree):
            raise ValueError("this mission's dialogue and objectives can't be written back exactly")
        self.listed = bool(self.tree["useLegacyObjectiveSystem"])
        self.graph, self.script_ids, self.script_names = set(), set(), set()
        for pid in scene.objects:
            kind = scene.kind(pid)
            if kind == "FlowScript":
                self.graph |= _graph_conversations(scene.body(pid))
            elif kind in SCRIPT_LINKS:
                self._links(_parse(S, scene.body(pid), kind, SCRIPT_LINKS[kind])[0])

    def _links(self, tree):
        for key, value in tree.items():
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, dict):
                    self._links(item)
                elif type(item) is int and "objective" in key.lower() and "id" in key.lower():
                    self.script_ids.add(item)
                elif isinstance(item, str) and "conversation" in key.lower():
                    self.script_names.add(item.lower())

    def conversation_lock(self, index):
        """why this conversation has to stay as it is, or an empty string"""
        row = self.tree["Conversations"][index]
        if index in self.graph or self.listed and row["Trigger"]["TriggerType"] == 5 or row["ConversationId"].lower() in self.script_names:
            return "the mission's script plays it"
        return ""

    def objective_lock(self, number):
        return "the mission's script uses it" if number in self.script_ids else ""


def _graph_conversations(body):
    """positions of the conversations that a script graph starts"""
    at = body.find(b'{"')
    if at < 4:
        return set()
    graph, found = json.loads(body[at:at + struct.unpack_from("<i", body, at - 4)[0]].decode("utf-8")), set()
    for node in graph.get("nodes", []):
        if "StartConversationNode" in node.get("$type", ""):
            value = (node.get("_simplexNode") or {}).get("conversationIndex", 0)
            if type(value) is int:
                found.add(value)
    return found


# --------------------------------------------------------------------------- texts
class Texts:
    """rows of the text tables, with the changes of one edit collected so that resources.assets is rewritten once"""

    def __init__(self, files, scene):
        self.data = localisation.Localisation(files.read("resources.assets"))
        self.owner, self.tables, self.new, self.taken = OWNER % scene, {}, {}, set()

    def _table(self, table):
        if table not in self.tables:
            read = self.data.table(table)
            self.tables[table] = {row["id"]: row["translations"].get("en") or next(iter(row["translations"].values())) for row in read["rows"]}
        return self.tables[table]

    def get(self, table, key):
        return self._table(table).get(key, {}).get("text", "")

    def put(self, table, key, text, what):
        """the text ID for `text`: `key` when it says that already, `key` rewritten when it belongs to this mission, or a new one"""
        rows = self._table(table)
        if key in rows and rows[key]["text"] == text:
            self.taken.add((table, key))
            return key
        text = _text(text, what)
        if key not in rows or rows[key]["note"] != self.owner or (table, key) in self.taken:
            key = max(rows, default=0) + 1
        rows[key] = {"text": text, "note": self.owner}
        self.new.setdefault(table, {})[key] = text
        self.taken.add((table, key))
        return key

    def changed(self, table, keys):
        return any(key in self.new.get(table, {}) for key in keys)

    def save(self):
        return {"resources.assets": self.data.put_rows(self.new, self.owner)} if self.new else {}


def _text(value, what):
    value = " ".join(value.split()) if isinstance(value, str) else ""
    if not value or "|" in value or "\0" in value:
        raise ValueError("%s needs a text without the | character" % what)
    if len(value) > MAX_TEXT:
        raise ValueError("%s: at most %d characters" % (what, MAX_TEXT))
    return value


def _read_lines(rows, texts):
    out = []
    for row in rows:
        line = {"textId": row["TextId"], "character": row["Character"], "voice": row["VoiceAssetId"], "text": texts.get("dialogue", row["TextId"])}
        if out and not line["voice"] and line == out[-1]:
            continue                                             # repeated so that it stays on screen: see _write_lines
        out.append(line)
    return out


def _write_lines(rows, known, texts, what, hold=True):
    """DialogueLine records. A line without a recording is on screen for 2 seconds whatever its length, so a longer one is
    listed several times in a row (hold)."""
    if not rows or len(rows) > MAX_LINES:
        raise ValueError("%s needs 1 to %d lines" % (what, MAX_LINES))
    voices, sides, out = {row["VoiceAssetId"] for row in known}, {row["TextId"]: row["Alignment"] for row in known}, []
    for n, row in enumerate(rows, 1):
        label = "%s, line %d" % (what, n)
        text, who, voice = row.get("text"), row.get("character", 0), row.get("voice") or ""
        if who not in CHARACTERS or type(who) is not int:
            raise ValueError("%s: unknown character %s" % (label, who))
        if voice and voice not in voices:
            raise ValueError("%s: this mission has no recording called %s" % (label, voice))
        old = row.get("textId")
        if old is not None and old not in sides:
            raise ValueError("%s: text %s is not part of this mission" % (label, old))
        key = texts.put("dialogue", old, text, label)
        entry = {"Character": who, "TextId": key, "VoiceAssetId": voice, "Alignment": sides.get(old, 0)}
        out += [entry] * (max(1, math.ceil(len(texts.get("dialogue", key)) / (READING * SILENT_SECONDS))) if hold and not voice else 1)
    return [dict(entry) for entry in out]


# --------------------------------------------------------------------------- reading
def _link(value, number, ends):
    return ends if value == -1 else NOTHING if value == number else value


def _target_text(story, row, ships):
    info = row["TargetInfo"]
    if row["ObjectiveType"] in (3, 5):
        return ""
    if row["ObjectiveType"] == 4 or info["sceneGameObject"][1][1]:
        if info["targetType"] == 2:
            return ships.get(info["shipType"], "ship type %d" % info["shipType"])
        if info["targetType"] == 3:
            return {-1: "the Daidalos", -2: "Galactica"}.get(info["shipId"], "ship %d" % info["shipId"])
        if info["targetType"] == 0:
            return _object_name(story.scene, info["sceneGameObject"][1][1])
    return ""


def _object_name(scene, component):
    if component not in scene.objects:
        return "(missing)"
    return scene.name(struct.unpack_from("<q", scene.data, scene.objects[component][0] + 4)[0])


def _targets(row):
    """path IDs of the things a destroy objective is about"""
    if row["ObjectiveType"] == 3:
        return [row["TargetInfo"]["sceneGameObject"][1][1]] if row["TargetInfo"]["targetType"] == 0 else []
    return [pointer[1][1] for pointer in row["AssetList"]] if row["ObjectiveType"] == 5 else []


def _candidates(scene):
    """{ShipInfo component: name} of the enemies an objective can point at: those there from the start"""
    out = {}
    for ship, entry in zip(scene.ships, scene.tree["Enemies"]):
        if ship["type"] is not None and entry["RoundToSpawn"] == -1 and not entry["WaitForObjectiveEvent"]:
            out[ship["info"]] = ship["name"]
    return out


def _view(story, row, texts, ships):
    kind, number = row["ObjectiveType"], row["ObjectiveId"]
    return {"id": number, "kind": kind, "name": row["name"], "textId": row["DescriptionTextId"], "text": row["OverrideDescription"] or texts.get("mission", row["DescriptionTextId"]),
            "success": _link(row["OnSuccess"], number, WIN), "failure": _link(row["OnFailure"], number, LOSE),
            "with": row["ConcurrentObjective"] if row["ConcurrentObjective"] > 0 else None, "round": row["TriggerRound"] if row["TriggerRound"] > 0 else None,
            "rounds": row["ExpireRounds"], "deadline": row["FailRounds"], "shown": bool(row["DisplayObjective"]), "countdown": bool(row["ShowExpireCountdown"]),
            "firstLoss": bool(row["FailOnFirstDestroyed"]), "zone": row["CommandZoneSize"], "points": [[p[0], p[2]] for p in row["Waypoints"]],
            "targets": _targets(row), "about": _target_text(story, row, ships), "lock": story.objective_lock(number)}


def read(S, files, info, scene, ships=None):
    """{"conversations", "briefing", "objectives", ...} of a mission. info: its StoryMissionInfo entry"""
    story, texts = Story(S, scene), Texts(files, info["EnvironmentName"])
    listed = story.listed
    candidates = _candidates(scene) if listed else {}
    objectives = [_view(story, row, texts, ships or {}) for row in story.tree["MissionObjectives"]] if listed else None
    names = {pid: _object_name(scene, pid) for row in objectives or [] for pid in row["targets"]}
    briefing = (info["MissionBriefingDialogue"] or {}).get("Lines") or []
    return {"conversations": [{"index": n, "name": row["ConversationId"], "when": WHEN[row["Trigger"]["TriggerType"]], "value": row["Trigger"]["TriggerData"],
                               "now": bool(row["AlwayPlayImmediately"]), "cutscene": bool(row["CinematicSequence"][1][1]), "lock": story.conversation_lock(n),
                               "lines": _read_lines(row["Lines"], texts)} for n, row in enumerate(story.tree["Conversations"])],
            "script": None if listed else mission_script.read(scene, texts), "lastScripted": max(story.graph, default=-1), "briefing": _read_lines(briefing, texts), "objectives": objectives,
            "minRounds": story.tree["MinimumRounds"], "targets": [{"id": pid, "name": name, "enemy": pid in candidates} for pid, name in {**names, **candidates}.items()],
            "voices": sorted({line["VoiceAssetId"] for row in story.tree["Conversations"] for line in row["Lines"] if line["VoiceAssetId"]})}


def choices():
    """what the forms offer"""
    return {"characters": CHARACTERS, "kinds": KINDS, "newKinds": [{"id": key, "kind": kind, "label": NEW_LABELS[key]} for key, kind in NEW_KINDS.items()],
            "timeLimit": list(TIME_LIMIT), "hold": list(HOLD), "deadline": list(DEADLINE), "steps": mission_script.catalogue(), "people": dict(zip(mission_script.WHO, CHARACTERS.values())), "branches": mission_script.MAX_BRANCHES,
            "limits": {"text": MAX_TEXT, "lines": MAX_LINES, "conversations": MAX_CONVERSATIONS, "objectives": MAX_OBJECTIVES, "rounds": MAX_ROUNDS}}


# --------------------------------------------------------------------------- editing
def apply(S, files, info, scene, edits):
    """edits: any of "conversations", "objectives", "script" (each the whole new list), "minRounds" and "briefing" (lines).
    Returns (new scene bytes, new briefing lines or None, {other file: bytes}, log)"""
    story, texts, log = Story(S, scene), Texts(files, info["EnvironmentName"]), []
    tree, scripts = copy.deepcopy(story.tree), {}
    if edits.get("script") is not None:                          # first: it decides which conversations have to stay
        talks = len(tree["Conversations"] if edits.get("conversations") is None else edits["conversations"])
        scripts = mission_script.apply(scene, edits["script"], texts, talks, log)
        for body in scripts.values():
            story.graph = _graph_conversations(body)
    if edits.get("minRounds") is not None:
        if not story.listed:
            raise ValueError("this mission runs a script, which decides when it can be won")
        tree["MinimumRounds"] = lt.number(edits["minRounds"], "int", 0, MAX_ROUNDS, "earliest round to win")
        if tree["MinimumRounds"] != story.tree["MinimumRounds"]:
            log.append("earliest round to win: %d -> %d" % (story.tree["MinimumRounds"], tree["MinimumRounds"]))
    if edits.get("objectives") is not None:
        tree["MissionObjectives"] = _edit_objectives(story, edits["objectives"], texts, log)
    ids = {row["ObjectiveId"] for row in tree["MissionObjectives"]}
    if edits.get("conversations") is not None:
        tree["Conversations"] = _edit_conversations(story, edits["conversations"], texts, ids, log)
    if story.listed and ids != {row["ObjectiveId"] for row in story.tree["MissionObjectives"]}:
        for row in tree["Conversations"]:
            if row["Trigger"]["TriggerType"] == 1 and row["Trigger"]["TriggerData"] not in ids:
                raise ValueError("the conversation “%s” waits for objective %d, which is gone; give it another moment or remove it" % (
                    row["ConversationId"], row["Trigger"]["TriggerData"]))
    briefing = None
    if edits.get("briefing") is not None:
        old = (info["MissionBriefingDialogue"] or {}).get("Lines") or []
        if not old and edits["briefing"]:
            raise ValueError("this mission has no briefing to edit")
        if old:
            lines = _write_lines(edits["briefing"], old, texts, "the briefing", hold=False)
            if lines != old or texts.changed("dialogue", [line["TextId"] for line in lines]):
                briefing = lines
                log.append("changed the briefing")
    data, body = scene.data, story.body[:lt.HEADER] + _pack(S, tree) + story.body[story.end:]
    if body != story.body:
        data = sd.resize_object(data, scene.scenario, body)
    for pid, new in scripts.items():
        data = sd.resize_object(data, pid, new)
    if data != scene.data:
        after = type(scene)(S, scene.scripts, data)
        if Story(S, after).tree != lt.plain(_parse(S, body)[0]) or after.objects.keys() != scene.objects.keys() or any(
                pid != scene.scenario and after.body(pid) != scripts.get(pid, scene.body(pid)) for pid in scene.objects):
            raise ValueError("the edited mission did not read back; nothing was written")
    return data, briefing, texts.save(), log


def _edit_conversations(story, rows, texts, ids, log):
    old = story.tree["Conversations"]
    if len(rows) > MAX_CONVERSATIONS:
        raise ValueError("a mission can have at most %d conversations here" % MAX_CONVERSATIONS)
    kept = [row["index"] for row in rows if row.get("index") is not None]
    if any(type(n) is not int or not 0 <= n < len(old) for n in kept) or kept != sorted(set(kept)) or any(
            row.get("index") is not None for row in rows[len(kept):]):
        raise ValueError("existing conversations keep their order, and new ones come after them")
    for n, row in enumerate(old):
        if n not in kept:
            if story.conversation_lock(n):
                raise ValueError("the conversation “%s” can't be removed: %s" % (row["ConversationId"], story.conversation_lock(n)))
            if n <= max(story.graph, default=-1):
                raise ValueError("the conversation “%s” can't be removed: the mission's script counts the conversations after it" % row["ConversationId"])
            log.append("removed the conversation “%s”" % row["ConversationId"])
    known = [line for row in old for line in row["Lines"]]
    out, fresh, names = [], [], {row["ConversationId"].lower() for row in old}
    for row in rows:
        index = row.get("index")
        if index is None:
            name = _text(row.get("name") or "Added %s" % (row.get("when") or "conversation"), "the conversation name")
            name = next(n for n in (name, *("%s %d" % (name, k) for k in range(2, 100))) if n.lower() not in names)
            names.add(name.lower())
            entry = {"ConversationId": name, "Trigger": {"TriggerType": -1, "TriggerData": 0}, "AlwayPlayImmediately": False, "Lines": [],
                     "CameraSequenceName": "", "CinematicSequence": ("PPtr", (0, 0))}
        else:
            entry = copy.deepcopy(old[index])
        what = "the conversation “%s”" % entry["ConversationId"]
        trigger = _trigger(row, entry["Trigger"], story, ids, what)
        if trigger != entry["Trigger"]:
            if index is not None and story.conversation_lock(index):
                raise ValueError("%s keeps its moment: %s" % (what, story.conversation_lock(index)))
            entry["Trigger"] = trigger
            fresh.append((trigger["TriggerType"], trigger["TriggerData"], what))
        if row.get("now") is not None:
            entry["AlwayPlayImmediately"] = bool(row["now"])
        if "lines" in row or index is None:
            entry["Lines"] = _write_lines(row.get("lines") or [], known, texts, what)
        out.append(entry)
        if index is None:
            log.append("added %s" % what)
        elif entry != old[index] or texts.changed("dialogue", [line["TextId"] for line in entry["Lines"]]):
            log.append("changed %s" % what)
    for kind, value, what in fresh:
        same = [row for row in out if row["Trigger"]["TriggerType"] == kind and (kind in (0, 4) or row["Trigger"]["TriggerData"] == value)]
        if len(same) > 1 and kind != 5:
            raise ValueError("%s: the game plays only one conversation %s" % (what, {0: "at the opening", 4: "on victory", 2: "in round %d" % value}.get(
                kind, "for objective %d" % value)))
    return out


def _trigger(row, old, story, ids, what):
    when = row.get("when")
    if when is None and old["TriggerType"] in WHEN:
        return old
    value = row.get("value") or 0
    if WHEN.get(old["TriggerType"]) == when and (value == old["TriggerData"] or when in ("opening", "victory", "script")):
        return old
    offered = [name for name in CAN_SET if name != ("script" if story.listed else "objective")]
    if when not in offered and when != "objective":
        raise ValueError("%s: choose when it plays (%s)" % (what, ", ".join(offered)))
    if when == "round":
        value = lt.number(value, "int", 1, MAX_ROUNDS, "%s: round" % what)
    elif when == "objective":
        if not story.listed:
            raise ValueError("%s: this mission runs a script, so a conversation can't wait for an objective" % what)
        if value not in ids:
            raise ValueError("%s: there is no objective %s" % (what, value))
    else:
        value = 0
    return {"TriggerType": next(n for n, name in WHEN.items() if name == when), "TriggerData": value}


def _blank(S, number, kind):
    """a MissionObjective with the game's own defaults"""
    event = ("UnityEvent", "UnityEngine.Events.UnityEvent, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null")
    empty = ("PPtr", (0, 0))
    return {"name": "Added objective", "ObjectiveId": number, "ObjectiveType": kind, "TriggerRound": -1, "OnSuccess": -1, "OnFailure": -1, "ConcurrentObjective": 0,
            "ExpireRounds": 0, "FailRounds": 0, "Waypoints": [], "FlagshipOnly": False, "AllowSquadrons": False,
            "TargetInfo": {"targetType": 3 if kind == 4 else 0, "sceneGameObject": empty, "shipType": 0, "shipId": -1 if kind == 4 else 0, "propType": 0},
            "ShipIDList": [], "Props": [], "DescriptionTextId": 0, "OverrideDescription": "", "DisplayObjective": True, "ShowExpireCountdown": True,
            "ShowFailCountdown": False, "PlaySFXUponActivation": True, "CommandZoneSize": 0, "CommandZoneCentre": empty, "AssetList": [],
            "FailOnFirstDestroyed": False, "FailIfNoTargets": False, "StartingPoints": 20, "PointsPerSatellite": 1, "PointsPerTurn": 1, "PointsPerShip": 1,
            "Events": {"OnActivate": event, "OnSuccess": event, "OnFail": event}}


def _edit_objectives(story, rows, texts, log):
    if not story.listed:
        raise ValueError("this mission runs a script instead of an objective list, so its objectives can't be changed here")
    old, out, candidates = {row["ObjectiveId"]: row for row in story.tree["MissionObjectives"]}, [], _candidates(story.scene)
    numbers = [row.get("id") for row in rows]
    if len(rows) > MAX_OBJECTIVES:
        raise ValueError("a mission can have at most %d objectives here" % MAX_OBJECTIVES)
    if any(type(n) is not int or not 0 <= n < 1000 for n in numbers) or len(set(numbers)) != len(numbers):
        raise ValueError("every objective needs a number of its own, from 0 to 999")
    if 0 not in numbers:
        raise ValueError("a mission needs objective 0: it is the one that starts with the battle")
    for number, row in old.items():
        if number not in numbers:
            if story.objective_lock(number):
                raise ValueError("objective %d can't be removed: %s" % (number, story.objective_lock(number)))
            log.append("removed objective %d" % number)
    for row in rows:
        number = row["id"]
        what = "objective %d" % number
        if number in old:
            entry = copy.deepcopy(old[number])
            if row.get("kind") not in (None, entry["ObjectiveType"]):
                raise ValueError("%s: an objective can't change its kind; remove it and add another" % what)
        else:
            if row.get("kind") not in NEW_KINDS.values():
                raise ValueError("%s: a new objective can be %s" % (what, ", ".join(NEW_KINDS)))
            entry = _blank(story.S, number, row["kind"])
        _set_objective(entry, row, texts, candidates, set(numbers), what, number not in old)
        out.append(entry)
        if number not in old:
            log.append("added objective %d" % number)
        elif entry != old[number] or texts.changed("mission", [entry["DescriptionTextId"]]):
            log.append("changed objective %d" % number)
    stray = set(_check_objectives(out)) - set(_check_objectives(story.tree["MissionObjectives"]))
    log += ["note: nothing starts objective %d yet" % number for number in sorted(stray) if not story.objective_lock(number)]
    return out


def _set_objective(entry, row, texts, candidates, numbers, what, new):
    kind, number = entry["ObjectiveType"], entry["ObjectiveId"]
    count = lambda key, low=0: lt.number(row[key], "int", low, MAX_ROUNDS, "%s %s" % (what, key))
    if row.get("text") is not None and (new or row["text"] != (entry["OverrideDescription"] or texts.get("mission", entry["DescriptionTextId"]))):
        entry["DescriptionTextId"] = texts.put("mission", entry["DescriptionTextId"], row["text"], what)
        entry["OverrideDescription"] = ""
        if new:
            entry["name"] = row["text"][:60]
    elif new:
        raise ValueError("%s needs a text" % what)
    for key, field, ends in (("success", "OnSuccess", WIN), ("failure", "OnFailure", LOSE)):
        if key in row:
            value = row[key]
            entry[field] = -1 if value == ends else number if value == NOTHING else value
            if type(entry[field]) is not int or entry[field] != -1 and entry[field] not in numbers:
                raise ValueError("%s: on %s, start another objective, or choose %s or %s" % (what, key, ends, NOTHING))
    if "with" in row:
        value = row["with"] or 0
        if value and (value not in numbers or value == number):
            raise ValueError("%s: there is no other objective %s to start with it" % (what, value))
        if value or entry["ConcurrentObjective"] > 0:
            entry["ConcurrentObjective"] = value
    if "round" in row:
        value = count("round") if row["round"] else -1
        if value > 0 or entry["TriggerRound"] > 0:
            entry["TriggerRound"] = value
    if row.get("rounds") is not None and row["rounds"] != entry["ExpireRounds"]:
        if kind not in TIME_LIMIT + HOLD:
            raise ValueError("%s: this kind of objective has no number of rounds" % what)
        entry["ExpireRounds"] = count("rounds")
    if row.get("deadline") is not None and row["deadline"] != entry["FailRounds"]:
        if kind not in DEADLINE:
            raise ValueError("%s: this kind of objective has no deadline" % what)
        entry["FailRounds"] = count("deadline")
    for key, field in (("shown", "DisplayObjective"), ("countdown", "ShowExpireCountdown"), ("firstLoss", "FailOnFirstDestroyed")):
        if row.get(key) is not None:
            entry[field] = bool(row[key])
    if row.get("zone") is not None and row["zone"] != entry["CommandZoneSize"]:
        if kind != 6:
            raise ValueError("%s has no zone" % what)
        entry["CommandZoneSize"] = lt.number(row["zone"], "int", 50, 20000, "%s zone radius" % what)
    if row.get("points") is not None and row["points"] != [[p[0], p[2]] for p in entry["Waypoints"]]:
        if kind != 1 or not 1 <= len(row["points"]) <= 20 or any(len(p) != 2 for p in row["points"]):
            raise ValueError("%s needs 1 to 20 waypoints, each with X and Z" % what if kind == 1 else "%s has no waypoints" % what)
        x, z = ([lt.number(p[n], "float", -20000, 20000, "%s waypoint" % what) for p in row["points"]] for n in (0, 1))
        entry["Waypoints"] = [struct.unpack("<3f", struct.pack("<3f", a, 0, b)) for a, b in zip(x, z)]
    if row.get("targets") is not None and row["targets"] != _targets(entry):
        wanted = row["targets"]
        if kind not in (3, 5) or not wanted or kind == 3 and len(wanted) != 1 or len(set(wanted)) != len(wanted):
            raise ValueError("%s needs %s to destroy" % (what, "one ship" if kind == 3 else "at least one ship") if kind in (3, 5) else "%s has no targets" % what)
        if any(pid not in candidates and pid not in _targets(entry) for pid in wanted):
            raise ValueError("%s: a target has to be an enemy ship that is there from the start" % what)
        if kind == 5:
            entry["AssetList"] = [("PPtr", (0, pid)) for pid in wanted]
        entry["TargetInfo"].update(targetType=0, sceneGameObject=("PPtr", (0, wanted[0] if len(wanted) == 1 else 0)))
    if new and kind == 4 and not entry["ExpireRounds"]:
        raise ValueError("%s: say how many rounds the player has to hold out" % what)
    if new and kind == 1 and not entry["Waypoints"] or new and kind == 5 and not entry["AssetList"]:
        raise ValueError("%s needs %s" % (what, "waypoints" if kind == 1 else "ships to destroy"))


def _check_objectives(rows):
    """refuse a mission that can't be won; returns the objectives that nothing starts"""
    index = {row["ObjectiveId"]: row for row in rows}
    reached, todo = set(), [0, *(row["ObjectiveId"] for row in rows if row["TriggerRound"] > 0)]
    while todo:
        number = todo.pop()
        if number in reached or number not in index:
            continue
        reached.add(number)
        row = index[number]
        todo += [row["OnSuccess"], row["OnFailure"], *([row["ConcurrentObjective"]] if row["ConcurrentObjective"] > 0 else [])]
    if not any(index[n]["OnSuccess"] == -1 for n in reached):
        raise ValueError("no objective that can start wins the mission, so it could never be won")
    return sorted(index.keys() - reached)
