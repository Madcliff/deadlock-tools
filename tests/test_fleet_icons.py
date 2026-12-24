"""Fleet icon tables (FleetModelFactory / ProjectionFactory): shipdb fleeticons --json, fleeticon, and the Ships-tab
picker's endpoint and save path. Vanilla data only (tests/regression_inputs.json)."""
import json, os, subprocess, sys, tempfile, unittest

from tests.test_regression import INPUTS, LEVEL_SHA1, ROOT, sha1

VANILLA_PREFABS = {   # FleetModelFactory path ids in sharedassets5 (level5 file 2, level85 file 3)
    "Jupiter Mk2": 1793, "Colonial Orion": 1908, "Colonial Mercury": 1921, "Colonial Valkyrie": 1921, "basestar": 1921,
}


@unittest.skipIf(INPUTS is None, "no tests/regression_inputs.json")
class FleetIcons(unittest.TestCase):
    def setUp(self):
        for name, expected in LEVEL_SHA1.items():
            path = os.path.join(INPUTS["levels"], name)
            if not os.path.isfile(path) or sha1(path) != expected:
                self.skipTest("levels/%s is missing or not vanilla" % name)
        if not INPUTS.get("dll") or not os.path.isfile(INPUTS["dll"]):
            self.skipTest("no dll")
        self.tmp = tempfile.TemporaryDirectory(); self.out = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def shipdb(self, *args):
        env = dict(os.environ, PYTHONPATH=ROOT + os.pathsep + os.environ.get("PYTHONPATH", ""))
        r = subprocess.run([sys.executable, "-m", "deadlock_tools", "shipdb", *args, "--levels", INPUTS["levels"],
                            "--dll", INPUTS["dll"], "-o", self.out], capture_output=True, text=True, cwd=ROOT, env=env, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    @staticmethod
    def by_ship(table):
        return {e["ship"]: e for e in table["entries"] if e["ship"]}

    def test_fleeticons_json_lists_vanilla_table(self):
        data = json.loads(self.shipdb("fleeticons", "--json"))
        self.assertEqual(data["factories"], ["FleetModelFactory"])
        self.assertEqual([t["file"] for t in data["tables"]], ["level5", "level85"])
        for table in data["tables"]:
            self.assertEqual(len(table["entries"]), 35)
            ships = self.by_ship(table)
            for ship, path_id in VANILLA_PREFABS.items():
                self.assertEqual(ships[ship]["prefab"][1], path_id, (table["file"], ship))
        both = json.loads(self.shipdb("fleeticons", "--json", "--factory", "all"))
        self.assertEqual(sorted({t["factory"] for t in both["tables"]}), ["FleetModelFactory", "ProjectionFactory"])
        self.assertEqual(sorted(t["file"] for t in both["tables"] if t["factory"] == "ProjectionFactory"),
                         ["level5", "level6", "level7", "level8", "level85", "level9"])

    def test_model_names_resolve_from_shared_assets(self):
        from deadlock_tools import shipdb as sd
        game = INPUTS.get("game_data")
        shared = os.path.join(game or "", "sharedassets5.assets")
        if not os.path.isfile(shared):
            self.skipTest("no game_data with sharedassets5.assets")
        names = sd.fleet_model_names(os.path.join(INPUTS["levels"], "level5"), [[2, 1793], [2, 1921], [2, 10 ** 9]], [game])
        self.assertEqual(names, {(2, 1793): "JupiterMk2Fleet", (2, 1921): "Cylon Fleet", (2, 10 ** 9): None})
        names = sd.fleet_model_names(os.path.join(INPUTS["levels"], "level85"), [[3, 1908]], [game])
        self.assertEqual(names, {(3, 1908): "OrionFleet"})
        # without the shared file nothing is guessed
        self.assertEqual(sd.fleet_model_names(os.path.join(INPUTS["levels"], "level5"), [[2, 1793]], [self.out]), {(2, 1793): None})

    def test_editor_picker_endpoint_and_save(self):
        from deadlock_tools.editor import Project, TOOLS_BY_ID

        before = {name: sha1(os.path.join(INPUTS["levels"], name)) for name in ("level5", "level85")}
        project = Project(INPUTS["levels"], INPUTS["dll"], self.out, "")
        icons = project.fleet_icons()
        self.assertEqual([t["file"] for t in icons["tables"]], ["level5", "level85"])
        self.assertEqual(self.by_ship(icons["tables"][0])["Colonial Mercury"]["prefab"], [2, 1921])
        with self.assertRaises(ValueError):
            project.fleet_icons("NoSuchFactory")

        # What Save ship sends for a picked icon: the Database tab's fleeticon tool with the card's values.
        values = {"ships": "Colonial Mercury", "like": "Jupiter Mk2", "factory": "FleetModelFactory", "add_missing": False, "bundle_name": ""}
        self.assertEqual(TOOLS_BY_ID["fleeticon"]["build"](project, values),
                         ["fleeticon", "Colonial Mercury", "Jupiter Mk2", "--factory", "FleetModelFactory"])
        result = project.run_tool("fleeticon", values)
        self.assertTrue(result["ok"], result["output"])
        icons = project.fleet_icons()
        for table in icons["tables"]:
            ships = self.by_ship(table)
            self.assertEqual(ships["Colonial Mercury"]["prefab"], ships["Jupiter Mk2"]["prefab"], table["file"])
            self.assertEqual(ships["Colonial Valkyrie"]["prefab"][1], 1921, table["file"])
            self.assertTrue(table["source"].startswith(os.path.join(self.out, "BSG_Data")), table["source"])
        fresh = project.fleet_icons(fresh=True)
        self.assertEqual(self.by_ship(fresh["tables"][0])["Colonial Mercury"]["prefab"], [2, 1921])
        self.assertEqual(before, {name: sha1(os.path.join(INPUTS["levels"], name)) for name in before})

    def test_add_missing_entry_through_editor_tool(self):
        from deadlock_tools.editor import Project, TOOLS_BY_ID

        project = Project(INPUTS["levels"], INPUTS["dll"], self.out, "")
        self.assertNotIn("viper mk1", self.by_ship(project.fleet_icons()["tables"][0]))
        values = {"ships": "viper mk1", "like": "Colonial Orion", "factory": "FleetModelFactory", "add_missing": True, "bundle_name": ""}
        self.assertEqual(TOOLS_BY_ID["fleeticon"]["build"](project, values),
                         ["fleeticon", "viper mk1", "Colonial Orion", "--factory", "FleetModelFactory", "--add-missing"])
        self.assertEqual(TOOLS_BY_ID["fleeticon"]["build"](project, dict(values, bundle_name=" colonialvipermki "))[-2:],
                         ["--bundle-name", "colonialvipermki"])
        # Without --bundle-name an existing ShipFactory row (viper mk1 -> colonialvipermki) is kept, not an error.
        result = project.run_tool("fleeticon", values)
        self.assertTrue(result["ok"], result["output"])
        self.assertIn("[add]", result["output"])
        self.assertNotIn("ShipFactory", result["output"])
        for table in project.fleet_icons()["tables"]:
            ships = self.by_ship(table)
            self.assertEqual(len(table["entries"]), 36, table["file"])
            self.assertEqual(ships["viper mk1"]["prefab"], ships["Colonial Orion"]["prefab"], table["file"])

    def test_fleeticons_json_tool_flag(self):
        from deadlock_tools.editor import Project, TOOLS_BY_ID

        project = Project(INPUTS["levels"], INPUTS["dll"], self.out, "")
        self.assertEqual(TOOLS_BY_ID["fleeticons"]["build"](project, {"factory": "all", "json": True}),
                         ["fleeticons", "--factory", "all", "--json"])
        result = project.run_tool("fleeticons", {"factory": "FleetModelFactory", "json": True})
        self.assertTrue(result["ok"], result["output"])
        self.assertEqual(len(json.loads(result["output"])["tables"]), 2)

    def test_page_has_picker(self):
        from deadlock_tools.editor import PAGE

        for needle in ("function fleetIconCard(", "/api/fleeticons?factory=", "v.append(fleetIconCard(d))",
                       "id:'fleeticon',values:{ships:edit.ship,like:icon.like,factory:icon.factory,add_missing:!!icon.add_missing,bundle_name:"):
            self.assertIn(needle, PAGE)


if __name__ == "__main__":
    unittest.main()
