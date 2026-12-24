"""Enemy fleets, campaign balance and battle rules, on the vanilla level files (tests/regression_inputs.json)."""
import json, os, re, unittest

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
        for edit in edits.values():
            edit["fleets"] = {n: {k: v for k, v in f.items() if k != "suffix"} for n, f in edit["fleets"].items()}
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
