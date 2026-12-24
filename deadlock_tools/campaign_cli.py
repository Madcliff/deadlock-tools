"""deadlock campaigns: make campaigns of your own from story missions (the Campaigns tab of the editor).

  list                            your campaigns
  show CAMPAIGN [--json]          one campaign: missions, starting fleets, resources, rules
  missions | ships                story missions a campaign can use | ship types a starting fleet can have
  create TITLE --missions LIST [options]     make a campaign
  set CAMPAIGN [options]          change it; options you leave out keep their value
  fleet CAMPAIGN NAME [options]   add or change a starting fleet: --location, --ships LIST, --officer NAME[:SPECIALISATION[:XP]]
  removefleet CAMPAIGN NAME       take a starting fleet out
  delete CAMPAIGN                 remove the campaign

CAMPAIGN is a number from `list` or a title. A mission LIST is numbers or scene names in playing order, such as
1,quorum_mission_1:2,mod_mission_1; `:2` makes the game wait two rounds before it offers that mission. The fleet called
Daidalos holds the Daidalos itself plus the ships you give it. Changes go to the work folder, with backups. The game's
own campaigns can't be changed here.
"""
import argparse
import json
import sys

from deadlock_tools import campaigns as cam
from deadlock_tools.commander_cli import _project
from deadlock_tools.mission_cli import _choice


def _campaign(view, text):
    found = [c for c in view["campaigns"] if str(text) == str(c["type"]) or str(text).lower() == c["title"].lower()]
    if len(found) != 1:
        raise ValueError("%s campaign %r; see `campaigns list`" % ("more than one" if found else "unknown", text))
    return found[0]


def _missions(view, text):
    rows = []
    for part in (p.strip() for p in text.split(",")):
        key, _sep, delay = part.partition(":")
        found = next((m for m in view["missions"] if key == str(m["number"]) or key.lower() == m["scene"].lower()), None)
        if not found:
            raise ValueError("unknown mission %r; see `campaigns missions`" % part)
        rows.append({"scene": found["scene"], "delay": int(delay or 0)})
    return rows


def _ships(view, text):
    names = {s["type"]: s["name"] for s in view["ships"]}
    return [{"ship": _choice({i: n for i, n in names.items() if n.lower() == part.lower()} or names, part, "ship")}
            for part in (p.strip() for p in text.split(",")) if part]


def _officer(view, text):
    if text.lower() == "none":
        return None
    name, _sep, rest = text.partition(":")
    special, _sep, xp = rest.partition(":")
    return {"name": name, "specialisation": _choice(view["specialisations"], special, "specialisation") if special else 0, "xp": int(xp or 0)}


def _place(view, text):
    return _choice({p["id"]: p["name"] for p in view["places"] if p["id"] in view["startPlaces"]}, text, "location")


def _options(parser, missions_required):
    parser.add_argument("--missions", required=missions_required, metavar="LIST")
    parser.add_argument("--description")
    parser.add_argument("--tylium", type=int, help="starting Tylium")
    parser.add_argument("--rp", type=int, help="starting requisition points")
    parser.add_argument("--on", action="append", default=[], choices=list(cam.RULES), help="switch a rule on (all are on in a new campaign)")
    parser.add_argument("--off", action="append", default=[], choices=list(cam.RULES), help="switch a rule off")


def _apply(view, campaign, args):
    if args.missions is not None:
        campaign["missions"] = _missions(view, args.missions)
    for key in ("title", "description", "tylium", "rp"):
        if getattr(args, key) is not None:
            campaign[key] = getattr(args, key)
    campaign["rules"] = {**campaign["rules"], **dict.fromkeys(args.on, True), **dict.fromkeys(args.off, False)}


def _print(view, campaign):
    places, ships = {p["id"]: p["name"] for p in view["places"]}, {s["type"]: s["name"] for s in view["ships"]}
    missions = {m["scene"]: m for m in view["missions"]}
    print("%d. %s\n   %s" % (campaign["type"], campaign["title"], campaign["description"]))
    print("   starts with %d Tylium and %d RP" % (campaign["tylium"], campaign["rp"]))
    for key, label in view["rules"].items():
        print("   %-3s %-17s %s" % ("on" if campaign["rules"][key] else "off", key, label))
    for n, row in enumerate(campaign["missions"], 1):
        info = missions.get(row["scene"], {"title": "(missing)", "location": None})
        print("%4d  %-40s %-18s %-12s%s" % (n, info["title"], row["scene"], places.get(info["location"], ""),
                                          " after %d round%s" % (row["delay"], "s"[:row["delay"] != 1]) if row["delay"] else ""))
    for fleet in [campaign["daidalos"], *campaign["fleets"]]:
        officer = fleet["officer"]
        print("fleet %s at %s, %s: %s" % (fleet["name"], places.get(fleet["location"], fleet["location"]), "officer %s (%s, %d XP)" % (
            officer["name"], view["specialisations"].get(officer["specialisation"], "?"), officer["xp"]) if officer else "no officer",
            ", ".join("%s (%s)" % (s["name"], ships.get(s["ship"], s["ship"])) for s in fleet["ships"]) or "only the Daidalos"))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="deadlock campaigns", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fresh", action="store_true", help="start from the original files instead of your earlier edits")
    for key in ("levels", "dll", "bundles", "work"):
        ap.add_argument("--" + key, metavar="PATH", help="override the saved %s path" % key)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list your campaigns")
    p = sub.add_parser("show", help="show a campaign")
    p.add_argument("campaign")
    p.add_argument("--json", action="store_true")
    sub.add_parser("missions", help="missions a campaign can use")
    sub.add_parser("ships", help="ship types for starting fleets")
    p = sub.add_parser("create", help="make a campaign")
    p.add_argument("title")
    _options(p, True)
    p = sub.add_parser("set", help="change a campaign")
    p.add_argument("campaign")
    p.add_argument("--title")
    _options(p, False)
    p = sub.add_parser("fleet", help="add or change a starting fleet")
    p.add_argument("campaign")
    p.add_argument("name")
    p.add_argument("--location")
    p.add_argument("--ships", metavar="LIST")
    p.add_argument("--officer", metavar="NAME[:SPECIALISATION[:XP]]", help="or 'none'")
    p = sub.add_parser("removefleet", help="remove a starting fleet")
    p.add_argument("campaign")
    p.add_argument("name")
    p = sub.add_parser("delete", help="remove a campaign")
    p.add_argument("campaign")
    args = ap.parse_args(argv)
    try:
        project = _project(args)
        view = project.campaigns({"fresh": args.fresh})
        if args.cmd == "list":
            for c in view["campaigns"]:
                print("%3d  %-40s %d missions, %d starting fleets" % (c["type"], c["title"], len(c["missions"]), 1 + len(c["fleets"])))
            if not view["campaigns"]:
                print("no campaigns of your own yet; see `campaigns create`")
            return 0
        if args.cmd == "missions":
            for m in view["missions"]:
                print("%3d  %-46s %-18s %s" % (m["number"], m["title"], m["scene"], "not usable: " + m["refusal"] if m["refusal"] else ""))
            return 0
        if args.cmd == "ships":
            for s in view["ships"]:
                print("%4d  %-24s %5d points%s" % (s["type"], s["name"], s["points"], "  (DLC: %s)" % s["dlc"] if s["dlc"] else ""))
            return 0
        campaign = view["new"] if args.cmd == "create" else _campaign(view, args.campaign)
        if args.cmd == "show":
            print(json.dumps(campaign, indent=2)) if args.json else _print(view, campaign)
            return 0
        if args.cmd == "delete":
            result = project.delete_campaign({"type": campaign["type"], "fresh": args.fresh})
        else:
            if args.cmd in ("create", "set"):
                _apply(view, campaign, args)
            else:
                home = args.name.lower() == "daidalos"
                fleet = campaign["daidalos"] if home else next((f for f in campaign["fleets"] if f["name"].lower() == args.name.lower()), None)
                if args.cmd == "removefleet":
                    if home or fleet is None:
                        raise ValueError("the Daidalos fleet has to stay" if home else "there is no starting fleet %r" % args.name)
                    campaign["fleets"].remove(fleet)
                else:
                    if fleet is None:
                        if not args.ships:
                            raise ValueError("a new fleet needs --ships")
                        fleet = {"name": args.name, "location": campaign["daidalos"]["location"], "officer": None, "ships": []}
                        campaign["fleets"].append(fleet)
                    if args.location is not None:
                        fleet["location"] = _place(view, args.location)
                    if args.ships is not None:
                        fleet["ships"] = _ships(view, args.ships)
                    if args.officer is not None:
                        fleet["officer"] = _officer(view, args.officer)
            result = project.save_campaign({"campaign": campaign, "fresh": args.fresh})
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
