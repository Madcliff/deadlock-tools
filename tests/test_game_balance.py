"""Enemy fleets, campaign balance and battle rules, on the vanilla level files (tests/regression_inputs.json)."""
import json, os, re, struct, unittest

from deadlock_tools import balance, fleets, level_tables as lt, shipdb as sd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "tests", "regression_inputs.json")
FIRST, SECOND = "CylonFleetComposer", "CylonFleetComposer-Season2"


def inputs():
    if not os.path.isfile(CONFIG): return None
    with open(CONFIG, encoding="utf-8") as stream:
        config = json.load(stream)
    return config if os.path.isdir(config.get("levels", "")) and os.path.isfile(config.get("dll", "")) else None


@unittest.skipUnless(inputs(), "needs dll and levels in tests/regression_inputs.json")
class GameBalance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = inputs()
        cls.S = sd.Schema(config["dll"])
        cls.levels = lt.load_levels(config["levels"], lambda path: path)
        cls.known = fleets.catalogue(cls.S, cls.levels)
        cls.view = {c["name"]: c for c in fleets.read(cls.S, cls.levels)}

    def ship(self, name):
        return next(i for i, s in self.known["ships"].items() if s["name"].lower() == name.lower())

    def reread(self, changed):
        return {c["name"]: c for c in fleets.read(self.S, {**self.levels, **changed})}

    def test_reads_every_fleet_and_the_copies_agree(self):
        self.assertEqual(self.view[FIRST]["files"], ["level5", "level6", "level7", "level8"])
        self.assertEqual((len(self.view[FIRST]["fleets"]), len(self.view[FIRST]["sets"])), (193, 81))
        self.assertEqual((len(self.view[SECOND]["fleets"]), len(self.view[SECOND]["sets"])), (72, 29))
        self.assertEqual([c["differs"] for c in self.view.values()], [[], []])

    def test_stock_fleets_pass_the_checks(self):
        for composer in self.view.values():
            for name, fleet in composer["fleets"].items():
                self.assertEqual(fleets.check_ships(fleet["ships"], self.known, name)[0], fleet["ships"])

    def test_saving_unchanged_values_writes_nothing(self):
        edits = {n: {"fleets": c["fleets"], "sets": c["sets"], "difficulty": c["difficulty"]} for n, c in self.view.items()}
        self.assertEqual(fleets.apply(self.S, self.levels, edits, self.known), ({}, []))

    def test_adding_a_ship_changes_only_that_fleet_in_every_copy(self):
        name = "RevenantGroup1(SI)"
        ships = self.view[FIRST]["fleets"][name]["ships"] + [fleets.default_loadout(self.ship("Cylon Medusa"), self.known)]
        changed, _log = fleets.apply(self.S, self.levels, {FIRST: {"fleets": {name: {"ships": ships, "wave": 3}}}}, self.known)
        self.assertEqual(sorted(changed), ["level5", "level6", "level7", "level8"])
        after = self.reread(changed)
        self.assertEqual(after[FIRST]["differs"], [])
        self.assertEqual((after[FIRST]["fleets"][name]["ships"], after[FIRST]["fleets"][name]["wave"]), (ships, 3))
        for other in self.view[FIRST]["fleets"]:
            if other != name:
                self.assertEqual(after[FIRST]["fleets"][other], self.view[FIRST]["fleets"][other])
        self.assertEqual(after[SECOND], self.view[SECOND])
        # every other object of the file is untouched
        for file, data in changed.items():
            old = {p: self.levels[file][o:o + s] for p, o, s, _c, _e in sd.read_objects(self.levels[file])}
            new = {p: data[o:o + s] for p, o, s, _c, _e in sd.read_objects(data)}
            self.assertEqual(sum(old[p] != new[p] for p in old), 1)
            self.assertEqual(old.keys(), new.keys())

    def test_swap_and_sets_and_difficulty(self):
        old, new = self.ship("basestar"), self.ship("Cylon Modern Basestar")
        edits = fleets.swap_edits(list(self.view.values()), self.known, old, new, every=2)
        sets = self.view[FIRST]["sets"] + [{"name": "Added", "unlock": 1, "points": 0, "fleets": ["RevenantGroup1(SI)"]}]
        edits[FIRST].update(sets=sets, difficulty=[{"difficulty": 0, "cap": 11}])
        changed, _log = fleets.apply(self.S, self.levels, edits, self.known)
        after = self.reread(changed)
        count = lambda view, ship: sum(s["ship"] == ship for c in view.values() for f in c["fleets"].values() for s in f["ships"])
        self.assertEqual(count(after, new) + count(after, old), count(self.view, old))
        self.assertAlmostEqual(count(after, new), count(self.view, old) / 2, delta=1)
        self.assertEqual(after[FIRST]["sets"], sets)
        self.assertEqual(after[FIRST]["difficulty"][0]["cap"], 11)

    def test_bad_fleets_are_refused(self):
        name, arachne = "RevenantGroup1(SI)", self.ship("arachne")
        good = fleets.default_loadout(arachne, self.known)
        bad = [{"ships": []}, {"ships": [{**good, "squadrons": []}]}, {"ships": [{**good, "ship": 9999}]}, {"ships": [{**good, "munitions": [999]}]},
               {"ships": [{"ship": self.ship("raider mk1"), "squadrons": [], "munitions": []}]}, {"wave": 1.5}, {"skirmish": 1}, {"nonsense": 1}]
        for change in bad:
            with self.subTest(change=change), self.assertRaises(ValueError):
                fleets.apply(self.S, self.levels, {FIRST: {"fleets": {name: change}}}, self.known)
        for sets in (self.view[FIRST]["sets"][:-1], [{**s, "points": 5} for s in self.view[FIRST]["sets"]]):
            with self.assertRaises(ValueError):
                fleets.apply(self.S, self.levels, {FIRST: {"sets": sets}}, self.known)

    def new_fleet(self):
        medusa = fleets.default_loadout(self.ship("Cylon Medusa"), self.known)
        sets = [dict(s) for s in self.view[FIRST]["sets"]]
        sets[2]["fleets"] = sets[2]["fleets"] + ["Medusa Pack"]
        return {"new": {"Medusa Pack": {"like": "RevenantGroup1(SI)", "ships": [medusa] * 3, "skirmish": True, "suffix": "Pack", "tag": 2}}, "sets": sets}

    def test_a_new_fleet_is_added_to_every_copy(self):
        edit = self.new_fleet()
        changed, log = fleets.apply(self.S, self.levels, {FIRST: edit}, self.known)
        self.assertEqual(sorted(changed), ["level5", "level6", "level7", "level8"])
        self.assertFalse([line for line in log if "will not appear" in line])
        after = self.reread(changed)
        fleet = after[FIRST]["fleets"].pop("Medusa Pack")
        self.assertEqual((fleet["ships"], fleet["suffix"], fleet["tag"], fleet["skirmish"], fleet["survival"]),
                         (edit["new"]["Medusa Pack"]["ships"], "Pack", 2, True, False))
        self.assertEqual((after[FIRST]["own"], after[FIRST]["differs"], after[FIRST]["sets"]), (["Medusa Pack"], [], edit["sets"]))
        self.assertEqual(after[FIRST]["fleets"], self.view[FIRST]["fleets"])
        self.assertEqual(after[SECOND], self.view[SECOND])
        for file, data in changed.items():
            objects = {n: {p: d[o:o + s] for p, o, s, _c, _e in sd.read_objects(d)} for n, d in (("old", self.levels[file]), ("new", data))}
            added = sorted(objects["new"].keys() - objects["old"].keys())
            self.assertEqual(added, list(range(max(objects["old"]) + 1, max(objects["old"]) + 4)))
            composer = fleets.Composer(self.S, data, file)
            # only the set table and the composer's list of child objects are different
            self.assertEqual({p for p in objects["old"] if objects["old"][p] != objects["new"][p]}, {composer.pid, composer.transform})
            parts = fleets._objects(data)
            self.assertEqual(fleets._game_object(data, parts, added[0]), ("Medusa Pack", added[1]))
            self.assertEqual(fleets._transform(data, parts, added[1]), (added[0], composer.transform))
            self.assertTrue(objects["new"][composer.transform].count(struct.pack("<iq", 0, added[1])) == 1)

    def test_a_new_fleet_can_be_edited_and_removed(self):
        changed, _log = fleets.apply(self.S, self.levels, {FIRST: self.new_fleet()}, self.known)
        levels = {**self.levels, **changed}
        edited, _log = fleets.apply(self.S, levels, {FIRST: {"fleets": {"Medusa Pack": {"survival": True, "wave": 4}}}}, self.known)
        view = {c["name"]: c for c in fleets.read(self.S, {**levels, **edited})}
        self.assertEqual((view[FIRST]["fleets"]["Medusa Pack"]["wave"], view[FIRST]["own"]), (4, ["Medusa Pack"]))
        with self.assertRaisesRegex(ValueError, "still in a campaign fleet set"):
            fleets.apply(self.S, levels, {FIRST: {"remove": ["Medusa Pack"]}}, self.known)
        removed, _log = fleets.apply(self.S, levels, {FIRST: {"remove": ["Medusa Pack"], "sets": self.view[FIRST]["sets"]}}, self.known)
        self.assertEqual({n: removed[n] == self.levels[n] for n in removed}, dict.fromkeys(["level5", "level6", "level7", "level8"], True))

    def test_bad_new_fleets_are_refused(self):
        ships = [fleets.default_loadout(self.ship("arachne"), self.known)]
        self.assertEqual([c["own"] for c in self.view.values()], [[], []])
        for name, change in (("revenantgroup1(si)", {"ships": ships}), ("", {"ships": ships}), ("a/b", {"ships": ships}), ("a,b", {"ships": ships}),
                             ("x" * 61, {"ships": ships}), ("ok", {}), ("ok", {"like": "nope"}), ("ok", {"ships": ships, "tag": 99})):
            with self.subTest(name=name, change=change), self.assertRaises(ValueError):
                fleets.apply(self.S, self.levels, {FIRST: {"new": {name: change}}}, self.known)
        with self.assertRaisesRegex(ValueError, "game's own fleets"):
            fleets.apply(self.S, self.levels, {FIRST: {"remove": ["ArachneAll"]}}, self.known)

    def test_new_fleet_commands(self):
        view, tags = list(self.view.values()), fleets.tag_names(self.S)
        edits = fleets._new_fleet_edits(view, self.known, tags, [SECOND + "/Hunters", "like", "nemesisgroup1", "add", "arachne", "tag", "carrier", "sets", "1,3"])
        new = edits[SECOND]["new"]["Hunters"]
        self.assertEqual((new["like"], new["tag"], len(new["ships"])), ("NemesisGroup1", 3, len(self.view[SECOND]["fleets"]["NemesisGroup1"]["ships"]) + 1))
        self.assertEqual([i for i, s in enumerate(edits[SECOND]["sets"]) if "Hunters" in s["fleets"]], [0, 2])
        changed, _log = fleets.apply(self.S, self.levels, edits, self.known)
        after = self.reread(changed)
        self.assertEqual((sorted(changed), after[SECOND]["fleets"]["Hunters"]["tag"]), (["level85"], 3))
        undo = fleets._remove_fleet_edits(list(after.values()), ["hunters"])
        changed, _log = fleets.apply(self.S, {**self.levels, **changed}, undo, self.known)
        self.assertEqual(self.reread(changed)[SECOND], self.view[SECOND])

    def test_a_survival_wave_cannot_lose_its_last_fleet(self):
        wave = 1
        users = {n: {"survival": False} for n, f in self.view[FIRST]["fleets"].items() if f["survival"] and f["wave"] == wave}
        with self.assertRaisesRegex(ValueError, "survival wave"):
            fleets.apply(self.S, self.levels, {FIRST: {"fleets": users}}, self.known)

    def test_balance_pages(self):
        for page, files, key, value in (("campaign", ["level5", "level85"], "tylium.caprica.steadfast", 60),
                                        ("battle", ["level5", "level85", "level9"], "ftl.easy.size3", 1)):
            with self.subTest(page=page):
                cells = lambda view: {c["key"]: c["value"] for s in view["sections"] for r in s["rows"] for c in r["cells"]}
                before = cells(balance.read(self.S, self.levels, page))
                self.assertEqual(balance.apply(self.S, self.levels, page, before), ({}, []))
                changed, _log = balance.apply(self.S, self.levels, page, {key: value})
                self.assertEqual(sorted(changed), files)
                after = balance.read(self.S, {**self.levels, **changed}, page)
                self.assertEqual((cells(after), after["differs"]), ({**before, key: value}, []))
                for bad in ({key: -1}, {key: "x"}, {key: 1.5}, {"no.such.key": 1}):
                    with self.assertRaises(ValueError):
                        balance.apply(self.S, self.levels, page, bad)


class SavedModuleState(unittest.TestCase):
    """a mid-battle save only holds components marked [fsObject]; module settings must stay out of it"""
    MODULES = {"VortexCrush": "lastUsedRound", "MissileScreen": "remaining", "InstantPlating": "lastAppliedRound", "EmpPulse": "lastUsedRound",
               "TargetedEmp": "chargesUsedThisTurn", "SquadronReplacement": "replacementProgress", "DroneResupply": "hullCredit", "ArmourRepairDrone": "savedStock"}

    def test_state_is_saved_and_settings_are_not(self):
        for name, field in self.MODULES.items():
            with self.subTest(module=name):
                with open(os.path.join(ROOT, "dll_modules", "Custom%sModule.cs" % name), encoding="utf-8") as stream:
                    source = stream.read()
                self.assertIn("[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]", source)
                self.assertRegex(source, r"\[fsProperty\] (private|protected) \w+ %s\b" % field)
                self.assertIsNone(re.search(r"\[SerializeField\] public", source))


if __name__ == "__main__":
    unittest.main()
