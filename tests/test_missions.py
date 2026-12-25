"""Story missions: reading, editing and copying, on the vanilla game data (tests/regression_inputs.json, `game_data`)."""
import json, os, unittest

from deadlock_tools import missions, shipdb as sd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "tests", "regression_inputs.json")


def inputs():
    if not os.path.isfile(CONFIG): return None
    with open(CONFIG, encoding="utf-8") as stream:
        config = json.load(stream)
    needed = ("globalgamemanagers", "globalgamemanagers.assets", "resources.assets", "level3", "level21")
    return config if all(os.path.isfile(os.path.join(config.get("game_data", ""), n)) for n in needed) and os.path.isfile(config.get("dll", "")) else None


def asset_tools():
    try:
        from deadlock_tools.bundled_assets import load_asset_tools
        return load_asset_tools()
    except ImportError:
        return None


class Edited:
    """the game data with some files replaced"""
    def __init__(self, base, changed): self.base, self.changed = base, changed
    def names(self): return set(self.base.names()) | set(self.changed)
    def read(self, name): return self.changed[name] if name in self.changed else self.base.read(name)


@unittest.skipUnless(inputs(), "needs dll and game_data (complete BSG_Data) in tests/regression_inputs.json")
class Missions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = inputs()
        cls.S = sd.Schema(config["dll"])
        cls.config = config
        # the reference level folder wins over game_data, whose war-room tables may be modded
        cls.files = missions.Folders([config["levels"], config["game_data"]])
        cls.view = missions.read(cls.S, cls.files, 2)

    def rows(self):
        return [{"object": e["object"]} for e in self.view["enemies"]]

    def after(self, changed, number=2):
        return missions.read(self.S, Edited(self.files, changed), number)

    def test_reads_every_mission(self):
        overview = missions.overview(self.S, self.files)
        self.assertEqual(len(overview["missions"]), 61)
        self.assertEqual((overview["missions"][1]["scene"], overview["missions"][1]["file"]), ("story_mission_2", "level21"))
        self.assertTrue(all(m["campaigns"] for m in overview["missions"]))
        self.assertEqual({p["id"]: p["name"] for p in overview["locations"]}[15], "Scorpia")
        for m in overview["missions"]:
            self.assertTrue(missions.read(self.S, self.files, m["number"])["enemies"], m["scene"])

    def test_same_values_write_nothing(self):
        edits = {"location": self.view["location"], "tylium": self.view["tylium"], "rp": self.view["rp"],
                 "enemies": [{"object": e["object"], "round": e["round"], "position": e["position"]} for e in self.view["enemies"]]}
        self.assertEqual(missions.apply(self.S, self.files, 2, edits), ({}, []))

    def test_location_and_rewards(self):
        changed, _log = missions.apply(self.S, self.files, 2, {"location": 15, "tylium": 1234, "rp": 56})
        self.assertEqual(sorted(changed), ["level5", "level85"])
        after = self.after(changed)
        self.assertEqual((after["location"], after["tylium"], after["rp"]), (15, 1234, 56))
        self.assertEqual(after["enemies"], self.view["enemies"])

    def test_move_change_and_remove(self):
        free = [n for n, e in enumerate(self.view["enemies"]) if not e["scripted"]]
        rows = self.rows()
        rows[free[1]].update(position=[100, 20, -3000], round=4, difficulty=2)
        del rows[free[0]]
        changed, log = missions.apply(self.S, self.files, 2, {"enemies": rows, "revision": self.view["revision"]})
        self.assertEqual((list(changed), len(log)), (["level21"], 4))
        self.assertIn("can be won from round 0", log[-1])             # the ship arrives in round 4
        after = self.after(changed)["enemies"]
        self.assertEqual(len(after), len(self.view["enemies"]) - 1)
        moved = next(e for e in after if e["object"] == self.view["enemies"][free[1]]["object"])
        self.assertEqual((moved["position"], moved["round"], moved["difficulty"]), ([100, 20, -3000], 4, 2))
        old = {p: self.files.read("level21")[o:o + s] for p, o, s, _c, _e in sd.read_objects(self.files.read("level21"))}
        new = {p: changed["level21"][o:o + s] for p, o, s, _c, _e in sd.read_objects(changed["level21"])}
        self.assertEqual(old.keys(), new.keys())
        self.assertEqual(sum(old[p] != new[p] for p in old), 2)        # the Scenario and one Transform

    def test_refuses_bad_edits(self):
        needed = next(e["object"] for e in self.view["enemies"] if e["scripted"])
        for number, edits in ((2, {"enemies": [r for r in self.rows() if r["object"] != needed]}), (2, {"enemies": []}),
                              (2, {"enemies": self.rows() + self.rows()[:1]}), (2, {"location": 12345}), (2, {"tylium": -1}),
                              (2, {"enemies": self.rows(), "revision": "old"}), (61, {"location": 15}), (99, {"tylium": 1})):
            with self.assertRaises(ValueError, msg=str(edits)):
                missions.apply(self.S, self.files, number, edits)

    def test_copy(self):
        changed, number, _log = missions.copy_mission(self.S, self.files, 2, "test_copy", "Test copy")
        self.assertEqual(sorted(changed), ["globalgamemanagers", "level123", "level5", "level85", "resources.assets", "sharedassets123.assets"])
        edited = Edited(self.files, changed)
        row = missions.overview(self.S, edited)["missions"][-1]
        self.assertEqual((number, row["number"], row["title"], row["scene"], row["file"], row["campaigns"]), (62, 62, "Test copy", "test_copy", "level123", []))
        self.assertEqual(self.after(changed, 62)["enemies"], self.view["enemies"])
        self.assertEqual(self.after(changed)["enemies"], self.view["enemies"])
        for scene in ("test_copy", "story_mission_1", "Bad Name", "x"):
            with self.assertRaises(ValueError):
                missions.copy_mission(self.S, edited, 2, scene, "")

    @unittest.skipUnless(asset_tools(), "needs UnityPy")
    def test_adds_every_ship_type(self):
        tools = (*asset_tools(), self.config["managed"], self.config["game_data"])
        donors = missions.donors(self.S, self.files)
        self.assertEqual(len(donors), 19)
        rows = self.rows() + [{"copy": list(where[0]), "position": [200 * n, 0, -4000], "round": n % 3} for n, where in enumerate(donors.values())]
        changed, _log = missions.apply(self.S, self.files, 2, {"enemies": rows}, tools)
        after = self.after(changed)["enemies"]
        self.assertEqual([e["type"] for e in after[3:]], list(donors))
        self.assertEqual([e["position"] for e in after[3:]], [r["position"] for r in rows[3:]])
        self.assertEqual(after[:3], self.view["enemies"])
        self.assertEqual(len({e["name"] for e in after}), len(after))


if __name__ == "__main__":
    unittest.main()
