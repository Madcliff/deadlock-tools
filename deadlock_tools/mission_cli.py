"""deadlock missions: story missions, their enemy ships, location, rewards, dialogue and objectives (the Missions tab).

  list [TEXT] [--json]            every story mission with its number, scene, location and rewards
  show MISSION [--json]           one mission and its enemy ships
  ships | locations               ship types that can be added | places on the campaign map
  set MISSION [--location PLACE] [--tylium N] [--rp N] [--min-rounds N]
  enemy MISSION ENEMY [options]   change one enemy ship: --round, --veterancy, --difficulty, --position
  add MISSION SHIP [options]      add an enemy ship; --from SCENE:N copies that exact ship
  remove MISSION ENEMY            take an enemy ship out
  copy MISSION SCENE [--title T]  add a copy of the mission under a new scene name
  dialogue MISSION [--json]       the briefing and every conversation, with their lines
  line MISSION TALK LINE [...]    change a line: --text, --character, --voice; LINE new adds one, --remove deletes it
  conversation MISSION TALK [...] change when it plays: --when, --value, --now; TALK new adds one, --remove deletes it
  objectives MISSION [--json]     what the player has to do, and what winning or losing each objective leads to
  objective MISSION ID [...]      change an objective; ID new adds one (--kind), --remove deletes it
  script MISSION [--json]         the steps of a mission's script: what starts, waits and happens, and what each leads to
  step MISSION STEP [...]         change a step: --set, --lead, --note; STEP new adds one (--kind, --after), --remove deletes it
  steps [KIND]                    kinds of step that can be added, with their fields

MISSION is a number or scene name from `list`; ENEMY is its number from `show`; TALK is `briefing` or a number from
`dialogue`; ID is a number from `objectives`; STEP is a number from `script`. Missions have either an objective list or a script. A line whose text changes loses its voice recording unless --voice keep. Changes go to the work folder, with
backups, like the editor's Save mission. A copied mission is not part of any campaign until a campaign script uses it.
"""
import argparse
import json
import sys

from deadlock_tools import mission_script, mission_story as story, missions as mis
from deadlock_tools.commander_cli import _project

ENEMY_KEYS = ("round", "veterancy", "difficulty")


def _mission(overview, text):
    for row in overview["missions"]:
        if str(text) == str(row["number"]) or str(text).lower() == row["scene"].lower():
            return row
    raise ValueError("unknown mission %r; see `missions list`" % text)


def _choice(names, text, what):
    """an id given as a number or as a name; names is {id: name}"""
    found = [i for i, name in names.items() if str(text) == str(i) or str(text).lower() == name.lower()]
    found = found or [i for i, name in names.items() if str(text).lower() in name.lower()]
    if len(found) != 1:
        raise ValueError("%s %s %r; choose from: %s" % ("more than one" if found else "unknown", what, text, ", ".join(
            names[i] for i in (found or names))))
    return found[0]


def _round(value):
    return "from the start" if value == mis.FROM_START else "round %d" % value


def _enemy_options(parser):
    parser.add_argument("--round", help="battle round the ship arrives in, 'start', or 'script' to wait until a step of the mission's script brings it in")
    parser.add_argument("--veterancy", help="Standard, Elite or Command")
    parser.add_argument("--difficulty", help="lowest difficulty that has this ship: Easy, Normal, Hard or ExtraHard")
    parser.add_argument("--position", help="X,Y,Z on the battle map (Y is height); write --position=X,Y,Z when X is negative")


def _enemy_values(args, overview):
    out = {}
    if args.round is not None:
        out["waits"] = args.round.lower() == "script"
        if not out["waits"]:
            out["round"] = mis.FROM_START if args.round.lower() == "start" else int(args.round)
    if args.veterancy is not None:
        out["veterancy"] = _choice(overview["veterancy"], args.veterancy, "veterancy")
    if args.difficulty is not None:
        exact = {i: n for i, n in overview["difficulties"].items() if n.lower() == args.difficulty.lower()}
        out["difficulty"] = _choice(exact or overview["difficulties"], args.difficulty, "difficulty")
    if args.position is not None:
        out["position"] = [float(v) for v in args.position.split(",")]
    return out


def _print_mission(row, mission, overview, ships):
    places = {p["id"]: p["name"] for p in overview["locations"]}
    print("%d. %s (%s, %s)" % (row["number"], row["title"], row["scene"], mission["file"]))
    print("   location %s, rewards %d Tylium and %d RP, campaigns: %s" % (
        places.get(mission["location"], "chosen by the campaign" if mission["location"] == mis.DYNAMIC_LOCATION else mission["location"]),
        mission["tylium"], mission["rp"], ", ".join(row["campaigns"]) or "none"))
    if mission["extras"]:
        print("   special mission scripts: " + ", ".join(mission["extras"]))
    for n, enemy in enumerate(mission["enemies"], 1):
        print("%4d  %-26s %-14s %-9s %-10s %s%s" % (
            n, ships.get(enemy["type"], enemy["name"]), "when scripted" if enemy["waits"] else _round(enemy["round"]),
            overview["veterancy"].get(enemy["veterancy"], enemy["veterancy"]),
            overview["difficulties"].get(enemy["difficulty"], enemy["difficulty"]) + "+",
            ",".join("%g" % v for v in enemy["position"] or []), "  (used by the mission script)" if enemy["scripted"] else ""))


def _when(row):
    return {"round": "round %d" % row["value"], "objective": "when objective %d starts" % row["value"], "opening": "at the start",
            "victory": "after victory", "script": "when the script plays it", "enemy": "when enemy %d appears" % row["value"]}[row["when"]]


def _print_lines(lines):
    for n, line in enumerate(lines, 1):
        print("  %3d  %s: %s%s" % (n, story.CHARACTERS.get(line["character"], line["character"]), line["text"],
                                   "  [%s]" % line["voice"] if line["voice"] else "  [no voice]"))


def _print_dialogue(told):
    print("briefing")
    _print_lines(told["briefing"])
    for n, row in enumerate(told["conversations"], 1):
        notes = [note for note in (row["lock"], "has a cutscene" if row["cutscene"] else "") if note]
        print("%d. %s: %s%s" % (n, row["name"], _when(row), " (%s)" % "; ".join(notes) if notes else ""))
        _print_lines(row["lines"])


def _print_objectives(told):
    if told["objectives"] is None:
        print("this mission runs a script instead of an objective list; see `missions script`")
        return
    names = {t["id"]: t["name"] for t in told["targets"]}
    print("earliest round to win: %d" % told["minRounds"])
    for row in told["objectives"]:
        kind, go = row["kind"], lambda value: "objective %d" % value if type(value) is int else value
        more = ["starts in round %d" % row["round"]] if row["round"] else []
        more += ["%s %d rounds" % ("fails after" if kind in story.TIME_LIMIT else "hold for", row["rounds"])] if row["rounds"] else []
        more += ["deadline %d rounds" % row["deadline"]] if row["deadline"] and kind in story.DEADLINE else []
        more += ["zone radius %d" % row["zone"]] if kind == 6 else []
        more += ["waypoints " + " ".join("%g,%g" % tuple(p) for p in row["points"])] if row["points"] else []
        more += ["targets " + ", ".join(names.get(t, str(t)) for t in row["targets"])] if row["targets"] else []
        more += [row["about"]] if row["about"] else []
        more += ["together with objective %d" % row["with"]] if row["with"] else []
        more += [] if row["shown"] else ["hidden"]
        more += [row["lock"]] if row["lock"] else []
        print("%3d  %-20s %s" % (row["id"], story.KINDS.get(kind, kind), row["text"]))
        print("     success: %s, failure: %s%s" % (go(row["success"]), go(row["failure"]), "; " + "; ".join(more) if more else ""))


def _yes(value):
    if value.lower() not in ("yes", "no"):
        raise ValueError("write yes or no, not %r" % value)
    return value.lower() == "yes"


def _index(text, count, what, new):
    if text == "new":
        if new:
            return None
    elif text.isdigit() and 1 <= int(text) <= count:
        return int(text) - 1
    raise ValueError("%s %r: choose 1 to %d%s" % (what, text, count, ", or new" if new else ""))


def _line_values(args, line):
    """a line with the options applied"""
    out = dict(line)
    if args.character is not None:
        exact = {i: n for i, n in story.CHARACTERS.items() if n.lower() == args.character.lower()}
        out["character"] = _choice(exact or story.CHARACTERS, args.character, "character")
    if args.text is not None and args.text != line.get("text"):
        out.update(text=args.text, voice="")
    if args.voice is not None:
        out["voice"] = line.get("voice", "") if args.voice == "keep" else "" if args.voice == "none" else args.voice
    return out


def _dialogue_edit(args, told):
    if args.cmd == "line" and args.talk == "briefing":
        lines, edits = told["briefing"], {"briefing": told["briefing"]}
    else:
        at = _index(args.talk, len(told["conversations"]), "conversation", args.cmd == "conversation")
        edits = {"conversations": told["conversations"]}
        if at is None:
            told["conversations"].append({"name": args.name, "when": args.when or "round", "value": args.value, "now": _yes(args.now or "no"),
                                          "lines": [_line_values(args, {"character": 0, "text": "", "voice": ""})]})
            return edits
        row = told["conversations"][at]
        lines = row["lines"]
    if args.cmd == "line":
        at = _index(args.line, len(lines), "line", True)
        if args.remove:
            del lines[_index(args.line, len(lines), "line", False)]
        elif at is None:
            lines.insert(len(lines) if args.before is None else args.before - 1, _line_values(args, {"character": 0, "text": "", "voice": ""}))
        else:
            lines[at] = _line_values(args, lines[at])
    elif args.remove:
        del told["conversations"][at]
    else:
        if args.when or args.value is not None:
            row.update(when=args.when or row["when"], value=row["value"] if args.value is None else args.value)
        if args.now:
            row["now"] = _yes(args.now)
        if args.text is not None or args.character is not None or args.voice is not None or args.name is not None:
            raise ValueError("change the lines of an existing conversation with `line`; its name is fixed")
    return edits


def _objective_edit(args, mission):
    told = mission["story"]
    rows = told["objectives"]
    if rows is None:
        raise ValueError("this mission runs a script instead of an objective list; use `missions step`")
    if args.id == "new":
        if args.kind is None:
            raise ValueError("choose --kind: %s" % ", ".join(story.NEW_KINDS))
        row = {"id": max(r["id"] for r in rows) + 1, "kind": story.NEW_KINDS[args.kind]}
        rows.append(row)
    else:
        row = next((r for r in rows if str(r["id"]) == args.id), None)
        if row is None:
            raise ValueError("objective %r: choose %s, or new" % (args.id, ", ".join(str(r["id"]) for r in rows)))
        if args.kind is not None:
            raise ValueError("an objective can't change its kind; remove it and add another")
        if args.remove:
            rows.remove(row)
            return {"objectives": rows}
    for key in ("text", "rounds", "deadline", "zone", "round"):
        if getattr(args, key) is not None:
            row[key] = getattr(args, key)
    for key in ("success", "failure"):
        if getattr(args, key) is not None:
            row[key] = int(getattr(args, key)) if getattr(args, key).isdigit() else getattr(args, key)
    if args.together is not None:
        row["with"] = None if args.together == "none" else int(args.together)
    for key, value in (("shown", args.shown), ("countdown", args.countdown), ("firstLoss", args.first_loss)):
        if value is not None:
            row[key] = _yes(value)
    if args.points:
        row["points"] = [[float(v) for v in point.split(",")] for point in args.points.split()]
    if args.target:
        if any(not 1 <= n <= len(mission["enemies"]) for n in args.target):
            raise ValueError("this mission has enemies 1 to %d" % len(mission["enemies"]))
        row["targets"] = [mission["enemies"][n - 1]["info"] for n in args.target]
    return {"objectives": rows}


def _kind_name(kind):
    return kind.rsplit(".", 1)[-1].removesuffix("Node")


def _shown(field, value, names, told):
    """a field's value as `script` prints it"""
    kind = field["type"]
    if kind in ("ship", "asset", "object", "place", "other"):
        return names.get(value, "(none)")
    if kind in ("assets", "places"):
        return ", ".join(names.get(v, str(v)) for v in value)
    if kind == "talk":
        talks = told["conversations"]
        return "%d (%s)" % (value + 1, talks[value]["name"]) if value < len(talks) else str(value + 1)
    if kind == "bool":
        return "yes" if value else "no"
    return json.dumps(value) if isinstance(value, (list, dict)) else str(value)


def _script_names(script):
    return {**script["names"], **{row["id"]: row["name"] for rows in script["objects"].values() for row in rows}}


def _print_script(told):
    script = told["script"]
    if script is None:
        print("this mission has an objective list instead of a script; see `missions objectives`")
        return
    names = _script_names(script)
    for row in script["steps"]:
        info = mission_script.KINDS.get(row["kind"], {"label": row["kind"], "group": "?", "fields": []})
        print("%4s  %-8s %s [%s]%s" % (row["key"], info["group"], info["label"], _kind_name(row["kind"]), "  // " + row["note"] if row["note"] else ""))
        for field in info["fields"]:
            if "only" not in field or row["values"][field["only"][0]] == field["only"][1]:
                print("        %s = %s" % (field["key"], _shown(field, row["values"][field["key"]], names, told)))
        for port, (target, into) in row["outs"].items():
            print("        %s-> %s%s" % ("" if port == " " else port + " ", target, "" if into in (" ", "In") else ":" + into))


def _print_kinds(text):
    for kind, info in mission_script.KINDS.items():
        if not info["add"] or text and text.lower() not in (kind + " " + info["label"]).lower():
            continue
        print("%-28s %-8s %s" % (_kind_name(kind), info["group"], info["label"]))
        if text:
            print("    %s" % info["help"]) if info["help"] else None
            for field in info["fields"]:
                more = " (%s)" % ", ".join(o[0] for o in field["options"]) if "options" in field else ""
                print("    %-26s %s%s" % (field["key"], field["label"], more))
            print("    leads on from: %s" % (", ".join("next" if p == " " else p for p in info["outs"]) or "numbered outputs" if info["outs"] or "outsBy" in info else "nothing"))


def _field_value(field, text, script):
    """the value of --set FIELD=TEXT"""
    kind = field["type"]
    if kind in ("ship", "asset", "object", "place"):
        return 0 if text == "none" else _choice({row["id"]: row["name"] for row in script["objects"][kind]}, text, field["label"].lower())
    if kind in ("assets", "places"):
        rows = {row["id"]: row["name"] for row in script["objects"][kind[:-1]]}
        return [_choice(rows, part.strip(), field["label"].lower()) for part in text.split(",") if part.strip()]
    if kind == "bool":
        return _yes(text)
    if kind == "talk":
        return int(text) - 1
    if kind == "int":
        return int(text)
    if kind == "number":
        return float(text)
    if kind == "numbers":
        return [float(v) for v in text.split(",")]
    if kind in ("words", "people"):
        return [v.strip() for v in text.split(",") if v.strip()]
    return text


def _pair(text, what):
    left, sep, right = text.partition("=")
    if not sep:
        raise ValueError("write %s, not %r" % (what, text))
    return left, right


def _step_edit(args, told):
    script = told["script"]
    if script is None:
        raise ValueError("this mission has an objective list instead of a script; use `missions objective`")
    rows, new = script["steps"], args.step == "new"
    index = {row["key"]: row for row in rows}
    ports = lambda row: mission_script.ports(row["kind"], row["values"])

    def step(key):
        if key not in index:
            raise ValueError("there is no step %r; choose 1 to %d" % (key, len(rows)))
        return index[key]

    def output(row, port):
        outs = ports(row)[1]
        port = " " if port == "next" else port
        if port is None and len(outs) == 1 or port in outs:
            return outs[0] if port is None else port
        raise ValueError("step %s leads on from: %s; name one" % (row["key"], ", ".join("next" if p == " " else p for p in outs) or "nothing"))

    def entry(text):
        key, _sep, into = text.partition(":")
        ins = ports(step(key))[0]
        if not ins:
            raise ValueError("nothing can lead to step %s: it starts by itself" % key)
        return [key, into or (" " if " " in ins else "In" if "In" in ins else ins[0])]

    if new:
        if args.kind is None or args.remove:
            raise ValueError("choose --kind; see `missions steps`")
        kinds = {kind: info["label"] for kind, info in mission_script.KINDS.items() if info["add"]}
        exact = [kind for kind in kinds if args.kind.lower() in (kind.lower(), _kind_name(kind).lower())]
        kind = exact[0] if exact else _choice(kinds, args.kind, "kind of step")
        row = {"key": "new", "kind": kind, "values": {f["key"]: f["default"] for f in mission_script.KINDS[kind]["fields"]}, "note": "", "x": 0, "y": 0, "outs": {}}
    else:
        if args.kind is not None or args.after is not None:
            raise ValueError("--kind and --after are for a new step")
        row = step(args.step)
        if args.remove:                                          # what led to it now leads to what came next
            following = next(iter(row["outs"].values()), None)
            rows.remove(row)
            for other in rows:
                other["outs"] = {port: following if to[0] == row["key"] else to for port, to in other["outs"].items()}
                other["outs"] = {port: to for port, to in other["outs"].items() if to and to[0] != row["key"]}
            return {"script": rows}
    fields = {field["key"].lower(): field for field in mission_script.KINDS.get(row["kind"], {"fields": []})["fields"]}
    for text in args.set or []:
        name, value = _pair(text, "--set FIELD=VALUE")
        if name.lower() not in fields:
            raise ValueError("this step has the fields: %s" % (", ".join(f["key"] for f in fields.values()) or "none"))
        field = fields[name.lower()]
        row["values"][field["key"]] = _field_value(field, value, script)
    if new:
        rows.append(row)
        index["new"] = row
        if args.after:
            key, _sep, port = args.after.partition(":")
            before = step(key)
            port = output(before, port or None)
            following = before["outs"].get(port)
            into = entry("new")
            before["outs"][port] = into
            outs = ports(row)[1]
            if following and outs:
                row["outs"][outs[0]] = following
            row["x"], row["y"] = before["x"] + 220, before["y"] + 60
    for text in args.lead or []:
        port, target = _pair(text, "--lead OUTPUT=STEP") if "=" in text else (None, text)
        port = output(row, port)
        if target == "none":
            row["outs"].pop(port, None)
        else:
            row["outs"][port] = entry(target)
    if args.note is not None:
        row["note"] = args.note
    if args.at is not None:
        row["x"], row["y"] = (float(v) for v in args.at.split(","))
    return {"script": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="deadlock missions", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fresh", action="store_true", help="start from the original files instead of your earlier edits")
    for key in ("levels", "dll", "bundles", "work"):
        ap.add_argument("--" + key, metavar="PATH", help="override the saved %s path" % key)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list", help="list the story missions")
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("show", help="show one mission")
    p.add_argument("mission")
    p.add_argument("--json", action="store_true")
    sub.add_parser("ships", help="ship types that can be added")
    sub.add_parser("locations", help="places on the campaign map")
    p = sub.add_parser("set", help="change location and rewards")
    p.add_argument("mission")
    p.add_argument("--location")
    p.add_argument("--tylium", type=int)
    p.add_argument("--rp", type=int)
    p.add_argument("--min-rounds", type=int, help="earliest round in which the mission can be won (missions with an objective list)")
    p = sub.add_parser("enemy", help="change an enemy ship")
    p.add_argument("mission")
    p.add_argument("enemy", type=int)
    _enemy_options(p)
    p = sub.add_parser("add", help="add an enemy ship")
    p.add_argument("mission")
    p.add_argument("ship")
    p.add_argument("--from", dest="source", metavar="SCENE:N", help="copy enemy N of this scene (default: the first mission that has the type)")
    _enemy_options(p)
    p = sub.add_parser("remove", help="remove an enemy ship")
    p.add_argument("mission")
    p.add_argument("enemy", type=int)
    p = sub.add_parser("copy", help="copy a mission")
    p.add_argument("mission")
    p.add_argument("scene")
    p.add_argument("--title", default="")
    for name, text in (("dialogue", "show the briefing and the conversations"), ("objectives", "show the objectives")):
        p = sub.add_parser(name, help=text)
        p.add_argument("mission")
        p.add_argument("--json", action="store_true")
    for name, text in (("line", "change, add or remove a line of dialogue"), ("conversation", "change, add or remove a conversation")):
        p = sub.add_parser(name, help=text)
        p.add_argument("mission")
        p.add_argument("talk", help="number from `dialogue`" + (", or briefing" if name == "line" else ", or new"))
        if name == "line":
            p.add_argument("line", help="number from `dialogue`, or new")
            p.add_argument("--before", type=int, metavar="LINE", help="put a new line before this one (default: at the end)")
        else:
            p.add_argument("--name", help="name of a new conversation (only the editor shows it)")
            p.add_argument("--when", choices=story.CAN_SET, help="when it plays")
            p.add_argument("--value", type=int, help="the round, or the objective that starts")
            p.add_argument("--now", metavar="yes|no", help="for an objective: play at once instead of before the next turn")
        p.add_argument("--text")
        p.add_argument("--character", help="who speaks: " + ", ".join(story.CHARACTERS.values()))
        p.add_argument("--voice", metavar="NAME|keep|none", help="a recording this mission has, shown in brackets by `dialogue`")
        p.add_argument("--remove", action="store_true")
    p = sub.add_parser("objective", help="change, add or remove an objective")
    p.add_argument("mission")
    p.add_argument("id", help="number from `objectives`, or new")
    p.add_argument("--kind", choices=list(story.NEW_KINDS), help="kind of a new objective")
    p.add_argument("--text", help="what the player reads")
    p.add_argument("--success", metavar="ID|win|nothing", help="what success leads to")
    p.add_argument("--failure", metavar="ID|lose|nothing", help="what failure leads to")
    p.add_argument("--with", dest="together", metavar="ID|none", help="objective that starts together with this one")
    p.add_argument("--round", type=int, help="also start it in this battle round; 0 for never")
    p.add_argument("--rounds", type=int, help="time limit, or how long to hold out (defend, zone, board); 0 for none")
    p.add_argument("--deadline", type=int, help="fail after this many rounds (waypoints, zone); 0 for none")
    p.add_argument("--zone", type=int, help="radius of the zone to hold")
    p.add_argument("--points", metavar='"X,Z X,Z"', help="waypoints in one quoted argument; write --points=... when the first X is negative")
    p.add_argument("--target", type=int, nargs="+", metavar="ENEMY", help="enemy numbers from `show` to destroy")
    p.add_argument("--shown", metavar="yes|no", help="show it on screen")
    p.add_argument("--countdown", metavar="yes|no", help="show the rounds left (waypoints, escort, defend)")
    p.add_argument("--first-loss", metavar="yes|no", help="defend or escort: fail when the first ship is lost instead of the last")
    p.add_argument("--remove", action="store_true")
    p = sub.add_parser("script", help="show the steps of a mission's script")
    p.add_argument("mission")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("steps", help="kinds of step that can be added")
    p.add_argument("text", nargs="?", default="", metavar="KIND", help="show the fields of the kinds with this in their name")
    p = sub.add_parser("step", help="change, add or remove a step of a script")
    p.add_argument("mission")
    p.add_argument("step", help="number from `script`, or new")
    p.add_argument("--kind", help="kind of a new step, from `steps`")
    p.add_argument("--after", metavar="STEP[:OUTPUT]", help="put a new step behind this one; what came next then follows the new step")
    p.add_argument("--set", action="append", metavar="FIELD=VALUE", help="change a field; repeat for more. Ships go by name, lists have commas, conversations go by number")
    p.add_argument("--lead", action="append", metavar="[OUTPUT=]STEP[:INPUT]", help="what the step leads to, or none")
    p.add_argument("--note", help="a note for yourself")
    p.add_argument("--at", metavar="X,Y", help="place on the editor's map; write --at=X,Y when X is negative")
    p.add_argument("--remove", action="store_true", help="remove the step; what led to it then leads to what came next")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "steps":
            _print_kinds(args.text)
            return 0
        project = _project(args)
        overview = project.missions({"fresh": args.fresh})
        ships = {s["type"]: s["name"] for s in overview["ships"]}
        places = {p["id"]: p["name"] for p in overview["locations"]}
        if args.cmd == "list":
            rows = [m for m in overview["missions"] if args.text.lower() in (m["title"] + " " + m["scene"] + " " + " ".join(m["campaigns"])).lower()]
            if args.json:
                print(json.dumps(rows, indent=2))
                return 0
            for m in rows:
                print("%3d  %-46s %-18s %-14s %5d Tylium %4d RP  %s" % (
                    m["number"], m["title"], m["scene"], places.get(m["location"], "(campaign)"), m["tylium"], m["rp"], ", ".join(m["campaigns"]) or "not in a campaign"))
            return 0
        if args.cmd == "ships":
            for s in overview["ships"]:
                print("%4d  %-26s in %d places, first %s:%d" % (s["type"], s["name"], len(s["from"]), s["from"][0][0], s["from"][0][1] + 1))
            return 0
        if args.cmd == "locations":
            for place in overview["locations"]:
                print("%4d  %s%s" % (place["id"], place["name"], "  (hidden until a campaign script shows it)" if place["hidden"] else ""))
            return 0
        row = _mission(overview, args.mission)
        number = row["number"]
        if args.cmd == "copy":
            result = project.copy_mission({"number": number, "scene": args.scene, "title": args.title, "fresh": args.fresh})
        else:
            mission = project.missions({"number": number, "fresh": args.fresh})
            if args.cmd == "show":
                print(json.dumps({**row, **mission}, indent=2)) if args.json else _print_mission(row, mission, overview, ships)
                return 0
            if args.cmd in ("dialogue", "objectives"):
                told = mission["story"]
                if args.json:
                    keys = ("briefing", "conversations", "voices") if args.cmd == "dialogue" else ("minRounds", "objectives", "targets")
                    print(json.dumps({key: told[key] for key in keys}, indent=2))
                else:
                    (_print_dialogue if args.cmd == "dialogue" else _print_objectives)(told)
                return 0
            if args.cmd == "script":
                print(json.dumps(mission["story"]["script"], indent=2)) if args.json else _print_script(mission["story"])
                return 0
            edits = {"revision": mission["revision"]}
            enemies = [{"object": e["object"]} for e in mission["enemies"]]
            if args.cmd in ("enemy", "remove") and not 1 <= args.enemy <= len(enemies):
                raise ValueError("this mission has enemies 1 to %d" % len(enemies))
            if args.cmd == "set":
                edits.update(tylium=args.tylium, rp=args.rp, minRounds=args.min_rounds, location=None if args.location is None else _choice(places, args.location, "location"))
            elif args.cmd == "enemy":
                enemies[args.enemy - 1].update(_enemy_values(args, overview))
            elif args.cmd == "remove":
                del enemies[args.enemy - 1]
            elif args.cmd == "add":
                wanted = _choice(ships, args.ship, "ship")
                source = next(s["from"] for s in overview["ships"] if s["type"] == wanted)
                if args.source:
                    scene, _sep, index = args.source.rpartition(":")
                    source = [w for w in source if w == [scene, int(index) - 1]]
                    if not source:
                        raise ValueError("%s is not a %s" % (args.source, ships[wanted]))
                enemies.append({"copy": source[0], **_enemy_values(args, overview)})
            elif args.cmd in ("line", "conversation"):
                edits.update(_dialogue_edit(args, mission["story"]))
            elif args.cmd == "step":
                edits.update(_step_edit(args, mission["story"]))
            elif args.cmd == "objective":
                edits.update(_objective_edit(args, mission))
            if args.cmd in ("enemy", "add", "remove"):
                edits["enemies"] = enemies
            result = project.save_mission({"number": number, "edits": edits, "fresh": args.fresh})
        for line in result["log"]:
            print(line)
        if result["files"]:
            print("wrote %s in %s" % (", ".join(result["files"]), project.work_paths["levels"]))
        if result["backup"]:
            print("backup: " + result["backup"])
        return 0
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
