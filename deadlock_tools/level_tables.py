"""Read, edit and write back a whole level-data table (one MonoBehaviour) through the DLL's field layout.

shipdb.Reader parses a component into plain dicts and lists. `pack` is its mirror: it turns such a tree back into
bytes, so an edit can add or remove list entries without any offset arithmetic. Nothing is written unless the
untouched table packs back to exactly the bytes it was read from, and every edited table is read again and compared.

The same table can sit in several level files, each with its own copy (docs/game/engine-scenes.md), so `edit_all`
applies one edit to every copy.
"""
import copy
import math
import os
import struct

from deadlock_tools import shipdb as sd

# the scenes with computer fleets, campaign balance or battle rules: war rooms, battles, skirmish and survival
TABLE_LEVELS = ("level5", "level6", "level7", "level8", "level9", "level85")
HEADER = 32                              # GameObject, enabled, script and (empty) name of a MonoBehaviour
_FORMATS = {0x02: "<B", 0x03: "<H", 0x04: "<b", 0x05: "<B", 0x06: "<h", 0x07: "<H", 0x08: "<i", 0x09: "<I",
            0x0a: "<q", 0x0b: "<Q", 0x0c: "<f", 0x0d: "<d"}
_RAW_STRUCTS = ("Color32", "LayerMask", "Vector2Int", "Vector3Int")


class Writer(sd.Reader):
    """shipdb.Reader backwards: the same walk over the type signatures, appending to `out`"""

    def __init__(self, schema):
        super().__init__(schema, b"")
        self.out = bytearray()

    def _pad(self):
        self.out += b"\0" * (-len(self.out) % 4)

    def put(self, sig, i, value):
        code = sig[i]
        i += 1
        if code in _FORMATS:
            self.out += struct.pack(_FORMATS[code], value)
            self._pad()
            return i
        if code == 0x0e:
            raw = value.encode("utf-8")
            self.out += struct.pack("<i", len(raw)) + raw
            self._pad()
            return i
        if code == 0x13:
            self.put(self.ctx[sig[i]], 0, value)
            return i + 1
        if code == 0x1d:
            self.out += struct.pack("<i", len(value))
            for item in value:
                self.put(sig, i, item)
            return self.skip(sig, i)[1]
        if code == 0x15:
            _tag, _idx, i = self.token(sig, i + 1)
            count = sig[i]
            i += 1
            self.out += struct.pack("<i", len(value))
            for item in value:
                self.put(sig, i, item)
            for _ in range(count):
                _, i = self.skip(sig, i)
            return i
        if code in (0x11, 0x12):
            tag, idx, i = self.token(sig, i)
            self._put_named(tag, idx, value)
            return i
        raise ValueError("unsupported sig element 0x%x" % code)

    def _put_named(self, tag, idx, value):
        schema = self.s
        if tag == 0:
            root = self.root(idx - 1)
            if root == "System.Enum":
                self.out += struct.pack("<i", value)
                return
            if root in ("System.ValueType", "System.Object"):
                self.put_obj(idx - 1, value)
                return
        elif tag == 1:
            name = schema.m.s(schema.tr[idx - 1][1])
            if name in sd.STRUCTS:
                self.out += bytes.fromhex(value) if name in _RAW_STRUCTS else struct.pack("<%df" % len(value), *value)
                return
        self.out += struct.pack("<iq", *value[1])                 # ("PPtr", (file, path id))

    def put_obj(self, ti, value, ctx=()):
        for name, sig, context in self.s.fields(ti, ctx):
            saved, self.ctx = self.ctx, context
            self.put(sig, 1, value[name])
            self.ctx = saved


def pack(S, typedef, tree):
    writer = Writer(S)
    writer.put_obj(S.typedef_index(typedef), tree)
    return bytes(writer.out)


def plain(value):
    """a deep copy without the reader's offsets"""
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items() if k != "_off"}
    return [plain(v) for v in value] if isinstance(value, list) else value


def _equal(a, b):
    """compare two trees; numbers are compared as 32-bit floats, the precision the file has"""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return struct.pack("<f", a) == struct.pack("<f", b)
    return a == b


def _script_objects(data):
    return [(pid, off, size) for pid, off, size, cid, _e in sd.read_objects(data) if cid == 114]


def find(S, data, typedef, accept=lambda tree: True):
    """(path id, offset, size, tree) of the table in one level file, or None. A component is only recognised when its
    whole length parses as `typedef` and packs back to the same bytes."""
    ti = S.typedef_index(typedef)
    for pid, off, size in _script_objects(data):
        body = bytes(data[off:off + size])
        reader = sd.Reader(S, body, HEADER)
        try:
            tree = reader.obj(ti)
        except Exception:
            continue
        if reader.p != size:
            continue
        tree = plain(tree)
        if accept(tree) and pack(S, typedef, tree) == body[HEADER:]:
            return pid, off, size, tree
    return None


def edit_all(S, levels, typedef, change, accept=lambda tree: True):
    """run change(tree) on every copy of the table. Returns {file: new bytes} for the files that changed.

    `change` edits the tree in place. Each result is parsed again and compared with the edited tree."""
    out, seen = {}, 0
    for name, data in levels.items():
        found = find(S, data, typedef, accept)
        if not found:
            continue
        seen += 1
        pid, _off, _size, tree = found
        edited = copy.deepcopy(tree)
        change(edited)
        if not _equal(edited, tree):
            out[name] = replace(S, data, typedef, {pid: edited}, name)
    if not seen:
        raise ValueError("no level file here holds %s" % typedef)
    return out


def replace(S, data, typedef, trees, name="level file"):
    """new level-file bytes with {path id: tree} written into its components, each read back and compared"""
    result = bytearray(data)
    bodies = {}
    for pid, tree in trees.items():
        off, size = next((o, s) for p, o, s in _script_objects(result) if p == pid)
        body = bodies[pid] = bytes(result[off:off + HEADER]) + pack(S, typedef, tree)
        if len(body) == size:
            result[off:off + size] = body
        else:
            result = bytearray(sd.resize_object(bytes(result), pid, body))
    after = {p: bytes(result[o:o + s]) for p, o, s in _script_objects(result) if p in trees}
    for pid, tree in trees.items():
        reader = sd.Reader(S, after.get(pid, b""), HEADER)
        if after.get(pid) != bodies[pid] or not _equal(plain(reader.obj(S.typedef_index(typedef))), tree) or reader.p != len(bodies[pid]):
            raise ValueError("%s: the edited %s did not read back; nothing was written" % (name, typedef))
    return bytes(result)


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


def number(value, kind, low, high, what):
    """a checked int or float from user input"""
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number, got %r" % (what, value)) from None
    if not math.isfinite(result) or not low <= result <= high:
        raise ValueError("%s must be between %g and %g" % (what, low, high))
    if kind == "int":
        if not result.is_integer():
            raise ValueError("%s must be a whole number" % what)
        return int(result)
    return result


def load_levels(folder, source):
    """{file name: bytes} of the level files these tables live in; `source` maps an original path to the copy to read"""
    levels = {}
    for path in sd.files_of(folder):
        name = os.path.basename(path)
        if name in TABLE_LEVELS:
            with open(source(path), "rb") as stream:
                levels[name] = stream.read()
    return levels


def cli_levels(a):
    """the level files a shipdb command works on, continuing from earlier edits in a.out"""
    folder = a.level0 if os.path.isdir(a.level0) else os.path.dirname(a.level0)
    return load_levels(folder, lambda path: sd.chain_source(a, path, a.out, quiet=True))


def cli_write(a, outputs, log):
    os.makedirs(a.out, exist_ok=True)
    for base, data in outputs.items():
        with open(os.path.join(a.out, base), "wb") as stream:
            stream.write(data)
    print("\n".join("[ok] " + line for line in log) if outputs else "[ok] no change")
    if outputs:
        print("wrote %s to %s/" % (", ".join(sorted(outputs)), a.out))
