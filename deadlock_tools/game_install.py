"""deadlock install: put the work folder's files into the game, and take them out again.

  python -m deadlock_tools install --check     what would change in the game
  python -m deadlock_tools install             install; the files it replaces are kept
  python -m deadlock_tools install --undo      put back what the last install replaced

It installs every edited file in the work folder's BSG_Data, because they belong together: missions, campaigns, ships and
squadrons share the same tables, and those need the matching DLL. Files the game has and the work folder does not are left
alone. The game folder is `game` in deadlock.json; without it, the configured level folder if that is inside the game.
"""
import argparse
import datetime
import filecmp
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

from deadlock_tools import config

EXE = "BSG.exe"
RECORD = "install.json"
PREFIX = "install-"                      # one folder for each install, in the backups folder. It holds game files, not work files


def data_folder(path):
    """the BSG_Data of a game installation, from the path of either; refuses anything that is not a game that can start"""
    path = os.path.realpath(os.path.expanduser(path)) if path else ""
    inner = os.path.join(path, "BSG_Data")
    path = inner if path and os.path.isdir(inner) else path
    if not path or not all(os.path.exists(os.path.join(path, *p)) for p in (("globalgamemanagers",), ("Managed", "Assembly-CSharp.dll"), ("StreamingAssets",))) \
            or not os.path.isfile(os.path.join(os.path.dirname(path), EXE)):
        raise ValueError("%s is not the game: choose the folder that holds %s and BSG_Data" % (path or "the game folder", EXE))
    return path


def find_game(setting, levels):
    """(BSG_Data path, "") or ("", why there is none)"""
    try:
        return data_folder(setting or (levels if os.path.isdir(levels or "") else os.path.dirname(levels or ""))), ""
    except ValueError as error:
        return "", str(error) if setting else "Choose the game folder first: the one that holds %s." % EXE


def running():
    """is the game open? A file it has loaded must not change under it"""
    if os.name == "nt":
        try:
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + EXE, "/NH"], capture_output=True, text=True, timeout=20,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout or ""
        except (OSError, subprocess.SubprocessError):
            return False
        return EXE.lower() in out.lower()
    try:
        numbers = [name for name in os.listdir("/proc") if name.isdigit()]
    except OSError:
        return False
    for number in numbers:
        try:
            with open("/proc/%s/cmdline" % number, "rb") as stream:
                command = stream.read().split(b"\0")[0]
        except OSError:
            continue
        if command.replace(b"\\", b"/").split(b"/")[-1].lower() == EXE.lower().encode():
            return True
    return False


def _hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _place(source, target):
    """copy source over target in one step, so that the game never has half a file; returns the hash of what is there now"""
    handle, temporary = tempfile.mkstemp(dir=os.path.dirname(target), prefix=".deadlock-")
    os.close(handle)
    try:
        shutil.copyfile(source, temporary)
        shutil.copymode(target if os.path.exists(target) else source, temporary)
        with open(temporary, "rb+") as stream:
            os.fsync(stream.fileno())
        wanted, got = _hash(source), _hash(temporary)
        if wanted != got:
            raise OSError("%s was not copied correctly" % os.path.basename(target))
        os.replace(temporary, target)
        return got
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _inside(path, folder):
    try:
        return os.path.commonpath([path, folder]) == folder
    except ValueError:                                           # different drives
        return False


class Installer:
    def __init__(self, work, game, backups):
        """work: the work folder, game: the game's BSG_Data, backups: the backups folder"""
        self.source, self.game, self.root = os.path.join(os.path.realpath(work), "BSG_Data"), data_folder(game), os.path.realpath(backups)
        for path in (os.path.realpath(work), self.root):
            if _inside(path, self.game) or _inside(self.game, path):
                raise ValueError("%s and the game folder can't be inside one another" % path)

    def files(self):
        """[(name relative to BSG_Data, in the game already: "new", "changed" or "same")]"""
        out = []
        for folder, folders, names in os.walk(self.source):
            folders[:] = sorted(name for name in folders if not name.startswith("."))
            for name in sorted(names):
                if name.startswith("."):
                    continue
                path = os.path.join(folder, name)
                relative = os.path.relpath(path, self.source)
                target = os.path.join(self.game, relative)
                state = "new" if not os.path.lexists(target) else "same" if filecmp.cmp(path, target, shallow=False) else "changed"
                out.append((relative.replace(os.sep, "/"), state))
        return out

    def records(self):
        """the installs into this game that are still in it, oldest first: [(folder, record)]"""
        out = []
        for name in os.listdir(self.root) if os.path.isdir(self.root) else ():
            if not name.startswith(PREFIX):
                continue
            try:
                with open(os.path.join(self.root, name, RECORD), encoding="utf-8") as stream:
                    record = json.load(stream)
            except (OSError, ValueError):
                continue
            if record["state"] != "undone" and os.path.realpath(record["game"]) == self.game:
                out.append((os.path.join(self.root, name), record))
        return sorted(out, key=lambda item: item[1]["number"])

    def status(self):
        files, records = self.files(), self.records()
        last = records[-1][1] if records else None
        return {"game": self.game, "files": [{"name": name, "state": state} for name, state in files if state != "same"], "same": sum(s == "same" for _n, s in files),
                "last": last and {"time": last["time"], "files": len(last["files"])}, "running": running()}

    def _target(self, name):
        target = os.path.join(self.game, *name.split("/"))
        if not _inside(os.path.realpath(os.path.dirname(target)), self.game) or os.path.realpath(target) != target and os.path.lexists(target):
            raise ValueError("%s leads outside the game folder" % name)
        return target

    def _write(self, folder, record):
        path = os.path.join(folder, RECORD)
        with open(path + ".new", "w", encoding="utf-8") as stream:
            json.dump(record, stream, indent=1)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(path + ".new", path)

    def install(self):
        """copy what differs into the game. All or nothing. Returns (names, folder with the replaced files)"""
        if running():
            raise ValueError("the game is running; close it first")
        wanted = [(name, state) for name, state in self.files() if state != "same"]
        if not wanted:
            return [], None
        records = self.records()
        targets = {name: self._target(name) for name, _state in wanted}
        sizes = {name: os.path.getsize(targets[name]) for name, state in wanted if state == "changed"}
        os.makedirs(self.root, exist_ok=True)
        spare = 50 << 20
        for path, need in ((self.root, sum(sizes.values())), (self.game, sum(os.path.getsize(os.path.join(self.source, name)) for name, _s in wanted))):
            if shutil.disk_usage(path).free < need + spare:
                raise ValueError("not enough disk space at %s: %d MB needed" % (path, (need + spare) >> 20))
        now = datetime.datetime.now()
        folder = tempfile.mkdtemp(prefix=PREFIX + now.strftime("%Y%m%d-%H%M%S-"), dir=self.root)
        record = {"game": self.game, "time": now.strftime("%Y-%m-%d %H:%M"), "number": records[-1][1]["number"] + 1 if records else 1, "state": "started", "files": []}
        for name, state in wanted:
            entry = {"name": name, "before": None, "after": _hash(os.path.join(self.source, name))}
            if state == "changed":
                kept = os.path.join(folder, "BSG_Data", *name.split("/"))
                os.makedirs(os.path.dirname(kept), exist_ok=True)
                shutil.copy2(targets[name], kept)
                entry["before"] = _hash(targets[name])
                if _hash(kept) != entry["before"]:
                    shutil.rmtree(folder)
                    raise ValueError("%s could not be backed up; nothing was installed" % name)
            record["files"].append(entry)
        self._write(folder, record)                              # before the first change, so that undo also works after a crash
        done = []
        try:
            for entry in record["files"]:
                os.makedirs(os.path.dirname(targets[entry["name"]]), exist_ok=True)
                done.append(entry)
                if _place(os.path.join(self.source, entry["name"]), targets[entry["name"]]) != entry["after"]:
                    raise ValueError("%s changed while it was being installed; try again" % entry["name"])
            record["state"] = "installed"
            self._write(folder, record)
        except BaseException as error:
            self._restore(folder, done)
            record["state"] = "undone"
            self._write(folder, record)
            if isinstance(error, OSError):
                raise ValueError("could not install, so the game was put back as it was: %s" % error) from error
            raise
        return [entry["name"] for entry in record["files"]], folder

    def _restore(self, folder, entries):
        for entry in reversed(entries):
            target = self._target(entry["name"])
            if entry["before"] is None:
                if os.path.exists(target):
                    os.unlink(target)
            elif not os.path.exists(target) or _hash(target) != entry["before"]:
                _place(os.path.join(folder, "BSG_Data", *entry["name"].split("/")), target)

    def undo(self):
        """put back what the last install replaced and remove what it added. Returns (names, time of that install)"""
        if running():
            raise ValueError("the game is running; close it first")
        records = self.records()
        if not records:
            raise ValueError("there is no install to undo in this game folder")
        folder, record = records[-1]
        strange = []
        for entry in record["files"]:
            target = self._target(entry["name"])
            now = _hash(target) if os.path.exists(target) else None
            if now not in (entry["before"], entry["after"]):
                strange.append(entry["name"])
            kept = os.path.join(folder, "BSG_Data", *entry["name"].split("/"))
            if entry["before"] and now != entry["before"] and (not os.path.isfile(kept) or _hash(kept) != entry["before"]):
                raise ValueError("the kept copy of %s is missing or damaged in %s; nothing was changed" % (entry["name"], folder))
        if strange:
            raise ValueError("something else changed these files since the install, so nothing was undone: %s. The files from before are in %s" % (", ".join(strange), folder))
        self._restore(folder, record["files"])
        record["state"] = "undone"
        self._write(folder, record)
        return [entry["name"] for entry in record["files"]], record["time"]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="deadlock install", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    config.add_path_args(ap, "game", "levels", "work", "backups")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="only show what would change")
    group.add_argument("--undo", action="store_true", help="put back what the last install replaced; repeat for the one before")
    ap.add_argument("--json", action="store_true", help="with --check: machine-readable")
    args = ap.parse_args(argv)
    try:
        work = config.setting("work", args.work)
        game, why = find_game(config.setting("game", args.game, required=False), config.setting("levels", args.levels, required=False))
        if not game:
            raise ValueError(why + " Pass --game PATH, or save it with:  python -m deadlock_tools config --game PATH" if "first" in why else why)
        installer = Installer(work, game, config.backups_root(work, args.backups))
        if args.undo:
            names, when = installer.undo()
            print("undid the install of %s: %d files" % (when, len(names)))
        elif args.check:
            status = installer.status()
            if args.json:
                print(json.dumps(status, indent=2))
                return 0
            print("game: %s" % status["game"])
            for row in status["files"]:
                print("  %-8s %s" % (row["state"], row["name"]))
            print("%d files to install, %d already in the game" % (len(status["files"]), status["same"]))
            print("last install: %(time)s, %(files)d files" % status["last"] if status["last"] else "no install to undo")
        else:
            names, folder = installer.install()
            print("installed %d files in %s: %s\nthe replaced files are in %s" % (len(names), game, ", ".join(names), folder) if names
                  else "the game already has every file of the work folder")
    except (ValueError, OSError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
