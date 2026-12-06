"""Merging two mod packages that both change the same level file.

The synthetic tests swap shipdb.Db for a small fixed-layout table so every branch of the merge runs without game
data. RealLevelMerge repeats the key cases on the vanilla level0 and is skipped without tests/regression_inputs.json.
"""
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import threading
import unittest
from unittest.mock import patch

from deadlock_tools import modpack, shipdb
from deadlock_tools.editor import Project, READONLY, SIMPLE


BASE = 8          # offset of the fake ship table inside the file
STRIDE = 16       # bytes per ship: Hull int, Speed float, Armed bool, name byte, padding
NAMES = ["Viper", "Raptor", "Heavy Raider", "Renamed"]
VANILLA = [(100, 1.0, 0, 0), (200, 2.0, 0, 1), (300, 3.0, 0, 2)]


class FakeDb:
    """Reads the fixed layout written by level(); offsets are relative to BASE like shipdb.Db."""

    def __init__(self, dll, path, schema=None):
        with open(path, "rb") as source:
            self.buf = bytearray(source.read())
        if self.buf.startswith(b"BAD!"):
            raise SystemExit("could not locate the ShipDataTable MonoBehaviour in this file")
        self.base = BASE
        self.ships = []
        for index in range(len(VANILLA)):
            at = BASE + index * STRIDE
            hull, speed, armed, name = struct.unpack_from("<if?B", self.buf, at)
            rel = index * STRIDE
            self.ships.append({
                "id": index + 1, "name": NAMES[name], "Hull": hull, "Speed": speed, "Armed": armed,
                "_off": {"id": (rel + 12, 0x01), "name": (rel + 9, 0x01),
                         "Hull": (rel, 0x08), "Speed": (rel + 4, 0x0c), "Armed": (rel + 8, 0x02)},
            })


def level(changes=(), tail=b""):
    """Fake level bytes: vanilla rows with {(ship index, field): value} applied, plus structural tail bytes."""
    rows = [list(row) for row in VANILLA]
    columns = {"Hull": 0, "Speed": 1, "Armed": 2, "name": 3}
    for (index, field), value in dict(changes).items():
        rows[index][columns[field]] = value
    data = bytearray(b"HEADER!!")
    for hull, speed, armed, name in rows:
        data += struct.pack("<if?B", hull, speed, armed, name) + b"\0" * (STRIDE - 10)
    return bytes(data) + tail


def project_in(root, levels):
    project = Project.__new__(Project)
    project.levels = str(levels)
    project.dll = str(Path(levels) / "Managed/Assembly-CSharp.dll")
    project.bundles = None
    project.work = str(root / "work")
    project.game_data = str(Path(project.work) / "BSG_Data")
    project.backups = str(root / "backups")
    project.lock = threading.Lock()
    project.S = None
    project._view = None
    return project


class MergeCase(unittest.TestCase):
    """Shared helpers: export a package from a work-tree file, then stage something else and preview/import it."""

    def package(self, content, label):
        self.staged.write_bytes(content)
        archive = self.root / f"{label}.deadlockmod"
        modpack.export(self.project, archive, label, "1.0")
        return archive

    def preview(self, archive):
        result = modpack.inspect(self.project, archive)
        self.assertEqual(len(result["files"]), 1)
        return result, result["files"][0]

    def apply(self, archive):
        preview, _row = self.preview(archive)
        return modpack.inspect(self.project, archive, apply=True, expected=preview["fingerprint"])

    def merged(self, staged, incoming):
        """Stage `staged`, import a package of `incoming`, return (preview row, resulting work file)."""
        archive = self.package(incoming, f"pkg{len(list(self.root.glob('*.deadlockmod')))}")
        self.staged.write_bytes(staged)
        _preview, row = self.preview(archive)
        if row["status"] == "merge":
            self.apply(archive)
        return row, self.staged.read_bytes()


class SyntheticMergeTest(MergeCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = project_in(self.root, self.root / "game")
        self.source = Path(self.project.levels) / "level0"
        self.staged = Path(self.project.game_data) / "level0"
        self.source.parent.mkdir()
        self.staged.parent.mkdir(parents=True)
        self.source.write_bytes(level())
        patcher = patch.object(shipdb, "Db", FakeDb)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_fake_layout_matches_editor_field_rules(self):
        db = FakeDb(None, self.source)
        self.assertTrue({"name", "id"} <= READONLY)
        self.assertEqual({code for _offset, code in db.ships[0]["_off"].values()} & set(SIMPLE), {0x02, 0x08, 0x0c})

    def test_distinct_stat_edits_merge_in_either_order(self):
        first = level({(0, "Hull"): 150})
        second = level({(1, "Speed"): 2.5, (2, "Armed"): True})
        both = level({(0, "Hull"): 150, (1, "Speed"): 2.5, (2, "Armed"): True})
        row, result = self.merged(first, second)
        self.assertEqual((row["status"], row["detail"]), ("merge", "Raptor.Speed, Heavy Raider.Armed"))
        self.assertEqual(result, both)
        row, result = self.merged(second, first)
        self.assertEqual((row["status"], row["detail"]), ("merge", "Viper.Hull"))
        self.assertEqual(result, both)
        self.assertEqual(self.source.read_bytes(), level())

    def test_merge_backs_up_the_replaced_work_file(self):
        archive = self.package(level({(1, "Hull"): 250}), "second")
        self.staged.write_bytes(level({(0, "Hull"): 150}))
        result = self.apply(archive)
        self.assertEqual(result["staged"], 1)
        self.assertEqual((Path(result["backup"]) / "BSG_Data/level0").read_bytes(), level({(0, "Hull"): 150}))

    def test_identical_edits_are_already_present(self):
        row, result = self.merged(level({(0, "Hull"): 150, (1, "Speed"): 2.5}), level({(0, "Hull"): 150}))
        self.assertEqual(row["status"], "already present")
        self.assertEqual(result, level({(0, "Hull"): 150, (1, "Speed"): 2.5}))

    def test_overlapping_identical_edit_merges_the_rest(self):
        row, result = self.merged(level({(0, "Hull"): 150}), level({(0, "Hull"): 150, (1, "Speed"): 2.5}))
        self.assertEqual((row["status"], row["detail"]), ("merge", "Raptor.Speed"))
        self.assertEqual(result, level({(0, "Hull"): 150, (1, "Speed"): 2.5}))

    def test_conflicting_edit_names_ship_and_field_and_blocks_import(self):
        archive = self.package(level({(0, "Hull"): 175}), "second")
        self.staged.write_bytes(level({(0, "Hull"): 150}))
        preview, row = self.preview(archive)
        self.assertEqual((row["status"], row["detail"]), ("conflict", "Both mods changed Viper.Hull."))
        self.assertEqual(preview["conflicts"], 1)
        with self.assertRaisesRegex(ValueError, "conflicts"):
            modpack.inspect(self.project, archive, apply=True, expected=preview["fingerprint"])
        self.assertEqual(self.staged.read_bytes(), level({(0, "Hull"): 150}))
        self.assertFalse(Path(self.project.backups).exists())

    def test_stat_and_structural_edits_merge_in_either_order(self):
        structural = level(tail=b"EXTRA-OBJECT")
        stats = level({(0, "Hull"): 150})
        expected = level({(0, "Hull"): 150}, tail=b"EXTRA-OBJECT")
        row, result = self.merged(structural, stats)
        self.assertEqual((row["status"], row["detail"]), ("merge", "Viper.Hull"))
        self.assertEqual(result, expected)
        row, result = self.merged(stats, structural)
        self.assertEqual((row["status"], row["detail"]), ("merge", "Viper.Hull"))
        self.assertEqual(result, expected)

    def test_structural_package_already_present_under_extra_stats(self):
        staged = level({(1, "Speed"): 2.5}, tail=b"EXTRA-OBJECT")
        archive = self.package(level(tail=b"EXTRA-OBJECT"), "structural")
        self.staged.write_bytes(staged)
        _preview, row = self.preview(archive)
        self.assertEqual(row["status"], "already present")
        result = self.apply(archive)
        self.assertEqual((result["staged"], result["backup"]), (0, None))
        self.assertEqual(self.staged.read_bytes(), staged)

    def test_structural_package_rejects_a_changed_value_of_its_own_stat(self):
        row, _result = self.merged(level({(0, "Hull"): 150}, tail=b"EXTRA-OBJECT"),
                                   level({(0, "Hull"): 175}, tail=b"EXTRA-OBJECT"))
        self.assertEqual((row["status"], row["detail"]), ("conflict", "Both mods changed Viper.Hull."))

    def test_two_structural_changes_conflict(self):
        row, result = self.merged(level(tail=b"AAAA"), level(tail=b"BBBB"))
        self.assertEqual((row["status"], row["detail"]),
                         ("conflict", "Both versions change data outside editable ship stats."))
        self.assertEqual(result, level(tail=b"AAAA"))

    def test_renamed_destination_ship_is_incompatible(self):
        row, _result = self.merged(level({(0, "name"): 3}), level({(0, "Hull"): 150}))
        self.assertEqual((row["status"], row["detail"]),
                         ("conflict", "Missing or incompatible destination field: Viper.Hull"))

    def test_unreadable_ship_table_is_a_conflict(self):
        row, _result = self.merged(b"BAD!" + level()[4:], level({(0, "Hull"): 150}))
        self.assertEqual((row["status"], row["detail"]), ("conflict", "Could not read the ship table in both versions."))

    def test_package_built_on_another_baseline_is_not_merged(self):
        archive = self.package(level({(0, "Hull"): 150}), "second")
        self.source.write_bytes(level({(2, "Hull"): 999}))
        self.staged.write_bytes(level({(1, "Hull"): 250}))
        _preview, row = self.preview(archive)
        self.assertEqual((row["status"], row["detail"]), ("conflict", None))

    def test_merge_is_only_tried_for_level_files(self):
        self.source.rename(self.source.with_name("resources.assets"))
        self.source = self.source.with_name("resources.assets")
        self.staged = self.staged.with_name("resources.assets")
        archive = self.package(level({(1, "Hull"): 250}), "second")
        self.staged.write_bytes(level({(0, "Hull"): 150}))
        _preview, row = self.preview(archive)
        self.assertEqual((row["status"], row["detail"]), ("conflict", None))

    def test_stale_merge_preview_is_rejected(self):
        archive = self.package(level({(1, "Hull"): 250}), "second")
        self.staged.write_bytes(level({(0, "Hull"): 150}))
        preview, row = self.preview(archive)
        self.assertEqual(row["status"], "merge")
        self.staged.write_bytes(level({(0, "Hull"): 160}))
        with self.assertRaisesRegex(ValueError, "Preview it again"):
            modpack.inspect(self.project, archive, apply=True, expected=preview["fingerprint"])
        self.assertEqual(self.staged.read_bytes(), level({(0, "Hull"): 160}))


INPUTS_FILE = Path(__file__).with_name("regression_inputs.json")
INPUTS = json.loads(INPUTS_FILE.read_text()) if INPUTS_FILE.is_file() else None
VANILLA_LEVEL0 = "c4ed9359355b5a5f39a1872ca66467a8ff74603c"
VANILLA_DLL = "f036ae751809d34e257b7bbc325c6f7f8251b49e"


def sha1(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest() if path and os.path.isfile(path) else None


@unittest.skipIf(INPUTS is None, "no tests/regression_inputs.json")
class RealLevelMerge(MergeCase):
    """Merges on the vanilla level0. The vanilla copy is only read; edits go to a temporary work tree."""

    @classmethod
    def setUpClass(cls):
        level0 = os.path.join(INPUTS.get("levels", ""), "level0")
        if sha1(level0) != VANILLA_LEVEL0 or sha1(INPUTS.get("dll")) != VANILLA_DLL:
            raise unittest.SkipTest("vanilla level0 or DLL missing or not the recorded file")
        cls.level0 = level0
        cls.schema = shipdb.Schema(INPUTS["dll"])

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = project_in(self.root, INPUTS["levels"])
        self.project.dll = INPUTS["dll"]
        self.project.S = self.schema
        self.staged = Path(self.project.game_data) / "level0"
        self.staged.parent.mkdir(parents=True)

    def db(self):
        return shipdb.Db(INPUTS["dll"], self.level0, self.schema)

    @staticmethod
    def stat(ship):
        for name, (offset, code) in ship["_off"].items():
            if name not in READONLY and code in (0x08, 0x0c) and isinstance(ship[name], (int, float)):
                return name, offset, code
        raise AssertionError(f'no editable number on {ship["name"]}')

    def edited(self, *indexes, bump=7):
        db = self.db()
        for index in indexes:
            name, offset, code = self.stat(db.ships[index])
            (db.write_float if code == 0x0c else db.write_int)(offset, db.ships[index][name] + bump)
        return bytes(db.buf)

    def structural(self):
        db = self.db()
        spans = [db.veterancy_span(ship) for ship in db.ships]
        sizes = [end - start for start, end in spans]
        small, large = sizes.index(min(sizes)), sizes.index(max(sizes))
        self.assertNotEqual(sizes[small], sizes[large])
        db.copy_vet(db.ships[small], db.ships[large])
        return bytes(db.buf), small, large

    def test_stat_edits_on_different_ships_merge_in_either_order(self):
        first, second = self.edited(0), self.edited(1)
        _row, one = self.merged(first, second)
        _row, two = self.merged(second, first)
        self.assertEqual(one, two)
        self.assertEqual(one, self.edited(0, 1))

    def test_same_stat_with_different_values_conflicts(self):
        row, _result = self.merged(self.edited(0, bump=7), self.edited(0, bump=9))
        self.assertEqual(row["status"], "conflict")
        self.assertRegex(row["detail"], rf'^Both mods changed {self.db().ships[0]["name"]}\.')

    def test_stat_edit_merges_with_resized_veterancy_in_either_order(self):
        structural, small, large = self.structural()
        index = next(i for i in range(len(self.db().ships)) if i not in (small, large))
        stats = self.edited(index)
        row, one = self.merged(structural, stats)
        self.assertEqual(row["status"], "merge")
        row, two = self.merged(stats, structural)
        self.assertEqual(row["status"], "merge")
        self.assertEqual(one, two)
        result = shipdb.Db(INPUTS["dll"], self.staged, self.schema)
        name, _offset, _code = self.stat(result.ships[index])
        self.assertEqual(result.ships[index][name], self.db().ships[index][name] + 7)
        vanilla = self.db()
        width = lambda db, i: (lambda span: span[1] - span[0])(db.veterancy_span(db.ships[i]))
        self.assertEqual(width(result, small), width(vanilla, large))


if __name__ == "__main__":
    unittest.main()
