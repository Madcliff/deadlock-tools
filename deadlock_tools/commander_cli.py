"""deadlock commanders: view and edit the commander skill tree (the Commanders tab of the editor).

  tree [BRANCH] [--json]          show each branch's Captain abilities with rank, row and rules, plus warnings
  set ABILITY [options]           unlock rank, tree row and rules of one ability
  choice ordered|free             Captain picks: first open node in list order (game default) or any available node
  branch BRANCH ID[,ID...]        replace the Captain abilities a branch (subsystem 0-6 or name) offers, in order
  add NAME --effect E --bonus B --branch BRANCH   create a custom ability (stat, Tylium, jump range, ...)
  tiers ABILITY --count N         add stackable tiers II..N of a custom-effect ability, each requiring the one before
  export FILE / import FILE       the whole tree as JSON (branches, unlock ranks, rows, rules, choice mode)

Saving writes the level tables and the commander DLL code to the work folder, with backups, like the editor's
Save commander tree.
"""
import argparse
import json
import sys

from deadlock_tools import commander_editor as cmod
from deadlock_tools import commander_tree as ctree
from deadlock_tools import editor


def _ids(text):
    if text is None:
        return None
    if str(text).lower() in ("", "none", "-"):
        return []
    return [int(part) for part in str(text).replace(" ", "").split(",") if part]


def _project(args):
    cfg = editor.load_cfg()
    for key in ("levels", "dll", "bundles", "work"):
        if getattr(args, key, None):
            cfg[key] = getattr(args, key)
    editor.configure(cfg, save=False)
    return editor.STATE["P"]


def _state(commanders):
    """The editable tree as one JSON-able dict."""
    return {
        "captainChoice": commanders["captainChoice"],
        "branches": {str(b["id"]): [int(c) for c in b["choices"]] for b in commanders["subsystems"]},
        "unlockRanks": {str(a["id"]): a["unlockRank"] for a in commanders["abilities"] if a["unlockRank"]},
        "treeRows": {str(a["id"]): a["treeRow"] for a in commanders["abilities"] if a["treeRow"]},
        "rules": dict(commanders["rules"]),
    }


def _save(project, state, new_abilities=None):
    request = {
        "assignments": state["branches"],
        "abilities": {},
        "newAbilities": new_abilities or [],
        "unlockRanks": state["unlockRanks"],
        "treeRows": state["treeRows"],
        "rules": state["rules"],
        "captainChoice": state["captainChoice"],
    }
    return project.save_commanders(request)


def _branch_id(commanders, text):
    for b in commanders["subsystems"]:
        if str(text) == str(b["id"]) or str(text).lower() == b["name"].lower():
            return str(b["id"])
    raise ValueError("unknown branch %r; use 0-6 or a subsystem name (%s)" %
                     (text, ", ".join(b["name"] for b in commanders["subsystems"])))


def _ability(commanders, text):
    try:
        aid = int(text)
    except ValueError:
        matches = [a for a in commanders["abilities"] if str(text).lower() in a["name"].lower()]
        if len(matches) != 1:
            raise ValueError("ability %r matches %d abilities; use its ID" % (text, len(matches))) from None
        return int(matches[0]["id"])
    if aid not in {int(a["id"]) for a in commanders["abilities"]}:
        raise ValueError("unknown commander ability ID %d" % aid)
    return aid


def plan_ability(commanders, name, effect, bonus, branch, mode="flat", flagship=False, description=None):
    """A new custom ability spec, in the first free slot of its effect, as the editor's Create form makes it."""
    effect = str(effect).strip().lower()
    names = {str(b["id"]): b["name"] for b in commanders["subsystems"]}
    abilities = {int(a["id"]): a for a in commanders["abilities"]}
    if effect == "tylium":
        target, mode, label = cmod.TYLIUM_TARGET, "flat", cmod.TYLIUM_EFFECT
        text = "Earns %g Tylium each campaign turn while commanding a fleet." % bonus
    elif effect == "jump":
        target, mode, label = cmod.JUMP_RANGE_TARGET, "flat", cmod.JUMP_RANGE_EFFECT
        text = ("Adds %d to the officer's fleet jump range on campaign maps that limit FTL range." % bonus)
    elif effect == "posture":
        target, mode, label = cmod.POSTURE_DISCIPLINE_TARGET, "percentage", cmod.POSTURE_DISCIPLINE_EFFECT
        text = "Reduces subsystem posture penalties by %d%% across the fleet. Stacks up to 100%%." % round(bonus * 100)
    elif effect.startswith("cross:"):
        recipient = _branch_id(commanders, effect.split(":", 1)[1])
        target, mode, label = cmod.CROSS_TRAINING_BASE + int(recipient), "percentage", "Cross-Training"
        text = ("Applies %d%% of Fleet Strength to %s across the fleet, rounded down." %
                (round(bonus * 100), names[recipient]))
    elif effect.startswith("stat:"):
        target = int(effect.split(":", 1)[1])
        if target not in abilities or abilities[target].get("custom") or not 3 <= target <= 20:
            raise ValueError("stat:ID takes a built-in ship-stat ability ID from 3 to 20")
        label = abilities[target]["effect"]
        text = "Adds %g %s bonus to %s." % (bonus, mode, label)
    else:
        raise ValueError("effect must be stat:ID, tylium, jump, cross:BRANCH or posture")
    if effect in ("tylium", "jump", "posture") or effect.startswith("cross:"):
        flagship = False
    used = set(abilities)
    ability_id = next((cmod._custom_id(target, mode, flagship, slot) for slot in range(cmod.CUSTOM_SLOT_COUNT)
                       if cmod._custom_id(target, mode, flagship, slot) not in used), None)
    if ability_id is None:
        raise ValueError("all 10 custom slots for this effect, modifier and flagship setting are used")
    return {"id": ability_id, "name": name, "target": target, "mode": mode, "flagship": bool(flagship),
            "bonus": float(bonus), "titleId": 0, "descriptionId": 0, "titleText": name,
            "descriptionText": description or text, "effect": label}, _branch_id(commanders, branch)


def _report(result):
    lines = ["saved: " + ", ".join(result["files"] or ["(level tables unchanged)"])]
    if result.get("dll"):
        lines.append("built: " + result["dll"])
    if result.get("backup"):
        lines.append("backup: " + result["backup"])
    lines.extend("warning: " + w for w in result.get("warnings", []))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="deadlock commanders", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ("levels", "dll", "bundles", "work"):
        ap.add_argument("--" + key, help="override the configured %s path" % key)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("tree", help="show the tree")
    p.add_argument("branch", nargs="?")
    p.add_argument("--json", action="store_true", help="print the tree state as JSON (the export format)")
    p = sub.add_parser("set", help="edit one ability's rank, row and rules")
    p.add_argument("ability", help="ability ID or a unique part of its name")
    p.add_argument("--rank", help="unlock rank 1..rank count, or 'default' for the game's position gate")
    p.add_argument("--row", help="Captain column row, or 'auto'")
    p.add_argument("--requires", help="ability IDs that must be owned first (comma list, 'none' clears)")
    p.add_argument("--mode", choices=("all", "any"), help="need all of --requires (default) or any one")
    p.add_argument("--excludes", help="ability IDs that block this one once owned, and the other way round")
    p.add_argument("--min-picks", type=int, help="Captain abilities the officer must already own (0 clears)")
    p = sub.add_parser("choice", help="ordered (game default) or free Captain choice")
    p.add_argument("mode", choices=ctree.CHOICE_MODES)
    p = sub.add_parser("branch", help="replace a branch's ability list")
    p.add_argument("branch")
    p.add_argument("ids")
    p = sub.add_parser("add", help="create a custom ability in a branch")
    p.add_argument("name")
    p.add_argument("--effect", required=True,
                   help="stat:ID (built-in ship stat 3-20), tylium, jump, cross:BRANCH or posture")
    p.add_argument("--bonus", type=float, required=True,
                   help="stat amount; Tylium per turn; extra jumps (1-%d); 0-1 share for cross and posture"
                        % cmod.MAX_EXTRA_JUMPS)
    p.add_argument("--branch", required=True, help="branch that offers it (0-6 or a name)")
    p.add_argument("--mode", choices=("flat", "percentage"), default="flat", help="for stat:ID")
    p.add_argument("--flagship", action="store_true", help="for stat:ID: flagship only")
    p.add_argument("--rank", type=int, default=1, help="unlock rank (default 1)")
    p.add_argument("--description", help="description text (default: generated)")
    p = sub.add_parser("tiers", help="add tiers II..N of a custom ability")
    p.add_argument("ability")
    p.add_argument("--count", type=int, required=True, help="total tiers including the existing one (2-10)")
    p.add_argument("--bonus", help="bonus of each new tier, comma list (default: the base bonus)")
    p.add_argument("--rank-step", type=int, default=0, help="each tier unlocks this many ranks after the previous")
    p.add_argument("--name", help="tier name stem (default: the base ability's name)")
    p = sub.add_parser("export", help="write the tree state to a JSON file")
    p.add_argument("file")
    p = sub.add_parser("import", help="replace the tree state from a JSON file")
    p.add_argument("file")
    args = ap.parse_args(argv)
    try:
        project = _project(args)
        commanders = project.commanders()
        state = _state(commanders)
        if args.cmd == "tree":
            if args.json:
                print(json.dumps(state, indent=2))
            else:
                print(ctree.describe(commanders, {int(k): v for k, v in state["rules"].items()},
                                     state["captainChoice"], _branch_id(commanders, args.branch) if args.branch else None))
            return 0
        if args.cmd == "export":
            with open(args.file, "w", encoding="utf-8") as stream:
                json.dump(state, stream, indent=2)
                stream.write("\n")
            print("wrote " + args.file)
            return 0
        new_abilities = []
        if args.cmd == "import":
            with open(args.file, encoding="utf-8") as stream:
                loaded = json.load(stream)
            if not isinstance(loaded, dict) or not isinstance(loaded.get("branches"), dict):
                raise ValueError("tree JSON needs a 'branches' object (see `commanders export`)")
            state = {"captainChoice": loaded.get("captainChoice", "ordered"), "branches": loaded["branches"],
                     "unlockRanks": loaded.get("unlockRanks", {}), "treeRows": loaded.get("treeRows", {}),
                     "rules": loaded.get("rules", {})}
        elif args.cmd == "choice":
            state["captainChoice"] = args.mode
        elif args.cmd == "branch":
            state["branches"][_branch_id(commanders, args.branch)] = _ids(args.ids)
        elif args.cmd == "set":
            aid = _ability(commanders, args.ability)
            key = str(aid)
            if args.rank is not None:
                if args.rank.lower() == "default":
                    state["unlockRanks"].pop(key, None)
                else:
                    state["unlockRanks"][key] = int(args.rank)
            if args.row is not None:
                if args.row.lower() == "auto":
                    state["treeRows"].pop(key, None)
                else:
                    state["treeRows"][key] = int(args.row)
            rule = dict(state["rules"].get(key, {}))
            if args.requires is not None:
                rule["requires"] = _ids(args.requires)
            if args.mode is not None:
                rule["mode"] = args.mode
            if args.excludes is not None:
                rule["excludes"] = _ids(args.excludes)
            if args.min_picks is not None:
                rule["minPicks"] = args.min_picks
            if rule.get("mode") and not rule.get("requires"):
                rule.pop("mode")
            state["rules"][key] = rule
        elif args.cmd == "add":
            spec, branch = plan_ability(commanders, args.name.strip(), args.effect, args.bonus, args.branch,
                                        args.mode, args.flagship, args.description)
            spec.pop("effect")
            new_abilities = [spec]
            state["branches"][branch].append(spec["id"])
            state["unlockRanks"][str(spec["id"])] = args.rank
        elif args.cmd == "tiers":
            aid = _ability(commanders, args.ability)
            bonuses = [float(v) for v in args.bonus.split(",")] if args.bonus else None
            new_abilities, rules, branches, ranks = ctree.make_tiers(
                commanders, {int(k): v for k, v in state["rules"].items()}, aid, args.count,
                bonuses, args.rank_step, args.name)
            state["rules"] = {str(k): v for k, v in rules.items()}
            state["branches"] = branches
            state["unlockRanks"].update({str(k): v for k, v in ranks.items()})
        print(_report(_save(project, state, new_abilities)))
        return 0
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
