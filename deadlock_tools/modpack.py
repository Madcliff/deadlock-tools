"""Versioned packages for staging whole-file Deadlock mods."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import shutil
import tempfile
import zipfile
import zlib


MAX_FILES = 1024
MAX_BYTES = 512 * 1024 * 1024
HASH = re.compile(r"[0-9a-f]{64}")
WINDOWS_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", re.IGNORECASE | re.ASCII)
DATA_PATH = re.compile(
    r"(?:level[0-9]+(?:\.resS)?|(?:globalgamemanagers|resources|sharedassets[0-9]+)"
    r"(?:\.assets)?(?:\.resS|\.resource)?|Managed/Assembly-CSharp\.dll|"
    r"StreamingAssets/[A-Za-z0-9_][A-Za-z0-9_.-]*)",
    re.ASCII,
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def target(root, name):
    if not isinstance(name, str) or not DATA_PATH.fullmatch(name) or name.endswith("."):
        raise ValueError(f"Unsupported game-data path: {name!r}")
    if WINDOWS_DEVICE.fullmatch(name.rsplit("/", 1)[-1].partition(".")[0]):
        raise ValueError(f"Reserved game-data path: {name}")
    path = root / name
    if path.is_symlink() or path.parent.is_symlink() or path.resolve() != root / name:
        raise ValueError(f"Linked package path: {name}")
    return path


def stream_hash(stream):
    sha = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        sha.update(block)
    return sha.hexdigest()


def current_hash(path):
    try:
        mode = path.stat().st_mode
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(mode):
        raise ValueError(f"Expected a regular file: {path}")
    with path.open("rb") as stream:
        return stream_hash(stream)


def source_path(project, name):
    directory, _, filename = name.rpartition("/")
    if directory == "Managed":
        return Path(project.dll)
    if directory == "StreamingAssets" and project.bundles:
        return Path(project.bundles) / filename
    levels = Path(project.levels)
    return (levels if levels.is_dir() else levels.parent) / name


def package_path(value):
    path = Path(value).expanduser().absolute()
    if path.suffix.lower() != ".deadlockmod":
        raise ValueError("Use a .deadlockmod package path.")
    return path


def export(project, archive, name, version, baseline=None):
    archive = package_path(archive)
    if not all(isinstance(value, str) and 0 < len(value.strip()) <= 128 for value in (name, version)):
        raise ValueError("Enter a mod name and version of up to 128 characters each.")
    root = Path(project.game_data).resolve()
    if archive.resolve().is_relative_to(root):
        raise ValueError("Save the package outside the work tree's BSG_Data folder.")
    base = Path(baseline).expanduser().resolve() if baseline else None
    if base is not None and (not base.is_dir() or base == root or not (base / "Managed/Assembly-CSharp.dll").is_file()):
        raise ValueError("Baseline must be a separate BSG_Data folder containing Managed/Assembly-CSharp.dll.")
    entries = []
    size = 0
    seen = set()
    with project.lock, tempfile.TemporaryDirectory(dir=archive.parent) as temporary:
        candidate = Path(temporary) / archive.name
        with zipfile.ZipFile(candidate, "w", zipfile.ZIP_DEFLATED) as output:
            for path in sorted(root.rglob("*")):
                if path.is_dir():
                    continue
                relative = path.relative_to(root).as_posix()
                path = target(root, relative)
                key = relative.casefold()
                if key in seen:
                    raise ValueError(f"Duplicate game-data path: {relative}")
                seen.add(key)
                info = path.stat()
                if not stat.S_ISREG(info.st_mode):
                    raise ValueError(f"Expected a regular file: {path}")
                size += info.st_size
                if size > MAX_BYTES or len(entries) >= MAX_FILES:
                    raise ValueError("Staged mod exceeds the package size or file-count limit.")
                payload = path.read_bytes()
                base_path = target(base, relative) if base else source_path(project, relative)
                entries.append({"path": relative, "sha256": digest(payload), "base_sha256": current_hash(base_path)})
                output.writestr("files/" + relative, payload)
            if not entries:
                raise ValueError("The work tree has no staged files to export.")
            manifest = {"format": 1, "name": name.strip(), "version": version.strip(), "files": entries}
            output.writestr("manifest.json", json.dumps(manifest, indent=2))
        # Exclusive creation keeps a separately saved package intact.
        with archive.open("xb") as stream:
            try:
                with candidate.open("rb") as source:
                    shutil.copyfileobj(source, stream)
            except BaseException:
                stream.close()
                archive.unlink()
                raise
    return {"archive": str(archive), "files": len(entries)}


def ship_stat_diff(original, payload):
    from deadlock_tools.editor import READONLY, SIMPLE

    if len(original.buf) != len(payload):
        return None
    reconstructed = bytearray(original.buf)
    fields = []
    for ship in original.ships:
        for name, (offset, code) in ship["_off"].items():
            if name in READONLY or code not in SIMPLE or not isinstance(ship[name], (int, float)):
                continue
            size = 1 if SIMPLE[code] == "bool" else 4
            start = original.base + offset
            before = original.buf[start:start + size]
            after = payload[start:start + size]
            if before == after:
                continue
            reconstructed[start:start + size] = after
            fields.append((ship, name, code, before, after))

    return fields if reconstructed == payload else None


def apply_ship_stats(current, fields):
    rows = {ship["id"]: ship for ship in current.ships}
    if len(rows) != len(current.ships):
        return None, "Destination ship IDs are ambiguous."
    changes = []
    for ship, name, code, before, after in fields:
        row = rows.get(ship["id"])
        field = row["_off"].get(name) if row and row["name"] == ship["name"] else None
        label = f'{ship["name"]}.{name}'
        if not field or field[1] != code:
            return None, f"Missing or incompatible destination field: {label}"
        start = current.base + field[0]
        end = start + len(before)
        live = current.buf[start:end]
        if live == after:
            continue
        if live != before:
            return None, f"Both mods changed {label}."
        current.buf[start:end] = after
        changes.append(label)
    return bytes(current.buf), ", ".join(changes)


def merge_ship_stats(project, baseline, staged, payload):
    """Apply scalar deltas to the other version regardless of import order."""
    from deadlock_tools import shipdb

    def read(path):
        return shipdb.Db(project.dll, path, project.S)

    try:
        original = read(baseline)
        staged_data = staged.read_bytes()
        fields = ship_stat_diff(original, payload)
        if fields is not None:
            current = read(staged)
        else:
            with tempfile.TemporaryDirectory(prefix="deadlock-mod-level-") as directory:
                incoming = Path(directory) / staged.name
                incoming.write_bytes(payload)
                current = read(incoming)
            fields = ship_stat_diff(original, staged_data)
            if fields is None:
                # Recognize a structural package already present with additional
                # scalar edits, while still rejecting edits to its own fields.
                extra = ship_stat_diff(current, staged_data)
                if extra is not None:
                    original_rows = {ship["id"]: ship for ship in original.ships}
                    for ship, name, code, before, _after in extra:
                        row = original_rows.get(ship["id"])
                        field = row["_off"].get(name) if row and row["name"] == ship["name"] else None
                        start = original.base + field[0] if field else 0
                        if not field or field[1] != code or original.buf[start:start + len(before)] != before:
                            return None, f'Both mods changed {ship["name"]}.{name}.'
                    return b"", ""
                return None, "Both versions change data outside editable ship stats."
        merged, detail = apply_ship_stats(current, fields)
    except (SystemExit, ValueError, LookupError, struct.error):
        return None, "Could not read the ship table in both versions."
    return (b"" if merged == staged_data else merged), detail


def inspect(project, archive, apply=False, expected=None):
    root = Path(project.game_data).resolve()
    archive = package_path(archive)
    with project.lock, archive.open("rb") as stream, zipfile.ZipFile(stream) as package:
        stream.seek(0)
        archive_hash = stream_hash(stream)
        snapshot = [(str(root), archive_hash)]
        infos = package.infolist()
        names = {item.filename for item in infos}
        if (len(names) != len(infos) or len(infos) > MAX_FILES + 1 or
                sum(item.file_size for item in infos if item.filename != "manifest.json") > MAX_BYTES or
                "manifest.json" not in names or package.getinfo("manifest.json").file_size > 1024 * 1024):
            raise ValueError("Invalid package inventory or size.")
        manifest = json.loads(package.read("manifest.json"))
        if not isinstance(manifest, dict) or type(manifest.get("format")) is not int or manifest["format"] != 1:
            raise ValueError("Unsupported package format.")
        if not all(isinstance(manifest.get(key), str) and 0 < len(manifest[key].strip()) <= 128 for key in ("name", "version")):
            raise ValueError("Missing or invalid mod name or version.")
        entries = manifest.get("files")
        if not isinstance(entries, list) or not 0 < len(entries) <= MAX_FILES:
            raise ValueError("Invalid manifest file list.")
        outputs, status, seen = [], [], set()
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("Invalid manifest file record.")
            name = entry.get("path")
            destination = target(root, name)
            key = name.casefold()
            member = "files/" + name
            if key in seen or member not in names:
                raise ValueError(f"Duplicate or missing payload: {name}")
            seen.add(key)
            names.remove(member)
            new = entry.get("sha256")
            if "base_sha256" not in entry:
                raise ValueError(f"Missing baseline hash: {name}")
            base = entry["base_sha256"]
            if not isinstance(new, str) or not HASH.fullmatch(new) or (
                base is not None and (not isinstance(base, str) or not HASH.fullmatch(base))
            ):
                raise ValueError(f"Invalid content hash: {name}")
            payload = package.read(member)
            if digest(payload) != new:
                raise ValueError(f"Payload checksum mismatch: {name}")
            source = source_path(project, name)
            if source.resolve() == destination:
                raise ValueError(f"Source and work file are the same: {name}")
            live = current_hash(source)
            staged = current_hash(destination)
            snapshot.append((name, live, staged))
            effective = live if staged is None else staged
            detail = None
            if effective == new and live in (base, new):
                state = "already present"
            elif live == base and base is not None and staged not in (None, base) and re.fullmatch(r"level[0-9]+", name):
                merged, detail = merge_ship_stats(project, source, destination, payload)
                if merged is None:
                    state = "conflict"
                elif not merged:
                    state = "already present"
                else:
                    state = "merge"
                    if apply:
                        outputs.append((merged, str(destination)))
            elif live not in (base, new) or effective not in (base, new):
                state = "conflict"
            else:
                state = "stage"
                if apply:
                    outputs.append((payload, str(destination)))
            status.append({"path": name, "status": state, "detail": detail})
        if names != {"manifest.json"}:
            raise ValueError("Package contains undeclared files.")
        fingerprint = digest(json.dumps(snapshot, separators=(",", ":")).encode())
        if expected is not None and fingerprint != expected:
            raise ValueError("The package, source files or work tree changed. Preview it again.")
        conflicts = sum(row["status"] == "conflict" for row in status)
        result = {"name": manifest["name"], "version": manifest["version"], "files": status,
                  "conflicts": conflicts, "fingerprint": fingerprint}
        if apply:
            if conflicts:
                raise ValueError("Package conflicts with the current game data or work tree. Preview it again.")
            result["backup"] = project._promote(outputs, "mod-import") if outputs else None
            result["staged"] = len(outputs)
            project._view = None
        return result


def main():
    from deadlock_tools import editor

    parser = argparse.ArgumentParser(prog="deadlock mod", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("export", "preview", "import"):
        command = commands.add_parser(action)
        command.add_argument("archive")
        if action == "import":
            command.add_argument("--fingerprint", help="require the fingerprint returned by preview")
        if action == "export":
            command.add_argument("--name", required=True)
            command.add_argument("--version", default="1.0")
            command.add_argument("--baseline", help="clean source BSG_Data folder")
    args = parser.parse_args()
    try:
        editor.configure(editor.load_cfg(), save=False)
        project = editor.STATE["P"]
        if args.action == "export":
            result = export(project, args.archive, args.name, args.version, args.baseline)
        else:
            result = inspect(project, args.archive, apply=args.action == "import",
                             expected=getattr(args, "fingerprint", None))
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, zlib.error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
