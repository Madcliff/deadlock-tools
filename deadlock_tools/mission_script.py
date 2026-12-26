"""Mission scripts: the FlowCanvas graph that runs the objectives of 34 of the 61 story missions.

A graph is JSON: steps (`nodes`) and the lines between their ports (`connections`). The scene holds it twice, in the
FlowScript asset and in the FlowScriptController that runs it, each with its own list of referenced scene objects. The game
runs the controller's copy; both are always written alike (docs/game/mission-scripts.md).

A step is a trigger (starts by itself), a wait (goes on when something has happened), an action, or flow (branches). An
output leads to one step only, so doing two things needs a "Do several things" step. KINDS describes every kind the game's
missions use; a field the editor does not offer is shown but can't be changed.
"""
import copy
import json
import re
import struct

from deadlock_tools import shipdb as sd

MAX_STEPS, MAX_BRANCHES, MAX_ROUNDS, TICKS = 300, 20, 200, 120
WRAPPER = "FlowCanvas.Nodes.SimplexNodeWrapper`1[[%s, Assembly-CSharp, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null]]"
FLOW_LINE = "FlowCanvas.BinderConnection"
VALUE_LINE = "FlowCanvas.BinderConnection`1[[System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089]]"
PHASES = [["PrePlanning", "just before the orders"], ["Planning", "while giving orders"], ["CommandExecution", "when the orders are carried out"]]
WHO = ["HelanaAgathon", "Clothos", "Cain", "SinonQuade", "ShermanCottle", "MarcusThoon", "SamantaAgathon", "ClothosUnidentified", "Wenutu", "PrinceStefan",
       "TheHerald", "JubasSarkis", "Crew", "SilasNash", "AlexSingh", "EleanorLarsen", "Lachesis", "Atropos", "HelenaDigital", "CainInjured"]
ASSETS = ("ShipInfo", "PropInfo", "DestructableAssetInfo")


def _f(key, label, kind, default=None, **more):
    return {"key": key, "label": label, "type": kind, "default": default, **more}


def _ship(key="ship", label="Ship"):
    return _f(key, label, "ship", 0)


def _asset(key, label="Ship or structure"):
    return _f(key, label, "asset", 0)


def _rounds(key, label, default=0, low=0):
    return _f(key, label, "int", default, min=low, max=MAX_ROUNDS)


_SLOT = _f("objectiveId", "Objective slot", "int", 0, min=0, max=99)
_WAIT, _FAIL = (["In"], ["Succeed"]), (["In"], ["Succeed", "Failed"])
_DO = ([" "], [" "])


def _kind(label, group, ports, fields=(), help="", add=True, **more):
    return {"label": label, "group": group, "ins": ports[0], "outs": ports[1], "fields": list(fields), "help": help, "add": add, **more}


# class name -> what the editor says about it. The defaults are the game's own: a field at its default is not stored.
KINDS = {
    "ScenarioStartingEventNode": _kind("Battle starts", "trigger", ([], ["Start"]), help="Every script has one. It runs once, at the start.", add=False),
    "RoundStartingEventNode": _kind("A round starts", "trigger", ([], ["Out"]), [
        _rounds("RoundNo", "Round"), _f("Phase", "When", "choice", "PrePlanning", options=PHASES[:2])], "Runs once, in that round. The first round is 0."),
    "BugFixNode": _kind("Repair for old saved games", "trigger", ([], ["Out"]), add=False),

    "EliminateAllObjectiveNode": _kind("Until all enemies are destroyed", "wait", _WAIT,
                                       help="Counts the enemies that are there. Ships that have not arrived yet and ships that can't be targeted don't count."),
    "DestroyAssetsObjectiveNode": _kind("Until these are destroyed", "wait", _WAIT, [_f("TargetList", "Targets", "assets", [])]),
    "DefendTargetNode": _kind("Defend", "wait", _FAIL, [_asset("target", "What to defend"), _rounds("rounds", "Rounds to hold", 0, -1)],
                              "Goes on when the rounds are over. -1 has no end: then only a loss leads on."),
    "DefaultObjectivesNode": _kind("Watch for defeat", "wait", (["In"], ["Important Ship Destroyed", "All Ships Destroyed"]),
                                   help="Leads on when the player loses an important ship, such as Galactica, or the whole fleet. Keep it running from the start."),
    "MonitorHPNode": _kind("Until the hull reaches a value", "wait", _WAIT, [
        _asset("Target"), _f("HullThreshold", "Hull points", "number", 100.0, min=0, max=100000), _f("succeedWhen", "When the hull is", "choice", "BelowHullThreshold", options=[
            ["BelowHullThreshold", "at or below it"], ["AboveHullThreshold", "at or above it"]])]),
    "WaitForTicksNode": _kind("For some time", "wait", (["In"], ["Out"]), [_f("TicksToWait", "Ticks", "int", 0, min=1, max=MAX_ROUNDS * TICKS)], "120 ticks are one round."),
    "WaitForBattlePhaseNode": _kind("Until a part of the round", "wait", _WAIT, [_f("phase", "Part of the round", "choice", "None", options=PHASES)],
                                    "Goes on at once when that part is running already. Jump orders only work while giving orders."),
    "WaitForSpawnNode": _kind("Until a ship has arrived", "wait", _WAIT, [_f("ship", "Ship", "object", 0)]),
    "WaitForShipFTLOutNode": _kind("Until a ship has jumped out", "wait", _FAIL, [_ship(), _f("failIfShipDestroyed", "Fails when the ship is destroyed", "bool", False)]),
    "BoardTargetObjectiveNode": _kind("Until the player boards it", "wait", _FAIL, [
        _asset("boardTarget", "What to board"), _rounds("lockDownTurns", "Rounds the raptors can't be ordered afterwards", 0, 0) | {"max": 999},
        _f("characterList", "Characters that go aboard", "people", []), _f("failIfTargetJumpsOut", "Fails when the target jumps out", "bool", False)],
        "Fails when the target is destroyed. Only targets that can be boarded work."),
    "RecallCharactersNode": _kind("Until the characters are picked up", "wait", _FAIL, [_asset("Station", "Where they are")]),
    "PatrolObjectiveNode": _kind("Until the waypoints are reached", "wait", _FAIL, [
        _f("WaypointPositions", "Waypoints", "places", []), _f("FlagshipOnly", "Only the flagship counts", "bool", False),
        _f("AllowCapitals", "Capital ships count", "bool", True), _f("AllowSquadrons", "Squadrons count", "bool", True)], "Uses waypoints the scene already has."),
    "AutoMiniJumpNode": _kind("Jump a ship to a place", "wait", (["In"], ["Jumped"]), [_ship("TargetShip"), _f("TargetLocation", "Place", "place", 0)],
                              "The ship jumps by itself when the next orders are carried out."),
    "WaitManyNode": _kind("Until all of these have happened", "wait", ([], ["Out"]), [_f("inputs", "Number of inputs", "int", 2, min=2, max=MAX_BRANCHES)],
                          "Lead one step to each input. It goes on once, after all of them.", insBy="inputs"),

    "DisplayObjectiveNode": _kind("Show an objective", "action", _DO, [
        _SLOT, _f("descriptionTextId", "Text", "text", 0, table="mission"), _f("ExtraArguments", "Values for {0}, {1}", "words", [])],
        "The slot is the number to remove or replace it by. It only shows a text; other steps decide what has to happen."),
    "RemoveObjectiveNode": _kind("Remove an objective", "action", _DO, [_SLOT]),
    "StartConversationNode": _kind("Play a conversation", "action", _DO, [
        _f("conversationIndex", "Conversation", "talk", 0), _f("startImmediately", "Play at once, not before the next turn", "bool", False)]),
    "SpawnShipNextRoundNode": _kind("Bring in a ship next round", "action", _DO, [_ship("Ship")],
                                    "For ships that wait for the script, or that would arrive later. Set that in the list of enemy ships."),
    "SucceedMissionNode": _kind("Win the mission", "action", _DO, help="Follow it with “Stop the script”, so that nothing else happens."),
    "FailMissionNode": _kind("Lose the mission", "action", _DO, [
        _f("reason", "Reason shown", "choice", "ObjectiveFailed", options=[["AllShipsDestroyed", "All ships destroyed"], ["ImportantShipDestroyed", "Important ship destroyed"],
                                                                            ["ObjectiveFailed", "The text of an objective"], ["CustomReason", "A text of its own"]]),
        _SLOT | {"default": -1, "min": -1, "only": ["reason", "ObjectiveFailed"]},
        _f("customDescriptionTextId", "Text", "text", -1, table="default", only=["reason", "CustomReason"])],
        "“Important ship destroyed” only works after “Watch for defeat”. Follow it with “Stop the script”."),
    "ChangeFactionNode": _kind("Change a ship's side", "action", _DO, [
        _ship(), _f("newFaction", "Faction", "choice", "Colonial", options=[["Colonial", "Colonial"], ["Cylon", "Cylon"], ["Neutral", "Neutral"], ["SagittaronSeparatist", "Sagittaron separatists"]]),
        _f("updateTeam", "Set the team too", "bool", False), _f("newTeam", "Team (0 is the player's)", "int", 0, min=0, max=3),
        _f("makeTargetable", "Can be targeted", "bool", True),
        _f("navigationChange", "Steering", "choice", "Unchanged", options=[["Unchanged", "Unchanged"], ["Disabled", "Off"], ["Enabled", "On"]])]),
    "SetIndentifiedStatusNode": _kind("Identify a ship", "action", _DO, [_ship(), _f("playIdentifiedSound", "Play the sound", "bool", False)]),
    "MakeTargetableHostileNode": _kind("Allow or stop targeting a ship", "action", _DO, [_ship(), _f("targetable", "Can be targeted", "bool", False)]),
    "MakeDestructableTargetableNode": _kind("Allow or stop targeting a structure", "action", _DO, [_asset("destructable"), _f("targetable", "Can be targeted", "bool", False)]),
    "MakeUnkillableNode": _kind("Keep alive", "action", _DO, [
        _asset("Target"), _f("MakeUnkillable", "Can't be destroyed", "bool", True), _f("MinimumHealth", "Lowest hull points", "number", 1.0, min=0, max=100000)]),
    "OverrideShipHullAndArmourNode": _kind("Set hull and armour", "action", _DO, [
        _asset("ship"), _f("hullPoints", "Hull points", "number", 0.0, min=0, max=100000), _f("overrideArmour", "Set the armour too", "bool", False),
        _f("armourPoints", "Armour of the 6 sides", "numbers", [0.0] * 6, count=6, min=0, max=100000)]),
    "GiveFTLCommandNode": _kind("Order a ship to jump out", "action", _DO, [_ship(), _rounds("MinRounds", "Rounds, at least"), _rounds("MaxRounds", "Rounds, at most")],
                                "Only works while giving orders, so put “Until a part of the round” before it."),
    "GiveTeamFTLCommandNode": _kind("Order a team to jump out", "action", _DO, [
        _f("TeamId", "Team (0 is the player's)", "int", 0, min=0, max=3), _rounds("MinRounds", "Rounds, at least"), _rounds("MaxRounds", "Rounds, at most"),
        _f("ShipIDsToExclude", "Ship IDs that stay", "raw", [])], "Only works while giving orders, so put “Until a part of the round” before it."),
    "SetWeaponFireModeNode": _kind("Set what a ship shoots at", "action", _DO, [
        _ship(), _f("newMode", "Weapons", "choice", "AutoFire", options=[["AutoFire", "Fire at will"], ["TargetedFire", "Fire at the target"], ["HoldFire", "Hold fire"]]),
        _asset("target", "Target") | {"only": ["newMode", "TargetedFire"]}]),
    "SupressFightersAndMunitionsNode": _kind("Stop missiles and squadrons", "action", _DO, [_ship(), _f("Suppress", "Stopped", "bool", True)], "For ships the computer controls."),
    "DestroyPropNode": _kind("Destroy at once", "action", _DO, [_asset("Target")]),
    "SetShipHiddenNode": _kind("Hide a ship on the map", "action", _DO, [_ship("Ship"), _f("Hidden", "Hidden", "bool", False)]),
    "SetShowStalkNode": _kind("Show or hide a ship's height line", "action", _DO, [_ship(), _f("showStalk", "Shown", "bool", False)]),
    "UpdateUIOverrideSettingsNode": _kind("Change a ship's labels", "action", _DO, [
        _asset("destructable"), _f("useFullDescription", "Full description", "bool", False),
        _f("battleWidgetSettingMode", "Label in battle", "choice", "Default", options=[["Default", "Normal"], ["ShowTitleOnly", "Only the name"]]),
        _f("shipInfoPanelMode", "Info panel", "choice", "Default", options=[["Default", "Normal"], ["DestructableOnly", "Only the hull"]])], "Only for ships that come with these settings.", add=False),
    "TemporaryMinijumpCommandNode": _kind("Allow a jump to a place", "action", _DO, [
        _f("Location", "Place", "place", 0), _f("HorizontalRange", "Range across", "number", 400.0, min=0, max=20000),
        _f("VerticalRange", "Range up and down", "number", 100.0, min=0, max=20000)]),

    "FlowCanvas.Nodes.Split": _kind("Do several things", "flow", (["In"], []), [_f("_portCount", "Number of branches", "int", 4, min=2, max=MAX_BRANCHES)],
                                    "Starts every branch at the same moment, in order.", outsBy="_portCount"),
    "FlowCanvas.Nodes.DoOnce": _kind("Only the first time", "flow", (["In", "Reset"], ["Out"]), help="Later arrivals stop here."),
    "SwitchBoolSavableNode": _kind("Yes or no", "flow", (["In", "Set True", "Set False"], ["True", "False"]),
                                   help="A switch that starts as no. A step that leads to “Set True” or “Set False” turns it; “In” goes on by its state."),
    "CounterNode": _kind("Count", "flow", (["In"], ["Out"]), help="Counts how often a step leads here. “Depending on a count” uses the number."),
    "FlowCanvas.Nodes.SwitchInt": _kind("Depending on a count", "flow", (["In"], ["Default"]), [
        _f("counter", "Count", "counter", None), _f("_portCount", "Number of outputs", "int", 4, min=2, max=MAX_BRANCHES)],
        "Leads to the output with the number of the count, or to “Default” when there is none.", outsBy="_portCount"),
    "FlowCanvas.Nodes.Finish": _kind("Stop the script", "flow", (["In"], []), help="Nothing in the script happens after this."),

    # one mission's own machinery: it can be moved, connected and removed, but not changed or added
    "FlowCanvas.Nodes.ReflectedMethodNodeWrapper": _kind("Show or hide a scene object", "action", _DO, add=False, fields=[_f("_inputPortValues", "Object and state", "raw")]),
    "LaunchSquadronNode": _kind("Launch a squadron", "wait", _WAIT, add=False, fields=[_f(k, k, "raw") for k in ("squadronType", "alternateLaunchPointType", "motherhipID", "squadronID", "TicksToCallSucceed")]),
    "FindFrequencyObjectiveNode": _kind("Until the frequency is found", "wait", _FAIL, add=False, fields=[_f("ShipID", "Ship ID", "raw"), _f("TargetPosition", "Place", "place", 0), _f("maxDistance", "Distance", "raw")]),
    "RelayOrdersObjectiveNode": _kind("Until the ships have their orders", "wait", _FAIL, add=False, fields=[_f("shipIDList", "Ship IDs", "raw"), _f("PreventRetreatUI", "Hide the jump label", "raw")]),
    "InterceptMunitionsObjectiveNode": _kind("Intercept munitions", "wait", _FAIL, add=False, fields=[
        _asset("Target"), _f("MunitionTypeList", "Munitions", "raw"), _f("TargetOffset", "Offset", "raw"), _f("lineMaterial", "Line", "other", 0)]),
    "EvacuateDaidalosObjectiveNode": _kind("Evacuate the Daidalos", "wait", _WAIT, add=False, fields=[_f(k, k, "raw") for k in ("ObjectiveId", "EvacueeInfo", "StartingEvacuees", "TicksPerEvacuee")]),
    "SetEngineVisibilityNode": _kind("Show or hide engine glow", "action", _DO, add=False, fields=[
        _f("engines", "Engines", "other", 0), _f("visible", "Visible", "bool", False), _f("overrideVisibility", "Force it", "bool", False)]),
    "SetShipMaterialColorNode": _kind("Colour a ship", "action", _DO, add=False, fields=[_f("materialInfo", "Ship", "other", 0), _f("Name", "Property", "raw"), _f("Value", "Colour", "raw")]),
    "GenerateShipDecalsNode": _kind("Draw battle damage", "action", _DO, add=False, fields=[_f("decals", "Damage", "other", 0), _f("attachmentPoints", "Points", "other", 0)]),
}
_PLAIN = {"RoundStartingEventNode", *(k for k, v in KINDS.items() if v["group"] in ("trigger", "wait", "flow"))}     # the rest sit in a wrapper
_ONE, _MANY = ("ship", "asset", "object", "place", "other"), ("assets", "places")
_READ_ONLY = ("raw", "other")
_SILENT_INPUTS = ("Set True", "Set False", "Reset")
# waits that can go on in the moment they are reached, so that a circle through them would never end
_AT_ONCE = {"WaitForBattlePhaseNode", "MonitorHPNode"}


def catalogue():
    return KINDS


def _class(node):
    found = re.search(r"\[\[([^,]+),", node["$type"])
    return found.group(1) if found else node["$type"]


def _store(node, kind):
    """the dict that holds a step's fields"""
    return node.setdefault("_simplexNode", {}) if "SimplexNodeWrapper" in node["$type"] else node


def ports(kind, values):
    """(inputs, outputs) of a step"""
    info = KINDS.get(kind)
    if info is None:
        return [], []
    count = lambda key: [str(n) for n in range(values[info[key]])] if key in info else []
    return count("insBy") + info["ins"], count("outsBy") + info["outs"]


class Script:
    """the graph of one scene, with the objects it refers to"""

    def __init__(self, scene):
        self.scene = scene
        owners = [pid for pid in scene.objects if scene.kind(pid) in ("FlowScript", "FlowScriptController")]
        self.copies = [(pid, *_graph_at(scene.body(pid))) for pid in owners]
        if len(self.copies) != 2 or len({(text, tuple(refs)) for _pid, _at, _end, text, refs in self.copies}) != 1:
            raise ValueError("this mission's script is not stored the way the game's own are")
        self.text, self.refs = self.copies[0][3], self.copies[0][4]
        self.graph = json.loads(self.text)
        if _dump(self.graph) != self.text:
            raise ValueError("this mission's script can't be written back exactly")

    def object_name(self, pointer):
        file, pid = pointer
        if file or pid not in self.scene.objects:
            return "" if not pid else "(in another file)" if file else "(missing)"
        body = self.scene.body(pid)
        return self.scene.name(pid if self.scene.kind(pid) == 1 else struct.unpack_from("<q", body, 4)[0])

    def objects(self):
        """{type of field: [{"id", "name"}]} that a step can point at"""
        scene, out = self.scene, {key: {} for key in ("ship", "asset", "object", "place")}
        for pid in scene.objects:
            if scene.kind(pid) in ASSETS:
                name = self.object_name((0, pid))
                out["asset"][pid] = name
                if scene.kind(pid) == "ShipInfo":
                    out["ship"][pid] = name
                    out["object"][struct.unpack_from("<q", scene.body(pid), 4)[0]] = name
        for file, pid in self.refs:
            if not file and pid in scene.objects and scene.kind(pid) in (1, 4):
                out["object" if scene.kind(pid) == 1 else "place"][pid] = self.object_name((0, pid))
        return {key: _unique(rows) for key, rows in out.items()}


def _unique(rows):
    names, seen = list(rows.values()), {}
    out = []
    for pid, name in sorted(rows.items(), key=lambda row: (row[1].lower(), row[0])):
        seen[name] = seen.get(name, 0) + 1
        out.append({"id": pid, "name": "%s (%d)" % (name, seen[name]) if names.count(name) > 1 else name})
    return out


def _dump(graph):
    return json.dumps(graph, separators=(",", ":"), ensure_ascii=False)


def _graph_at(body):
    """(offset of the string, offset behind the object list, JSON, [(file, path id)])"""
    at = body.find(b'{"') - 4
    if at < 0:
        raise ValueError("this mission's script is empty")
    length = struct.unpack_from("<i", body, at)[0]
    p = (at + 4 + length + 3) & ~3
    count = struct.unpack_from("<i", body, p)[0]
    refs = [struct.unpack_from("<iq", body, p + 4 + 12 * n) for n in range(count)]
    return at, p + 4 + 12 * count, body[at + 4:at + 4 + length].decode("utf-8"), refs


def of(scene):
    """the Script of a scene, or None when the mission has an objective list"""
    return Script(scene) if any(scene.kind(pid) == "FlowScript" for pid in scene.objects) else None


# --------------------------------------------------------------------------- reading
def _lines(graph):
    """[(connection, source position, target position)]"""
    place = {node["$id"]: n for n, node in enumerate(graph["nodes"]) if "$id" in node}
    return [(line, place[line["_sourceNode"]["$ref"]], place[line["_targetNode"]["$ref"]]) for line in graph["connections"]]


def _values(script, node, kind, texts):
    out, store = {}, node.get("_simplexNode", node) if "SimplexNodeWrapper" in node["$type"] else node
    target = lambda n: script.refs[n][1] if 0 < n < len(script.refs) else 0
    for field in KINDS.get(kind, {"fields": []})["fields"]:
        value = store.get(field["key"], copy.copy(field["default"]))
        if field["type"] in _ONE:
            value = target(value or 0)
        elif field["type"] in _MANY:
            value = [target(n) for n in value]
        elif field["type"] == "text":
            value = texts.get(field["table"], value) if texts else ""
        out[field["key"]] = value
    return out


def steps(script, texts=None):
    """every step as the editor shows it: {"key", "kind", "values", "note", "x", "y", "outs": {output: [key, input]}}"""
    rows = []
    for n, node in enumerate(script.graph["nodes"]):
        kind, spot = _class(node), node.get("_position", {})
        rows.append({"key": str(n + 1), "kind": kind, "values": _values(script, node, kind, texts), "note": node.get("_comment", ""),
                     "x": round(spot.get("x", 0)), "y": round(spot.get("y", 0)), "outs": {}})
    for line, source, target in _lines(script.graph):
        if line["$type"] == FLOW_LINE:
            rows[source]["outs"][line["_sourcePortName"]] = [rows[target]["key"], line["_targetPortName"]]
        elif rows[target]["kind"] == "FlowCanvas.Nodes.SwitchInt":
            rows[target]["values"]["counter"] = rows[source]["key"]
    return rows


def read(scene, texts):
    """what the Script card shows, or None"""
    script = of(scene)
    if script is None:
        return None
    others = {pid: script.object_name((file, pid)) for file, pid in script.refs if pid}
    return {"steps": steps(script, texts), "objects": script.objects(), "names": others,
            "groups": [{"name": group.get("name", ""), "x": round(area.get("xMin", 0)), "y": round(area.get("yMin", 0)),
                        "width": round(area.get("xMax", 0) - area.get("xMin", 0)), "height": round(area.get("yMax", 0) - area.get("yMin", 0))}
                       for group in script.graph.get("canvasGroups") or [] for area in [group.get("rect", {})]]}


# --------------------------------------------------------------------------- editing
def _number(value, field, what, whole):
    low, high = field["min"], field["max"]
    if type(value) not in (int, float) or value != value or whole and value != int(value) or not low <= value <= high:
        raise ValueError("%s: %s needs a %snumber from %s to %s" % (what, field["label"], "whole " if whole else "", low, high))
    return int(value) if whole else float(value)


def _check_value(field, value, what, allowed, talks):
    """`value` as the graph stores it, but with path ids for objects"""
    kind, bad = field["type"], ValueError("%s: %s can't be %r" % (what, field["label"], value))
    if kind in ("int", "number"):
        return _number(value, field, what, kind == "int")
    if kind == "bool":
        if type(value) is not bool:
            raise bad
    elif kind == "choice":
        if value not in [option[0] for option in field["options"]]:
            raise ValueError("%s: choose %s: %s" % (what, field["label"], ", ".join(option[0] for option in field["options"])))
    elif kind == "talk":
        if type(value) is not int or not 0 <= value < talks:
            raise ValueError("%s: this mission has no conversation %s" % (what, value + 1 if type(value) is int else value))
    elif kind in _ONE:
        if value and value not in allowed[kind]:
            raise ValueError("%s: %s is not something this step can use" % (what, value))
        value = value or 0
    elif kind in _MANY:
        if not isinstance(value, list) or len(set(value)) != len(value) or any(pid not in allowed[kind[:-1]] for pid in value):
            raise bad
    elif kind == "words":
        if not isinstance(value, list) or len(value) > 10 or any(not isinstance(v, str) or len(v) > 100 for v in value):
            raise bad
    elif kind == "people":
        if not isinstance(value, list) or len(value) > 10 or any(v not in WHO for v in value):
            raise ValueError("%s: characters are %s" % (what, ", ".join(WHO)))
    elif kind == "numbers":
        if not isinstance(value, list) or len(value) != field["count"]:
            raise ValueError("%s: %s needs %d numbers" % (what, field["label"], field["count"]))
        value = [_number(v, field, what, False) for v in value]
    return value


def _needed(kind, values, what):
    """a step without its ship, or a text without its values, stops the game's script with an error"""
    for field in KINDS[kind]["fields"]:
        if "only" in field and values[field["only"][0]] != field["only"][1]:
            continue
        value = values[field["key"]]
        if field["type"] in _ONE + _MANY + ("text",) and field["type"] != "other" and not value:
            raise ValueError("%s: choose %s" % (what, field["label"].lower()) if field["type"] != "text" else "%s needs a text" % what)
        if field["type"] == "choice" and value == "None":
            raise ValueError("%s: choose %s" % (what, field["label"].lower()))
        if field["type"] == "counter" and not value:
            raise ValueError("%s needs a “Count” step to look at" % what)
    if values.get("MinRounds", 0) > values.get("MaxRounds", 0):
        raise ValueError("%s: the least number of rounds is above the most" % what)
    if kind == "WaitForTicksNode" and values["TicksToWait"] < 1:
        raise ValueError("%s: wait at least 1 tick" % what)
    if kind == "DisplayObjectiveNode":
        text, count = values["descriptionTextId"], len(values["ExtraArguments"])
        holes = re.findall(r"\{(\d+)\}", text)
        if re.search(r"[{}]", re.sub(r"\{\d+\}", "", text)) or any(int(n) >= count for n in holes):
            raise ValueError("%s: the text has {0}, {1} or a bracket without a value for it" % what)


def _same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def _ids(value):
    if isinstance(value, dict):
        return max([int(value.get("$id", 0))] + [_ids(v) for v in value.values()] + [0])
    return max((_ids(v) for v in value), default=0) if isinstance(value, list) else 0


def apply(scene, rows, texts, talks, log):
    """rows: the whole new list of steps, as steps() gives them; a new one has a key of its own and "kind".
    talks: number of conversations after this edit. Returns {path id: new body}, empty when nothing changed"""
    script = of(scene)
    if script is None:
        raise ValueError("this mission has an objective list instead of a script")
    before = steps(script, texts)
    old, graph = {row["key"]: (n, row) for n, row in enumerate(before)}, copy.deepcopy(script.graph)
    keys = [row.get("key") for row in rows]
    if any(not isinstance(key, str) or not key for key in keys) or len(set(keys)) != len(keys):
        raise ValueError("every step needs a key of its own")
    if len(rows) > max(MAX_STEPS, len(before)):
        raise ValueError("a script can have at most %d steps here" % MAX_STEPS)
    kept = [key for key in keys if key in old]
    if kept != sorted(kept, key=lambda key: old[key][0]) or keys[:len(kept)] != kept:
        raise ValueError("existing steps keep their order, and new ones come after them")
    if any(row["kind"] == "ScenarioStartingEventNode" and row["key"] not in keys for row in before):
        raise ValueError("the step “Battle starts” has to stay: the script begins there")
    objects = script.objects()
    allowed = {key: {row["id"] for row in entries} for key, entries in objects.items()}
    refs, after, nodes = list(script.refs), [], []

    def reference(pid):
        if not pid:
            return 0
        if not refs:
            refs.append((0, 0))                                  # the game keeps position 0 for "nothing"
        if (0, pid) not in refs[1:]:
            refs.append((0, pid))
        return refs.index((0, pid), 1)

    # texts of the steps that stay as they are first, so that a changed one can't take the row of another
    order = sorted(rows, key=lambda row: not (row["key"] in old and _same({**old[row["key"]][1]["values"], **(row.get("values") or {})}, old[row["key"]][1]["values"])))
    text_ids = {}
    for row in order:
        kind = old[row["key"]][1]["kind"] if row["key"] in old else row.get("kind")
        for field in KINDS.get(kind, {"fields": []})["fields"]:
            if field["type"] == "text":
                node = graph["nodes"][old[row["key"]][0]] if row["key"] in old else None
                now = _store(node, kind).get(field["key"], field["default"]) if node else None
                current = old[row["key"]][1]["values"] if node else {}
                values = {**{f["key"]: f["default"] for f in KINDS[kind]["fields"]}, **current, **(row.get("values") or {})}
                wanted = values[field["key"]]
                if node and wanted == current[field["key"]]:
                    text_ids[row["key"]] = now
                    texts.taken.add((field["table"], now))
                elif "only" in field and values[field["only"][0]] != field["only"][1]:
                    text_ids[row["key"]] = field["default"] if now is None else now
                else:
                    text_ids[row["key"]] = texts.put(field["table"], now, wanted, "step “%s”" % KINDS[kind]["label"])

    for number, row in enumerate(rows, 1):
        key, fresh = row["key"], row["key"] not in old
        kind = row.get("kind") if fresh else old[key][1]["kind"]
        info = KINDS.get(kind)
        if fresh and (info is None or not info["add"]):
            raise ValueError("a step of kind %s can't be added" % kind)
        what = "step %s (%s)" % (key if not fresh else number, info["label"] if info else kind)
        if fresh:
            node = {"_position": {}, "$type": kind if kind in _PLAIN else WRAPPER % kind}
            if kind not in _PLAIN:
                node = {"_simplexNode": {}, **node}
            values = {field["key"]: copy.copy(field["default"]) for field in info["fields"]}
        else:
            if row.get("kind") not in (None, kind):
                raise ValueError("%s: a step can't change its kind; remove it and add another" % what)
            node, values = graph["nodes"][old[key][0]], dict(old[key][1]["values"])
        given, changed = row.get("values") or {}, False
        if set(given) - set(values):
            raise ValueError("%s has no %s" % (what, ", ".join(sorted(set(given) - set(values)))))
        store = None if info is None else _store(node, kind) if given or fresh else node
        for field in info["fields"] if info else ():
            name = field["key"]
            if name not in given or not fresh and _same(given[name], values[name]):
                continue
            if field["type"] in _READ_ONLY:
                raise ValueError("%s: %s can't be changed here" % (what, field["label"]))
            changed = True
            if field["type"] in ("text", "counter"):
                values[name] = given[name]
                if field["type"] == "text":
                    _put(store, field, text_ids[key])
                continue
            values[name] = value = _check_value(field, given[name], what, allowed, talks)
            if field["type"] in _ONE:
                value = reference(value)
            elif field["type"] in _MANY:
                value = [reference(pid) for pid in value]
            _put(store, field, value)
        for field in info["fields"] if fresh else ():
            if isinstance(field["default"], list):
                store.setdefault(field["key"], copy.copy(field["default"]))
        if info and (changed or fresh):
            _needed(kind, values, what)
        if "talk" in [field["type"] for field in (info or {"fields": []})["fields"]] and values["conversationIndex"] >= talks:
            raise ValueError("%s plays a conversation that is gone" % what)
        note = " ".join(str(row.get("note", node.get("_comment", ""))).split())[:200] if row.get("note", node.get("_comment", "")) != node.get("_comment", "") else node.get("_comment", "")
        if note != node.get("_comment", ""):
            node["_comment"], changed = note, True
        spot = node.setdefault("_position", {})
        for axis in "xy":
            place = row.get(axis)
            if place is None and fresh:
                place = 0
            if place is not None and place != round(spot.get(axis, 0)):
                spot[axis] = _number(place, {"label": "position", "min": -100000, "max": 100000}, what, False)
        ins, outs = ports(kind, values)
        lead = dict(old[key][1]["outs"]) if not fresh else {}
        lead = {port: to for port, to in (row["outs"] if row.get("outs") is not None else lead).items() if to}
        after.append({"key": key, "kind": kind, "values": values, "outs": lead, "ins": ins, "ports": outs, "what": what, "fresh": fresh, "changed": changed})
        nodes.append(node)

    _check_lines(after, old)
    _connect(graph, nodes, after, old)
    graph["nodes"] = nodes
    if not _same(graph, script.graph):
        _check_script(after, before, log)
        gone = [row for key, (_n, row) in old.items() if key not in keys]
        log += ["removed script step %s (%s)" % (row["key"], KINDS[row["kind"]]["label"] if row["kind"] in KINDS else row["kind"]) for row in gone]
        for row in after:
            if row["fresh"]:
                log.append("added script %s" % row["what"])
            elif row["changed"] or row["outs"] != {port: to for port, to in old[row["key"]][1]["outs"].items()}:
                log.append("changed script %s" % row["what"])
        if len(log) == 0 or all(line.startswith("note:") for line in log):
            log.append("moved script steps")
    # objects that no step uses any more are let go, so that such a ship can be removed from the mission
    for n in _used(script.graph) - _used(graph):
        refs[n] = (0, 0)
    text = _dump(graph)
    if text == script.text and refs == script.refs:
        return {}
    out = {}
    for pid, at, end, _text, _refs in script.copies:
        body, raw = scene.body(pid), text.encode("utf-8")
        out[pid] = (body[:at] + struct.pack("<i", len(raw)) + raw + b"\0" * (-len(raw) % 4) + struct.pack("<i", len(refs))
                    + b"".join(struct.pack("<iq", *ref) for ref in refs) + body[end:])
        if _graph_at(out[pid])[2:] != (text, refs):
            raise ValueError("the edited script did not read back; nothing was written")
    return out


def _put(store, field, value):
    """the game leaves a field out when it has its default. Not lists: one that is left out is null, which some steps can't take"""
    if value == field["default"] and not isinstance(value, list) and field["key"] not in ("_portCount", "inputs"):
        store.pop(field["key"], None)
    else:
        store[field["key"]] = value


def _used(graph):
    """positions in the object list that the steps use"""
    found = set()
    for node in graph["nodes"]:
        store = node.get("_simplexNode", node) if "SimplexNodeWrapper" in node["$type"] else node
        for field in KINDS.get(_class(node), {"fields": []})["fields"]:
            value = store.get(field["key"])
            if field["type"] in _ONE and value:
                found.add(value)
            elif field["type"] in _MANY and value:
                found |= set(value)
        for value in (node.get("_inputPortValues") or {}).values():
            if isinstance(value, dict) and str(value.get("$type", "")).startswith("UnityEngine.") and type(value.get("$content")) is int:
                found.add(value["$content"])
    return found - {0}


def _check_lines(after, old):
    steps_by_key = {row["key"]: row for row in after}
    for row in after:
        for port, to in row["outs"].items():
            if not row["fresh"] and old[row["key"]][1]["outs"].get(port) == to and to[0] in steps_by_key and not steps_by_key[to[0]]["changed"] and not row["changed"]:
                continue
            if port not in row["ports"]:
                raise ValueError("%s has no output “%s”; it has %s" % (row["what"], port, ", ".join("“%s”" % p for p in row["ports"]) or "none"))
            target = steps_by_key.get(to[0])
            if target is None:
                raise ValueError("%s leads to step %s, which is gone" % (row["what"], to[0]))
            if to[1] not in target["ins"]:
                raise ValueError("%s: %s has no input “%s”" % (row["what"], target["what"], to[1]))
        count = row["values"].get("counter")
        if count and steps_by_key.get(count, {}).get("kind") != "CounterNode":
            raise ValueError("%s needs a “Count” step to look at" % row["what"])


def _connect(graph, nodes, after, old):
    """the list of connections: the ones that stay as they are, then the new ones"""
    place = {row["key"]: n for n, row in enumerate(after)}
    wanted = {(row["key"], port): tuple(to) for row in after for port, to in row["outs"].items()}
    counts = {row["key"]: row["values"]["counter"] for row in after if row["values"].get("counter")}
    keys, kept, top = {n: key for key, (n, _row) in old.items()}, [], _ids(graph)
    for line, source, target in _lines(graph):
        source, target = keys[source], keys[target]
        if line["$type"] == FLOW_LINE:
            if wanted.get((source, line["_sourcePortName"])) == (target, line["_targetPortName"]):
                kept.append(line)
                del wanted[source, line["_sourcePortName"]]
        elif counts.get(target) == source:
            kept.append(line)
            del counts[target]

    def ident(key):
        nonlocal top
        node = nodes[place[key]]
        if "$id" not in node:
            top += 1
            node["$id"] = str(top)
        return {"$ref": node["$id"]}
    for source, port, target, into, kind in [(s, p, t, i, FLOW_LINE) for (s, p), (t, i) in wanted.items()] + [(s, "Value", t, "Index", VALUE_LINE) for t, s in counts.items()]:
        kept.append({"_sourcePortName": port, "_targetPortName": into, "_sourceNode": ident(source), "_targetNode": ident(target), "$type": kind})
    graph["connections"] = kept


def _reached(rows):
    index = {row["key"]: row for row in rows}
    found, todo = set(), [row["key"] for row in rows if KINDS.get(row["kind"], {"group": ""})["group"] == "trigger"]
    while todo:
        key = todo.pop()
        if key not in found and key in index:
            found.add(key)
            todo += [to[0] for to in index[key]["outs"].values()]
    return found


def _circle(rows):
    """a step that leads back to itself without any waiting, or None: the game would never get out of it"""
    at_once = {row["key"]: [to[0] for to in row["outs"].values() if to[1] not in _SILENT_INPUTS] for row in rows
               if KINDS.get(row["kind"], {"group": ""})["group"] in ("action", "flow") and row["kind"] != "FlowCanvas.Nodes.DoOnce" or row["kind"] in _AT_ONCE}
    state = {}
    for start in at_once:
        stack = [(start, iter(at_once[start]))] if start not in state else []
        state.setdefault(start, 1)
        while stack:
            key, targets = stack[-1]
            target = next(targets, None)
            if target is None:
                state[key] = 2
                stack.pop()
            elif target in at_once and state.get(target) == 1:
                return target
            elif target in at_once and target not in state:
                state[target] = 1
                stack.append((target, iter(at_once[target])))
    return None


def _check_script(after, before, log):
    """refuse a script that can't be won or never ends; notes for what is only odd"""
    index, reached = {row["key"]: row for row in after}, _reached(after)
    if not any(index[key]["kind"] == "SucceedMissionNode" for key in reached):
        raise ValueError("no step that can be reached wins the mission, so it could never be won")
    circle = _circle(after)
    if circle:
        raise ValueError("%s leads back to itself without waiting, which would freeze the game; put a wait in between" % index[circle]["what"])
    lost = {row["key"] for row in before} - _reached(before)
    log += ["note: nothing leads to %s yet" % row["what"] for row in after if row["key"] not in reached | lost]
    for row in after:
        if row["fresh"] and row["kind"] in ("SucceedMissionNode", "FailMissionNode") and not row["outs"]:
            log.append("note: %s is not followed by “Stop the script”" % row["what"])
        if row["kind"] == "WaitManyNode" and (row["fresh"] or row["changed"]):
            fed = {to[1] for other in after for to in other["outs"].values() if to[0] == row["key"]}
            if set(row["ins"]) - fed:
                log.append("note: %s never goes on: nothing leads to input %s" % (row["what"], ", ".join(sorted(set(row["ins"]) - fed, key=int))))
