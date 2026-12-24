"""deadlock backups: undo saves from the copies in the backups folder (the Backups tab of the editor).

  list [--all] [--json]         the saves that can be undone, newest first
  show BACKUP [--later]         what a restore would do, without doing it
  restore BACKUP [--later]      put the files back as they were before that save

BACKUP is a name from `list`, or a part of one that fits only one backup. A restore changes only the files of that save.
Newer saves of the same files are undone with it. --later undoes that save and every newer one, so the whole work folder
is as it was before. A restore is a save too: it makes a backup, so it can be undone the same way.

Not listed: folders the editor did not make, and saves made in a terminal by commands that keep no backup.
"""
import argparse
import datetime
import json
import os
import re
import sys
from time import time as now

MANIFEST = "backup.json"
LABELS = {
    "armaments": "Armaments", "balance": "Game balance", "bays": "Weapon layout: squadron bays",
    "bundle-encrypt": "Bundle conversion", "bundle-import": "Bundle import", "bundle-save": "Ship bundle",
    "campaign": "Campaign", "campaign-delete": "Campaign deleted", "commander-editor": "Commanders",
    "dll-patch": "DLL patches", "dll-revert": "DLL patches reverted", "editor-update": "DLL and UI update",
    "enemy-fleets": "Enemy fleets", "fleet-limits": "Fleet limits", "jamming": "Jamming effects",
    "localisation": "Localisation", "mechanics": "Mechanics", "mission": "Mission", "mission-copy": "Mission copy",
    "mod-import": "Mod package import", "munition-combat": "Munition combat stats", "munition-type": "New munition",
    "restore": "Restored backup", "ship-clone": "Ship copy", "ship-levels": "Ship stats",
    "squadron-allocations": "Squadron allocations", "squadron-bays": "Squadron bays", "squadron-type": "New squadron type",
    "squadrons": "Squadrons",
}
NAME = re.compile(r"(?P<label>.+?)-(?P<stamp>\d{8}-\d{6})(?:-.*)?$")
WORK_PARTS = ("BSG_Data/", ".deadlock-tools/")
GAME_INSTALLS = "game-installs"                       # game files replaced by an install; not work-folder saves


def describe(label):
    return LABELS.get(label) or ("Database: " + label[9:] if label.startswith("database-") else label)


def work_path(project, target):
    """a target as the manifest names it: relative to the work folder, or absolute outside it"""
    target = os.path.abspath(target)
    try:
        inside = os.path.commonpath([target, project.work]) == project.work
    except ValueError:                                                  # another drive on Windows
        inside = False
    return os.path.relpath(target, project.work).replace(os.sep, "/") if inside else target


def write_manifest(project, root, label, targets, backups):
    """record what a save replaces (`backups`: target -> its copy) and creates (the other targets)"""
    files = [{"path": work_path(project, target),
              "copy": os.path.relpath(backups[target], root).replace(os.sep, "/") if target in backups else None}
             for target in dict.fromkeys(targets)]
    with open(os.path.join(root, MANIFEST), "w", encoding="utf-8") as stream:
        json.dump({"version": 1, "label": label, "time": now(), "files": files}, stream, indent=1)


def _inside(root, path):
    """root/path, refusing a path that leaves root"""
    full = os.path.normpath(os.path.join(root, *path.split("/")))
    if os.path.isabs(path) or os.path.commonpath([full, root]) != root or full == root:
        raise ValueError("unexpected path %r" % path)
    return full


def _read(project, name):
    """one backup as {name, label, title, time, files: [(target, copy or None)]}, or None if the editor did not make it"""
    root = os.path.join(project.backups, name)
    match = NAME.match(name)
    try:
        if os.path.isfile(os.path.join(root, MANIFEST)):
            with open(os.path.join(root, MANIFEST), encoding="utf-8") as stream:
                data = json.load(stream)
            if data["version"] != 1:
                return None
            label, time = str(data["label"]), float(data["time"])
            files = [(row["path"] if os.path.isabs(row["path"]) else _inside(project.work, row["path"]),
                      _inside(root, row["copy"]) if row["copy"] else None) for row in data["files"]]
        else:                                                           # made before backups had a manifest
            if not match or not (match["label"] in LABELS or match["label"].startswith("database-")):
                return None
            label, time = match["label"], datetime.datetime.strptime(match["stamp"], "%Y%m%d-%H%M%S").timestamp()
            paths = [os.path.relpath(os.path.join(folder, file), root).replace(os.sep, "/")
                     for folder, _dirs, found in os.walk(root) for file in found]
            if not paths or not all(path.startswith(WORK_PARTS) for path in paths):
                return None                                             # where the files belong is not known
            files = [(_inside(project.work, path), _inside(root, path)) for path in sorted(paths)]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not files or any(copy and not os.path.isfile(copy) for _target, copy in files):
        return None
    return {"name": name, "label": label, "title": describe(label), "time": time, "files": files}


def load(project):
    """(the restorable backups, newest first; the number of other folders in the backups folder)"""
    try:
        names = [entry.name for entry in os.scandir(project.backups) if entry.is_dir() and entry.name != GAME_INSTALLS]
    except FileNotFoundError:
        return [], 0
    found = [backup for backup in map(lambda name: _read(project, name), names) if backup]
    return sorted(found, key=lambda b: (b["time"], b["name"]), reverse=True), len(names) - len(found)


def find(saves, text):
    matches = [b for b in saves if b["name"] == text] or [b for b in saves if text and text in b["name"]]
    if len(matches) != 1:
        raise ValueError("%s backup %r; see `backups list`" % ("more than one" if matches else "unknown", text))
    return matches[0]


def plan(project, saves, chosen, later=False):
    """what restoring does: files put back, files removed (the save created them), and the newer saves undone"""
    newer = saves[:saves.index(chosen)]
    state = {}
    for backup in (newer if later else []) + [chosen]:                  # newest first: the oldest copy wins
        state.update(backup["files"])
    undone = newer if later else [b for b in newer if any(target in state for target, _copy in b["files"])]
    return {"put_back": [(t, c) for t, c in state.items() if c], "remove": [t for t, c in state.items() if not c and os.path.isfile(t)],
            "undone": undone}


def summary(project, chosen, steps):
    return {"name": chosen["name"], "title": chosen["title"], "time": chosen["time"],
            "putBack": [work_path(project, t) for t, _c in steps["put_back"]],
            "remove": [work_path(project, t) for t in steps["remove"]],
            "undone": [{key: b[key] for key in ("name", "title", "time")} for b in steps["undone"]]}


def overview(project):
    saves, other = load(project)
    return {"folder": project.backups, "other": other, "backups": [
        {"name": b["name"], "title": b["title"], "time": b["time"],
         "replaced": [work_path(project, t) for t, c in b["files"] if c],
         "created": [work_path(project, t) for t, c in b["files"] if not c]} for b in saves]}


def preview(project, name, later=False):
    saves, _other = load(project)
    chosen = find(saves, name)
    return summary(project, chosen, plan(project, saves, chosen, later))


def restore(project, name, later=False, expected=None):
    """undo a save. `expected` is the preview the person agreed to; a save made since then stops the restore."""
    with project.lock:
        saves, _other = load(project)
        chosen = find(saves, name)
        steps = plan(project, saves, chosen, later)
        result = summary(project, chosen, steps)
        if expected is not None and expected != result:
            raise ValueError("The work folder or its backups changed. Look at the restore again.")
        outputs = []
        for target, copy in steps["put_back"]:
            with open(copy, "rb") as stream:
                outputs.append((stream.read(), target))
        result["backup"] = project._promote(outputs, "restore", steps["remove"]) if outputs or steps["remove"] else None
        project._view = project._fleet_icons = None
    return result


def _when(time):
    return datetime.datetime.fromtimestamp(time).strftime("%Y-%m-%d %H:%M:%S")


def main(argv=None):
    from deadlock_tools.commander_cli import _project
    ap = argparse.ArgumentParser(prog="deadlock backups", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in ("levels", "dll", "bundles", "work"):
        ap.add_argument("--" + key, help="override the saved %s path" % key)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list", help="list the saves that can be undone")
    p.add_argument("--all", action="store_true", help="every backup (default: the newest 20)")
    p.add_argument("--json", action="store_true")
    for name, text in (("show", "show what a restore would do"), ("restore", "undo a save")):
        p = sub.add_parser(name, help=text)
        p.add_argument("backup")
        p.add_argument("--later", action="store_true", help="undo every newer save too")
    args = ap.parse_args(argv)
    try:
        project = _project(args)
        if args.cmd == "list":
            data = overview(project)
            if args.json:
                print(json.dumps(data, indent=2))
                return 0
            shown = data["backups"] if args.all else data["backups"][:20]
            for b in shown:
                print("%s  %-28s %3d file(s)  %s" % (_when(b["time"]), b["title"], len(b["replaced"]) + len(b["created"]), b["name"]))
            if len(shown) < len(data["backups"]):
                print("%d older; add --all to see them" % (len(data["backups"]) - len(shown)))
            if not shown:
                print("no saves to undo in " + data["folder"])
            return 0
        if args.cmd == "show":
            result = preview(project, args.backup, args.later)
        else:
            result = restore(project, args.backup, args.later)
        done = args.cmd == "restore"
        print("%s: %s, saved %s" % ("restored" if done else "would restore", result["title"], _when(result["time"])))
        for path in result["putBack"]:
            print("  %s %s" % ("put back" if done else "put back:", path))
        for path in result["remove"]:
            print("  %s %s" % ("removed" if done else "remove:", path))
        for b in result["undone"]:
            print("  %s newer save: %s, %s" % ("undid" if done else "undoes", b["title"], _when(b["time"])))
        if done and result["backup"]:
            print("backup: " + result["backup"])
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
