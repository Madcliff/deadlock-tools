"""The editor's saves: rollback of a failed DLL update, repair shortcut key files, missing build tools, Database tab
backups and squadron tables, backups of the other saves, damaged commander settings and invalid numbers.

Needs tests/regression_inputs.json ("levels", "dll", "managed", "game_data", "mercury_enc" = vanilla copies). The key file
test also needs UnityPy."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from unittest import mock

from deadlock_tools import editor

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS_FILE = os.path.join(HERE, "regression_inputs.json")
INPUTS = json.load(open(INPUTS_FILE)) if os.path.isfile(INPUTS_FILE) else {}
DLL = "Assembly-CSharp.dll"
try:
    import UnityPy
except ImportError:
    UnityPy = None


NO_TOOLS = ("import sys; from unittest import mock; from deadlock_tools import dll_build\n"
            "with mock.patch.object(dll_build, 'tools_folder', return_value=None), mock.patch('shutil.which', return_value=None):\n"
            "    sys.exit(dll_build.main())")


def read(path):
    with open(path, "rb") as stream: return stream.read()


@unittest.skipUnless(INPUTS.get("dll") and INPUTS.get("managed") and INPUTS.get("levels"), "needs tests/regression_inputs.json")
class EditorSaves(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="editor-saves-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.work = os.path.join(self.out, "work")

    def project(self, levels):
        return editor.Project(levels, os.path.join(INPUTS["managed"], DLL), self.work, "")

    def custom_bundle(self):
        subprocess.run(editor.tool_cmd("weapons") + [INPUTS["mercury_enc"], "-o", self.out, "--custom-magazine-capacity"],
                       check=True, capture_output=True)
        return os.path.join(self.out, "bundles", os.path.basename(INPUTS["mercury_enc"]))

    @unittest.skipUnless(INPUTS.get("mercury_enc"), "needs mercury_enc")
    def test_failed_update_restores_the_work_files(self):
        project, bundle = self.project(INPUTS["levels"]), self.custom_bundle()
        dll = os.path.join(project.work_paths["dll"], DLL)
        preview = os.path.join(project.work_paths["bundles"], "deadlock-magazine-29.txt")
        for path, data in ((dll, read(project.dll) + b"earlier"), (preview, b"earlier")):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as stream: stream.write(data)
        before = {path: read(path) for path in (dll, preview)}

        def build(cmd, timeout):                              # stands in for the Mono build
            if "dllbuild" in cmd: shutil.copyfile(cmd[-2], cmd[-1])
            return subprocess.CompletedProcess(cmd, 0, "", "")

        real, seen = os.replace, []

        def replace(source, target):
            if target == preview: seen.append(read(dll)); raise OSError("disk full")
            return real(source, target)

        with mock.patch.object(editor, "run_cmd", build), \
                mock.patch.object(editor.Project, "_commander_dll_candidate", return_value=None), \
                mock.patch.object(editor.Project, "keep_ship_types", return_value=""), \
                mock.patch.object(editor.os, "replace", replace):
            with self.assertRaisesRegex(OSError, "disk full"): project.editor_update(bundle)
        self.assertNotEqual(seen[0], before[dll])             # the new DLL was in place when the second file failed
        self.assertEqual({path: read(path) for path in before}, before)

    @unittest.skipUnless(INPUTS.get("mercury_enc"), "needs mercury_enc")
    def test_missing_build_tools_are_named(self):
        project, bundle = self.project(INPUTS["levels"]), self.custom_bundle()
        with mock.patch.object(editor.dll_build, "command", return_value=[sys.executable, "-c", NO_TOOLS, "modules", "a", "b", "c"]):
            with self.assertRaisesRegex(RuntimeError, "run  python scripts/build_dll_tools.py"): project.editor_update(bundle)

    @unittest.skipUnless(UnityPy and INPUTS.get("game_data"), "needs UnityPy and game_data")
    def test_repair_shortcut_key_files_reach_the_work_tree(self):
        from deadlock_tools.repair_shortcuts import key_action_count
        project = self.project(INPUTS["game_data"])
        levels = project.work_paths["levels"]
        project.apply([{"ship": "Atlas", "field": "BuildCost", "value": 111}])
        result = project.dll_patch({"repair_bay_actions": "4"})
        self.assertTrue(result["ok"], result["output"])
        self.assertEqual({os.path.basename(path) for path in result["files"]}, {DLL, "level3", "resources.assets"})
        self.assertEqual(key_action_count(INPUTS["game_data"], levels), 4)
        cost = editor.sd.Db(project.dll, os.path.join(levels, "level3"), project.S).find("Atlas")["BuildCost"]
        self.assertEqual(cost, 111)                           # started from the work-tree level3
        # a ship with fewer repair bays keeps the shortcuts other ships use; more bays add to them
        from deadlock_tools.repair_shortcuts import update_key_assets
        stage = os.path.join(self.out, "keys"); os.makedirs(stage)
        for name in ("level3", "resources.assets"): shutil.copyfile(os.path.join(levels, name), os.path.join(stage, name))
        for bays, expected in ((2, 4), (6, 6)):
            self.assertEqual(update_key_assets(INPUTS["game_data"], stage, bays, INPUTS["managed"], keep_existing=True), expected)
            self.assertEqual(key_action_count(INPUTS["game_data"], stage), expected)
        result = project.dll_revert({"repair_bay_shortcuts": True})
        self.assertTrue(result["ok"], result["output"])
        self.assertEqual(key_action_count(INPUTS["game_data"], levels), 0)

    def test_database_edit_backs_up_and_names_the_work_files(self):
        project = self.project(INPUTS["levels"])
        self.assertTrue(project.run_tool("setxp", {"rank": "2", "xp": "77"})["ok"])
        path = os.path.join(project.work_paths["levels"], "level5"); first = read(path)
        result = project.run_tool("setxp", {"rank": "2", "xp": "88"})
        self.assertTrue(result["ok"], result["output"])
        self.assertIn("wrote " + path, result["output"])
        self.assertNotIn(project.stage_root, result["output"])
        folder, = [name for name in os.listdir(project.backups) if name in result["output"]]
        self.assertEqual(read(os.path.join(project.backups, folder, "BSG_Data", "level5")), first)

    def test_database_squadron_hull_updates_the_level_tables(self):
        from deadlock_tools import squadron_table
        project = self.project(INPUTS["levels"])
        assets = os.path.join(INPUTS["levels"], "sharedassets9.assets")
        result = project.run_tool("setsquadron", {"assets": assets, "name": "ColonialViperMkIISquadron", "settings": "HullFactor 2"})
        self.assertTrue(result["ok"], result["output"])
        prefab = next(s for s in project.squadrons()["squadrons"] if s["name"] == "ColonialViperMkIISquadron")
        tables = 0
        for name in os.listdir(INPUTS["levels"]):
            if not name.startswith("level"): continue
            found = squadron_table.find(project.S, read(project.src_for(os.path.join(INPUTS["levels"], name))))
            if not found: continue
            tables += 1
            original = squadron_table.find(project.S, read(os.path.join(INPUTS["levels"], name)))
            for new, old in zip(found[3]["objects"], original[3]["objects"]):
                self.assertEqual(new["MaxHullPoints"], prefab["hull"] if new["id"] == prefab["squadronShipType"] else old["MaxHullPoints"])
        self.assertGreater(tables, 1)

    def assert_backup(self, project, backup, before):
        """the backup folder holds exactly these earlier work files"""
        found = {os.path.join(project.work, os.path.relpath(os.path.join(folder, name), backup)): read(os.path.join(folder, name))
                 for folder, _dirs, names in os.walk(backup) for name in names if name != "backup.json"}
        self.assertEqual(found, before)

    def test_settings_saves_keep_a_backup(self):
        project = self.project(INPUTS["levels"])
        mechanics = os.path.join(project.work_paths["bundles"], "deadlock-mechanics.txt")
        self.assertIsNone(project.mechanics_settings({"performance_log": True})["backup"])      # nothing to replace yet
        before = {mechanics: read(mechanics)}
        self.assertIsNone(project.mechanics_settings({"performance_log": True})["backup"])      # no change
        result = project.mechanics_settings({"performance_log": False})
        self.assertNotEqual(read(mechanics), before[mechanics])
        self.assert_backup(project, result["backup"], before)

        fleet = project._skirmish_file(); old = os.path.join(os.path.dirname(fleet), "deadlock-skirmish.txt")
        with open(old, "w") as stream: stream.write("ships 12\n")
        before = {old: read(old)}
        result = project.save_skirmish_settings({"ships": "15"})                                # replaces the old-name file
        self.assertFalse(os.path.exists(old))
        self.assertEqual(result["ships"], 15)
        self.assert_backup(project, result["backup"], before)
        before = {fleet: read(fleet)}
        result = project.save_skirmish_settings({"ships": ""})                                  # a reset removes the file
        self.assertFalse(os.path.exists(fleet))
        self.assert_backup(project, result["backup"], before)

    def test_a_failed_removal_restores_the_files(self):
        project = self.project(INPUTS["levels"])
        project.save_skirmish_settings({"ships": "15"})
        fleet = project._skirmish_file(); before, real = read(fleet), os.unlink
        blocked = os.path.join(project.work_paths["bundles"], "blocked.txt")
        with open(blocked, "w") as stream: stream.write("kept")

        def fail(path, *args, **kwargs):
            if path == blocked: raise OSError("blocked")
            return real(path, *args, **kwargs)

        with mock.patch.object(editor.os, "unlink", fail):
            with self.assertRaisesRegex(OSError, "blocked"): project._promote([(b"new", fleet + ".new")], "test", [fleet, blocked])
        self.assertEqual((read(fleet), read(blocked)), (before, b"kept"))
        self.assertFalse(os.path.exists(fleet + ".new"))

    def test_armament_saves_keep_a_backup(self):
        project = self.project(INPUTS["game_data"] if INPUTS.get("game_data") else INPUTS["levels"])

        def save(scale):
            model = project.armaments({"kind": "munitions"})
            row = next(row for row in model["rows"] if any(type(v) is float and v > 1 for v in row["fields"].values()))
            field = next(key for key, v in row["fields"].items() if type(v) is float and v > 1)
            return project.armaments({"kind": "munitions", "edit": {"revision": model["revision"], "id": row["id"],
                                      "fields": {**row["fields"], field: row["fields"][field] * scale}}})

        result = save(2)
        self.assertIsNone(result["backup"])
        before = {path: read(path) for path in result["output"]}
        result = save(2)
        self.assertTrue(before)
        self.assert_backup(project, result["backup"], before)

    @unittest.skipUnless(INPUTS.get("resources"), "needs resources")
    def test_localisation_saves_keep_a_backup(self):
        project = self.project(INPUTS["levels"])

        def save(text):
            model = project.localisation({"source": INPUTS["resources"]})
            row = next(row for row in model["rows"] if "en" in row["translations"] and not row["duplicates"])
            return project.localisation({"edit": {"revision": model["revision"], "id": row["id"], "create": False,
                                                  "translations": {"en": text}}})

        self.assertIsNone(save("First")["backup"])
        path = os.path.join(project.game_data, "resources.assets"); before = {path: read(path)}
        self.assert_backup(project, save("Second")["backup"], before)

    @unittest.skipUnless(INPUTS.get("mercury_dec"), "needs mercury_dec")
    def test_bay_saves_in_the_same_second_keep_both_backups(self):
        project = self.project(INPUTS["levels"])
        first, second, third = (project.save_bays({"path": INPUTS["mercury_dec"]}) for _ in range(3))
        self.assertIsNone(first["backup"])
        self.assertNotEqual(second["backup"], third["backup"])
        self.assertTrue(os.path.isfile(second["backup"]) and os.path.isfile(third["backup"]))

    def test_damaged_commander_settings_are_reported(self):
        project = self.project(INPUTS["levels"]); path = project.commander_levels_path
        self.assertEqual(project.commander_settings(), ({}, {}, {}, "ordered"))        # no file yet
        os.makedirs(os.path.dirname(path), exist_ok=True)
        for text in ('{"3":5,', "[]"):
            with open(path, "w") as stream: stream.write(text)
            with self.assertRaisesRegex(ValueError, "could not be read"): project.commander_settings()

    def test_a_level_field_needs_a_number(self):
        project = self.project(INPUTS["levels"])
        for value in (None, "", float("nan"), "abc"):
            for field in ("BuildCost", "MaxHullPoints"):
                with self.assertRaisesRegex(ValueError, "%s of Atlas needs a number" % field):
                    project.apply([{"ship": "Atlas", "field": field, "value": value}])


if __name__ == "__main__":
    unittest.main()
