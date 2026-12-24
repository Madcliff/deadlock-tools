"""deadlock missions: story missions, their enemy ships, map location and rewards (the Missions tab of the editor).

  list [TEXT] [--json]            every story mission with its number, scene, location and rewards
  show MISSION [--json]           one mission and its enemy ships
  ships | locations               ship types that can be added | places on the campaign map
  set MISSION [--location PLACE] [--tylium N] [--rp N]
  enemy MISSION ENEMY [options]   change one enemy ship: --round, --veterancy, --difficulty, --position
  add MISSION SHIP [options]      add an enemy ship; --from SCENE:N copies that exact ship
  remove MISSION ENEMY            take an enemy ship out
  copy MISSION SCENE [--title T]  add a copy of the mission under a new scene name

MISSION is a number or scene name from `list`; ENEMY is its number from `show`. Changes go to the work folder, with
backups, like the editor's Save mission. A copied mission is not part of any campaign until a campaign script uses it.
"""
import argparse
import json
import sys

from deadlock_tools import missions as mis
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
    parser.add_argument("--round", help="battle round the ship arrives in, or 'start'")
    parser.add_argument("--veterancy", help="Standard, Elite or Command")
    parser.add_argument("--difficulty", help="lowest difficulty that has this ship: Easy, Normal, Hard or ExtraHard")
    parser.add_argument("--position", help="X,Y,Z on the battle map (Y is height); write --position=X,Y,Z when X is negative")


def _enemy_values(args, overview):
    out = {}
    if args.round is not None:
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
    args = ap.parse_args(argv)
    try:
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
            edits = {"revision": mission["revision"]}
            enemies = [{"object": e["object"]} for e in mission["enemies"]]
            if args.cmd in ("enemy", "remove") and not 1 <= args.enemy <= len(enemies):
                raise ValueError("this mission has enemies 1 to %d" % len(enemies))
            if args.cmd == "set":
                edits.update(tylium=args.tylium, rp=args.rp, location=None if args.location is None else _choice(places, args.location, "location"))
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
            if args.cmd != "set":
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
